# Data entity catalogue (v2)

| | |
| --- | --- |
| **Version** | 2.0 (draft) |
| **Status** | Draft for review. Supersedes [docs/data-model.md](../../data-model.md) v0.1 as the list of data entities; the logical model in v1 stays valid and is not redrawn. |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.5 (DR-01 to DR-05, AS-06, Appendix B); [dfd.md](dfd.md) |
| **Owner** | Owais |

> Fictional company, simulated data.

## How to read this catalogue

- **Store** uses the DFD store IDs: D1 RDS PostgreSQL, D2 S3 file store (D2q quarantine), D3 outbox table (in D1), D4 audit log (S3 Object Lock in the log-archive account), D5 Secrets Manager and KMS, D6 chat history, D7 knowledge base vector index, D7s knowledge-base source bucket, D8 SQS queues.
- **Owner** is the party accountable for the data (Appendix B): Fan, Club or MatchPass.
- **Class** uses the codes from [dfd.md](dfd.md): Pub, Per, Spec, Com, Sec.
- **Club key** says how the record is tied to one club. "`club_id` + RLS" means the column is set by the server and enforced by row-level security (ADR-02, SR-03). "Metadata" means a field set at ingestion and used as a server-side filter (SR-31). "None, shared" means the record is not club-owned.
- **Retention status**: *Agreed* means a decision or agreed requirement fixes it; *Proposed* means the value comes from an assumption that is still Open (AS-06) or is new in v2; every Proposed row has a question in the last section.

## Identity and accounts

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| CLUB | D1 | MatchPass | Pub | Is the key | Life of the club on the platform | Proposed (RQ-09) |
| STAFF_ACCOUNT | D1, Cognito staff pool | Club (MatchPass for platform staff) | Per, Sec | `club_id` + RLS; null for MatchPass staff | Disabled at once on leaving (FR-06); deleted 90 days after disabling | Proposed (RQ-08) |
| FAN | D1, Cognito fan pool | Fan | Per | None, shared (FR-08) | Until the fan deletes the account (FR-17); personal fields erased, an anonymised record stays for club finance (AS-10) | Proposed (AS-10 Open) |
| PARTNER | D1 | MatchPass | Com | None; reaches clubs only through PARTNER_CONTRACT | Life of the contract | Proposed (RQ-09) |
| PARTNER_CONTRACT | D1 | Club | Com | `club_id` + RLS | Life of the contract | Proposed (RQ-09) |
| API_KEY | D1 (hash only) | MatchPass | Sec | None; scoped through PARTNER_CONTRACT | Revoked keys kept as hashes for 2 years to match the audit log | Proposed (RQ-08) |

## Sales and tickets

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| FIXTURE | D1 | Club | Pub once released; Com before | `club_id` + RLS | Kept with the orders that reference it | Proposed (RQ-07) |
| PRICE_BAND | D1 | Club | Com until released | `club_id` + RLS | Kept with the fixture | Proposed (RQ-07) |
| SEAT_HOLD | D1 | Club | Com | `club_id` + RLS | 10-minute expiry (FR-12); expired rows purged daily | Proposed (RQ-06) |
| ORDER | D1 | Club | Per, Com | `club_id` + RLS | Finance records; fan details removed on account deletion (AS-10) | Proposed (RQ-07) |
| TICKET | D1 | Club | Per | `club_id` + RLS | Kept with the order; voided codes keep the `replaced_by` chain | Proposed (RQ-07) |
| RESALE_LISTING | D1 | Club | Per, Com | `club_id` + RLS | Kept with the order | Proposed (RQ-07) |
| REFUND_REQUEST | D1 | Club | Per | `club_id` + RLS | Kept with the order; `raised_by_chatbot` flag kept (FR-25) | Proposed (RQ-07) |
| PAYMENT_EVENT (processed webhook IDs) | D1 | Club | Com | `club_id` + RLS | Kept with the order; the ID makes webhooks idempotent (NFR-07) | Proposed (RQ-07) |
| Queue token (virtual waiting room) | Waiting-room service | MatchPass | Sec | Fixture in the signed token | Expires when the sale window closes | Proposed (RQ-06) |
| Offline validation list | Partner turnstile device | Club | Com | One club and one fixture per list | Replaced every 60 seconds (D-15); discarded after full time | Agreed (D-15) |

## Files

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| DOCUMENT: accessibility evidence | D2q, then D2 | Fan (Club while a grant is live) | Spec | None on the document; club through DOCUMENT_GRANT | 12 months after last use, or on request | Proposed (AS-06 Open, RQ-02) |
| DOCUMENT: ID document for away travel | D2q, then D2 | Fan (Club while a grant is live) | Per | Per-club prefix in D2 | 7 days after the match | Proposed (AS-06 Open, RQ-02) |
| DOCUMENT_GRANT | D1 | Club | Per | `club_id` + RLS | Expires with the request it serves; row deleted with the document | Proposed (RQ-02) |
| Quarantined upload | D2q | Fan | Spec or Per | None until moved | Deleted after the scan; infected files deleted at once; unscanned files deleted after 24 hours | Proposed (RQ-06) |
| Seating-plan PDF | D2 | Club | Com | Per-club prefix | Until replaced by the club | Proposed (RQ-09) |
| Static front-end build | S3 static sites | MatchPass | Pub | None | Last 10 builds kept for rollback | Proposed (RQ-09) |

