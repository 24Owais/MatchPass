# Data entity catalogue (v2)

| | |
| --- | --- |
| **Version** | 2.2 (draft) |
| **Status** | Draft for review. Supersedes [docs/data-model.md](../../data-model.md) v0.1 as the list of data entities; the logical model in v1 stays valid and is not redrawn. |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.7 (DR-01 to DR-05, AS-06, Appendix B); [dfd.md](dfd.md) |
| **Owner** | Owais |

> Fictional company, simulated data.

## How to read this catalogue

- **Store** uses the DFD store IDs: D1 RDS PostgreSQL, D2 S3 file store (D2q quarantine), D3 outbox table (in D1), D4 audit log (S3 Object Lock in the log-archive account), D5 Secrets Manager and KMS, D6 chat history, D7 knowledge base vector index, D7s knowledge-base source bucket, D8 SQS queues.
- **Owner** is the party accountable for the data (Appendix B): Fan, Club or MatchPass.
- **Class** uses the codes from [dfd.md](dfd.md): Pub, Per, Spec, Com, Sec.
- **Club key** says how the record is tied to one club. "`club_id` + RLS" means the column is set by the server and enforced by row-level security (ADR-02, SR-03). "Metadata" means a field set at ingestion and used as a server-side filter (SR-31). "None, shared" means the record is not club-owned.
- **Retention status**: *Agreed* means a decision or agreed requirement fixes it. Owais approved RQ-01 to RQ-09 as proposed on 2026-12-07 (D-27). The only row still *Proposed* is FAN, which waits on AS-10.

## Identity and accounts

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| CLUB | D1 | MatchPass | Pub | Is the key | Life of the club on the platform | Agreed (D-27) |
| STAFF_ACCOUNT | D1, Cognito staff pool | Club (MatchPass for platform staff) | Per, Sec | `club_id` + RLS; null for MatchPass staff | Disabled at once on leaving (FR-06); deleted 90 days after disabling | Agreed (D-27) |
| FAN | D1, Cognito fan pool | Fan | Per | None, shared (FR-08) | Until the fan deletes the account (FR-17); personal fields and chat history erased, an anonymised record stays for club finance (AS-10); audit records keep the fan ID until they expire (D-29) | Proposed (AS-10 Open) |
| PARTNER | D1 | MatchPass | Com | None; reaches clubs only through PARTNER_CONTRACT | Life of the contract | Agreed (D-27) |
| PARTNER_CONTRACT | D1 | Club | Com | `club_id` + RLS | Life of the contract | Agreed (D-27) |
| API_KEY | D1 (hash only) | MatchPass | Sec | None; scoped through PARTNER_CONTRACT | Revoked keys kept as hashes for 2 years to match the audit log | Agreed (D-27) |

## Sales and tickets

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| FIXTURE | D1 | Club | Pub once released; Com before | `club_id` + RLS | Kept with the orders that reference it | Agreed (D-27) |
| PRICE_BAND | D1 | Club | Com until released | `club_id` + RLS | Kept with the fixture | Agreed (D-27) |
| SEAT_HOLD | D1 | Club | Com | `club_id` + RLS | 10-minute expiry (FR-12); expired rows purged daily | Agreed (D-27) |
| ORDER | D1 | Club | Per, Com | `club_id` + RLS | Finance records; fan details removed on account deletion (AS-10) | Agreed (D-27) |
| TICKET | D1 | Club | Per | `club_id` + RLS | Kept with the order; voided codes keep the `replaced_by` chain | Agreed (D-27) |
| RESALE_LISTING | D1 | Club | Per, Com | `club_id` + RLS | Kept with the order | Agreed (D-27) |
| REFUND_REQUEST | D1 | Club | Per | `club_id` + RLS | Kept with the order; `raised_by_chatbot` flag kept (FR-25) | Agreed (D-27) |
| PAYMENT_EVENT (processed webhook IDs) | D1 | Club | Com | `club_id` + RLS | Kept with the order; the ID makes webhooks idempotent (NFR-07) | Agreed (D-27) |
| Queue token (virtual waiting room) | Waiting-room service | MatchPass | Sec | Fixture in the signed token | Expires when the sale window closes | Agreed (D-27) |
| Offline validation data: public key and revocation list | Partner turnstile device | Club | Com (no valid codes, no private key) | One club and one fixture per list | Revocation list replaced every 60 seconds; offline checks refused when older than 10 minutes (D-37, D-44); discarded after full time | Agreed (D-15, D-37, D-44) |

## Files

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| DOCUMENT: accessibility evidence | D2q, then D2 | Fan (Club while a grant is live) | Spec | None on the document; club through DOCUMENT_GRANT | 12 months after last use, or on request | Agreed (D-27) |
| DOCUMENT: ID document for away travel | D2q, then D2 | Fan (Club while a grant is live) | Per | Per-club prefix in D2 | 7 days after the match | Agreed (D-27) |
| DOCUMENT_GRANT | D1 | Club | Per | `club_id` + RLS | Expires with the request it serves; row deleted with the document | Agreed (D-27) |
| Quarantined upload | D2q | Fan | Spec or Per | None until moved | Deleted after the scan; infected files deleted at once; unscanned files deleted after 24 hours | Agreed (D-27) |
| Seating-plan PDF | D2 | Club | Com | Per-club prefix | Until replaced by the club | Agreed (D-27) |
| Static front-end build | S3 static sites | MatchPass | Pub | None | Last 10 builds kept for rollback | Agreed (D-27) |