## AI assistant

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| CHAT_SESSION | D1 | MatchPass | Per | None; the fan's clubs come from the token at run time | 30 days (`delete_after`) | Proposed (AS-06 Open, RQ-01) |
| Chat transcript (redacted) | D6 | MatchPass | Per | None; tied to the fan | 30 days; readable by MatchPass security staff only (SR-22) | Proposed (AS-06 Open, RQ-01) |
| Scoped chat token | Memory of the chat service only | MatchPass | Sec | Fan and clubs inside the signed token | 15 minutes; never stored or logged (SR-37) | Agreed (ADR-05, SR-19, SR-37) |
| Knowledge-base source document | D7s | MatchPass (Club for club-specific policies) | Pub once published; Com while draft | Metadata: club, audience, status (SR-31) | Current version plus previous versions under S3 versioning for 2 years | Proposed (RQ-03) |
| Knowledge-base chunk and embedding | D7 | MatchPass | Pub | Metadata: club, audience, status (SR-31) | Rebuilt on every ingestion; deleted when the source document is withdrawn | Proposed (RQ-03) |
| Guardrail intervention record | D4 | MatchPass | Sec | `club_id` field where the fan's request named one | As the audit log | Proposed (AS-06 Open, RQ-04) |
| Model prompts and answers held by Bedrock | None in MatchPass; AWS-managed | MatchPass | Per | Not applicable | Not stored by MatchPass: model invocation logging is off (SR-37) | Agreed (SR-37) |

## Platform and security

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| Audit record | D4 | MatchPass | Sec (may hold Per, DR-05) | `club_id` field on every record (FR-37) | Object Lock compliance mode: 2 years in production, 1 day in demo (D-21) | Proposed for production (AS-06 Open, NFR-10); demo Agreed (D-21) |
| CloudTrail organisation trail | Log-archive account (D-24) | MatchPass | Sec | None | 2 years, Object Lock | Proposed (RQ-04) |
| Application and access logs | CloudWatch Logs | MatchPass | Sec (no tokens or card data, SR-37) | `club_id` field where known | 90 days, then expired | Proposed (RQ-05) |
| Outbox event | D3 | Club | Com | `club_id` + RLS | Relayed rows deleted after 7 days; unrelayed rows never deleted | Proposed (RQ-06) |
| Queue message | D8 | Club | Com (IDs only, ADR-22) | Club ID in the message; consumers reload under RLS | 4 days in the queue; 14 days in the dead-letter queue | Proposed (RQ-06) |
| Database credentials, signing keys, webhook secret | D5 | MatchPass | Sec | None | Rotated; Secrets Manager recovery window 30 days in production, 7 days in demo (hld.md, deployment profiles) | Agreed (SR-29 allows recovery periods to differ) |
| KMS keys | D5 | MatchPass | Sec | None | Deletion window 30 days in production, 7 days in demo | Agreed (SR-29) |
| Terraform state | State bucket per profile account (D-19) | MatchPass | Sec | None | Versioned; previous versions kept 90 days | Proposed (RQ-05) |
| Database backups and snapshots | RDS automated backups | MatchPass | As the source data | As the source data | 35 days of automated backups in production (NFR-13); none kept after demo teardown | Proposed (RQ-05) |

## Rules that apply to every entity

1. `club_id` is set by the server from the token or the fixture, never from the request (SR-01, FR-07).
2. Personal and special-category data is encrypted at rest with customer-managed KMS keys and in transit with TLS (SR-23).
3. Every deletion by a retention job writes an audit record (FR-39).
4. No entity holds card data: payments use hosted checkout (D-14).
5. Queue messages, outbox rows and audit records carry IDs and metadata, not personal content, where the consumer can reload the record under RLS.

## Retention questions for Owais

AS-06 is still Open, so every retention period above is a proposal until Owais agrees it. The questions below are also listed in [gaps-and-questions.md](gaps-and-questions.md).

| # | Question | Proposed answer | Affects |
| --- | --- | --- | --- |
| RQ-01 | Keep chat sessions and redacted transcripts for 30 days? | Yes, 30 days, then deleted by the retention job and the deletion audited. | AS-06, FR-39, SR-22 |
| RQ-02 | Keep ID documents 7 days after the match and accessibility evidence 12 months after last use? | Yes, as AS-06. | AS-06, FR-15, FR-16, FR-39 |
| RQ-03 | How long do superseded knowledge-base documents stay? | Keep previous versions for 2 years so an answer can be traced to the policy text in force at the time; vectors are deleted at once when a document is withdrawn. | SR-36, SR-38 |
| RQ-04 | Do guardrail interventions and CloudTrail follow the 2-year audit retention? | Yes, both stored with the audit log in the log-archive account. | NFR-10, D-24 |
| RQ-05 | Retention for operational logs, Terraform state versions and backups? | Logs 90 days; state versions 90 days; RDS automated backups 35 days. | NFR-13, NFR-17 |
| RQ-06 | Retention for transient records (seat holds, quarantine, outbox, queues, queue tokens)? | As in the tables above. | FR-12, SR-15, ADR-22 |
| RQ-07 | How long are orders, tickets and refunds kept for club finance? | 6 years after the end of the season, with fan personal details removed on account deletion. This is a guess based on common UK finance-record practice and needs Owais's view; there is no legal advice behind it. | AS-10, DR-02 |
| RQ-08 | When are disabled staff accounts and revoked partner key hashes deleted? | Staff accounts 90 days after disabling; key hashes after 2 years. | FR-06, SR-18 |
| RQ-09 | Retention for clubs, partners, contracts, seating plans and front-end builds that leave the platform? | Deleted 90 days after offboarding, except records that finance retention (RQ-07) still needs. | DR-03 |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.0 | 2026-12-06 | New in architecture v2. Adds owner, classification, club key and retention for every entity, including the new AI, queue, outbox and log-archive entities. Retention questions RQ-01 to RQ-09 raised. |