## AI assistant

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| CHAT_SESSION | D1 | MatchPass | Per | None; the fan's clubs come from the token at run time | 30 days (`delete_after`) | Agreed (D-27) |
| Chat transcript (redacted) | D6 (S3 bucket, KMS key for personal data, SR-72) | MatchPass | Per | None; tied to the fan | 30 days by lifecycle expiry, expiry audited; readable by MatchPass security staff only (SR-22); never read back into the model (D-32) | Agreed (D-27) |
| Shared support transcript | D1 (support case) | MatchPass | Per | None; tied to the fan | Only the current session, copied when the fan shares it on handoff; access ends when the case closes (D-35, SR-73) | Agreed (D-35) |
| Retrieval query (fan's question to embeddings) | Not stored | MatchPass | Per | None | Sent to the eu-west-2 embedding model only; never logged (SR-75) | Agreed (SR-75) |
| Scoped chat token | Memory of the chat service only | MatchPass | Sec | Fan and clubs inside the signed token | 15 minutes; never stored or logged (SR-37) | Agreed (ADR-05, SR-19, SR-37) |
| Knowledge-base source document | D7s | MatchPass (Club for club-specific policies) | Pub once published; Com while draft | Metadata: club, audience, status (SR-31) | Current version plus previous versions under S3 versioning for 2 years | Agreed (D-27) |
| Knowledge-base chunk and embedding | D7 | MatchPass | Pub | Metadata: club, audience, status (SR-31) | Rebuilt on every ingestion; deleted when the source document is withdrawn | Agreed (D-27) |
| Guardrail intervention record | D4 | MatchPass | Sec | `club_id` field where the fan's request named one | As the audit log | Agreed (D-27) |
| Model prompts and answers held by Bedrock | None in MatchPass; AWS-managed | MatchPass | Per | Not applicable | Not stored by MatchPass: model invocation logging is off (SR-37) | Agreed (SR-37) |

## Platform and security

| Entity | Store | Owner | Class | Club key | Retention | Retention status |
| --- | --- | --- | --- | --- | --- | --- |
| Audit record | D4 | MatchPass | Sec (IDs, action types and results only; no amounts or personal content, D-42) | `club_id` field on every record (FR-37) | Object Lock compliance mode: 2 years in production, 1 day in demo (D-21) | Agreed (D-21, D-27) |
| CloudTrail organisation trail | Log-archive account (D-24) | MatchPass | Sec | None | 2 years, Object Lock | Agreed (D-27) |
| Application and access logs | CloudWatch Logs | MatchPass | Sec (no tokens or card data, SR-37) | `club_id` field where known | 90 days, then expired | Agreed (D-27) |
| Outbox event | D3 | Club | Com | `club_id` + RLS | Relayed rows deleted after 7 days; unrelayed rows never deleted | Agreed (D-27) |
| Queue message | D8 | Club | Com (IDs only, ADR-22) | Club ID in the message; consumers reload under RLS | 4 days in the queue; 14 days in the dead-letter queue | Agreed (D-27) |
| Database credentials, signing keys, webhook secret | D5 | MatchPass | Sec | None | Rotated; Secrets Manager recovery window 30 days in production, 7 days in demo (hld.md, deployment profiles) | Agreed (SR-29 allows recovery periods to differ) |
| KMS keys | D5 | MatchPass | Sec | None | Deletion window 30 days in production, 7 days in demo | Agreed (SR-29) |
| Ticket-signing and chat-token signing keys | D5 (KMS asymmetric) | MatchPass | Sec | None | Rotated under the SR-96 procedure; public ticket key distributed to turnstiles | Agreed (D-37, SR-63) |
| Kill switch flags | AWS AppConfig | MatchPass | Sec | None | Current value only; every change audited (SR-69) | Agreed (SR-69) |
| Terraform state | State bucket per profile account (D-19) | MatchPass | Sec | None | Versioned; previous versions kept 90 days | Agreed (D-27) |
| Database backups and snapshots | RDS automated backups | MatchPass | As the source data | As the source data | 35 days of automated backups in production (NFR-13); none kept after demo teardown | Agreed (D-27) |

## Rules that apply to every entity

1. `club_id` is set by the server from the token or the fixture, never from the request (SR-01, FR-07).
2. Personal and special-category data is encrypted at rest with customer-managed KMS keys and in transit with TLS (SR-23).
3. Every deletion by a retention job writes an audit record (FR-39).
4. No entity holds card data: payments use hosted checkout (D-14).
5. Queue messages, outbox rows and audit records carry IDs and metadata, not personal content, where the consumer can reload the record under RLS.

## Retention questions for Owais

Answered: Owais approved all nine as proposed on 2026-12-07 (D-27). The table is kept as the record of what was asked.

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
| 2.2 | 2026-12-07 | Threat model v1 hand-backs: D6 store named; offline validation data replaced by public key and revocation list; shared support transcript, retrieval query, signing keys and kill switch flags added; audit records IDs only. |
| 2.1 | 2026-12-07 | RQ-01 to RQ-09 approved (D-27); retention status set to Agreed; audit records keep the fan's ID after account deletion (D-29). |
| 2.0 | 2026-12-06 | New in architecture v2. Adds owner, classification, club key and retention for every entity, including the new AI, queue, outbox and log-archive entities. Retention questions RQ-01 to RQ-09 raised. |
