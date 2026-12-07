# Data flow diagrams (v2)

| | |
| --- | --- |
| **Version** | 2.1 (draft) |
| **Status** | Draft for review. Supersedes [docs/dfd.md](../../dfd.md) v0.4. |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.5; [adr.md](adr.md) |
| **Owner** | Owais |

> Fictional company, simulated data.

## How to read the diagrams

Rounded boxes are external entities, rectangles are processes, cylinders are data stores. Red dashed groups are trust boundaries; an arrow that leaves a group crosses that boundary. Every flow carries an ID and its data classification; the tables give the detail. Flow IDs F1 to F24 keep their v1 meaning; F25 onwards are new. Editable sources are in [diagrams/](diagrams/).

**Classification:** [Pub] public, [Per] personal, [Spec] special category (health), [Com] commercial confidential, [Sec] security.

**Trust boundaries**

| ID | Boundary | What changes when a flow crosses it |
| --- | --- | --- |
| TB0 | MatchPass system boundary (Level 0 only) | Everything outside is an external entity |
| TB1 | Internet to edge | Untrusted traffic; TLS, WAF, rate limits, authentication |
| TB2 | Edge to application | Identity, role and club re-checked on every request |
| TB3 | Application to data | Queries filtered by club; RLS in the database; encryption |
| TB4 | AI zone | Model output, retrieved text and tool requests are untrusted; read-only access as the fan only |
| TB5 | Untrusted content | Uploaded files stay in quarantine until scanned |
| TB6 | AI model service | AWS-managed Bedrock models; prompts leave MatchPass's account (EU regions only, D-25) |
| TB7 | Log-archive account | Separate account; production writes audit records but cannot change or delete them (D-24) |
| TB8 | Delivery: repository, CI, coding agents, ECR, Terraform state | Code and infrastructure changes reach an account only through reviewed pull requests, OIDC roles and signed images (threat model v1, HB-01) |
| TB9 | Between profile accounts: demo, showcase, local Cognito pool, production | Nothing in another profile is trusted; each API accepts only its own pools' tokens (SR-41, SR-91) |

## Level 0: context

![DFD Level 0](diagrams/01-dfd-level0.png)

Bedrock is drawn as its own external entity inside its own boundary (TB6): MatchPass sends it prompts and receives answers, but does not run it.

| Flow | From | To | Data | Class |
| --- | --- | --- | --- | --- |
| L0-1 | E1 Fan | 0 MatchPass | Sign-up, orders, resale, uploads, chat messages | Per, Spec |
| L0-2 | 0 MatchPass | E1 Fan | Tickets, order status, chat answers | Per |
| L0-3 | E2a Club staff | 0 MatchPass | Fixtures, prices, refund decisions | Com |
| L0-4 | 0 MatchPass | E2a Club staff | Own-club orders, sales, evidence | Per, Com, Spec |
| L0-5 | E2b MatchPass staff | 0 MatchPass | Club onboarding, roles, partner keys, knowledge-base documents | Sec, Pub |
| L0-6 | 0 MatchPass | E2b MatchPass staff | Fan account status, audit log | Per, Sec |
| L0-7 | E3 Partner | 0 MatchPass | Availability and validation requests, API key | Sec |
| L0-8 | 0 MatchPass | E3 Partner | Availability in bands (D-40), valid or invalid, public key and revocation list for offline checks (D-37, D-44) | Com |
| L0-9 | 0 MatchPass | E4 Payment provider | Checkout sessions, refunds | Com |
| L0-10 | E4 Payment provider | 0 MatchPass | Signed payment webhooks | Com |
| L0-11 | 0 MatchPass | E6 Bedrock models | Prompt, guarded policy text, tool results; text to embed | Per |
| L0-12 | E6 Bedrock models | 0 MatchPass | Model answer, tool request; embeddings | Per |
| L0-13 | 0 MatchPass | E5 Email delivery | Order, transfer, resale and refund emails | Per |
| L0-14 | E5 Email delivery | E1 Fan | Emails | Per |
| L0-15 | E7 Maintainer, CI and coding agents (TB8) | 0 MatchPass | Code, Terraform changes and signed images, through reviewed pull requests and OIDC roles | Sec |

## Level 1: processes, stores and trust boundaries

![DFD Level 1](diagrams/02-dfd-level1.png)

New since v1: P8 live updates, P9 outbox relay and workers, P10 email sender, P6g Guardrails, P11 knowledge-base ingestion, D6 chat history (was "chat logs"), D7s knowledge-base source bucket, D8 SQS queues, E6 Bedrock models, TB6 and TB7. P7 is now GuardDuty Malware Protection with a Lambda file mover (ADR-16, ADR-21).

| Flow | From | To | Data | Class | Boundary |
| --- | --- | --- | --- | --- | --- |
| F1 | E1 Fan | P1 Fan front end | Page requests, orders, resale listings, chat messages | Per, Spec | TB1 |
| F2 | E1 Fan | P4a Cognito fan pool | Email, password, optional MFA; returns fan JWT | Sec | TB1 |
| F3 | E2 Staff | P2 Admin portal | Admin portal requests | Per, Com | TB1 |
| F4 | E2 Staff | P4b Cognito staff pool | Password and TOTP; returns staff JWT with role and club | Sec | TB1 |
| F5 | E3 Partner | P3 Partner API | Availability and validation requests, API key | Sec | TB1 |
| F6 | P1 | P5 Back-end API | Fan API calls with fan JWT | Per, Spec | TB2 |
| F7 | P2 | P5 | Staff API calls with staff JWT | Per, Com | TB2 |
| F8 | P3 | P5 | Read-only partner calls with partner ID, accepted only on the partner listener (SR-46); availability in bands (D-40) | Com | TB2 |
| F9 | P5 | P6 Chat service | Fan's chat message and scoped read-only token (15 minutes) | Per | TB2 to TB4 |
| F10 | P6 | E6 Bedrock models | Prompt, guarded context and tool results; model answer back | Per | TB4 to TB6 |
| F11 | D7 Knowledge base | P6 | Policy chunks matching the server-side filter | Pub | TB4 |
| F12 | P6 | D6 Chat history | Redacted transcript, no tokens | Per | TB4 |
| F13 | P6 | P5 | Read-only tool calls with the scoped token | Per | TB4 to TB2 |
| F14 | P5 | D1 RDS | Club-filtered queries and results | Per, Com | TB3 |
| F15 | P5 | D2 S3 file store | Documents by signed URL, per-club prefixes | Per, Spec | TB3 |
| F16 | E1 Fan | D2q Quarantine | Upload by signed URL, one object, short expiry | Spec | TB1 to TB5 |
| F17 | D2q | P7 Scan and file mover | File to scan | Spec | TB5 |
| F18 | P7 | D2 | Clean file moved to the club prefix | Spec | TB5 to TB3 |
| F19 | D2 | E2 Staff | Document download by signed URL after role and club check | Per, Spec | TB3 to TB1 |
| F20 | P5 | D3 Outbox table | Sales, resale, refund and ticket events, tagged with club | Com | TB3 |
| F21 | P5 | D4 Audit log | Who, what, which club, when, result | Sec | TB2 to TB7 |
| F22 | P5 | D5 Secrets Manager and KMS | Database credentials, signing keys | Sec | TB3 |
| F23 | P5 | E4 Payment provider | Checkout session out; signed webhook in | Com | TB1 |
| F24 | P10 Email sender | E5 Email delivery | Transactional emails (source changed from P5 in v1) | Per | TB1 |
| F25 | P5 | D7s KB source bucket | Policy document published by a content publisher after a second publisher approves and the staging evaluation passes (D-43, SR-67) | Pub | TB2 to TB4 |
| F26 | D7s | P11 KB ingestion | Document to chunk and tag | Pub | TB4 |
| F27 | P11 | E6 Bedrock models | Text to embed; embeddings back (Titan, eu-west-2) | Pub | TB4 to TB6 |
| F28 | P11 | D7 | Vectors with club, audience and status metadata | Pub | TB4 |
| F29 | P6 | P6g Guardrails | Prompt, retrieved text, tool results, answer; verdict back | Per | TB4 |
| F30 | P6 | P8 Live updates | Answer stream | Per | TB4 to TB2 |
| F31 | P8 | P1 | Server-sent events: answer stream, queue position, order status | Per | TB2 to TB1 |
| F32 | D3 | P9 Outbox relay | Unrelayed events | Com | TB3 |
| F33 | P9 | D8 SQS queues | Messages with IDs only; consumed back by payout and reissue workers | Com | TB3 |
| F34 | D8 | P10 Email sender | Email jobs (IDs only); the sender fetches the rendered email from a narrow internal route in P5 (SR-61) | Com | TB3 to TB2 |
| F35 | P9 | E4 Payment provider | Refund payout for an approved refund | Com | TB1 |
| F36 | P6 | D4 | Chat audit events: tool calls, guardrail interventions, refusals | Sec | TB4 to TB7 |

## Level 2: AI assistant

![DFD Level 2 AI assistant](diagrams/03-dfd-level2-ai-assistant.png)

This replaces the v1 Level 2 chatbot. The chatbot holds no write tool (D-23): when the fan wants a refund, the chatbot drafts it and the fan submits it from the chat UI with their own session, through F6.

| Step | What happens | OWASP LLM Top 10 (2025) | Requirement |
| --- | --- | --- | --- |
| 6.1 Token check | P5 verifies the fan JWT and mints a scoped, read-only token for 15 minutes. The fan's identity and clubs come only from the verified token. | LLM06 | SR-19, SR-30 |
| 6.2 Input guard | Size and rate limits, then Guardrails on the prompt: prompt-attack filter on high, denied topics, PII. | LLM01, LLM10 | SR-32, SR-35 |
| 6.3 Retrieval filter | The filter (published, fan audience, club metadata) is built on the server from the token, never from the prompt; results that fail it are dropped. | LLM08 | SR-31 |
| 6.4 Context guard | Guardrails check retrieved text and tool results for hidden instructions before they reach the model; flagged content is dropped and logged. | LLM01 (indirect) | SR-32 |
| 6.5 Model call | Pinned Claude model through the EU inference profile; the system prompt holds no secrets. | LLM03, LLM07 | SR-34, SR-36, D-25 |
| 6.6 Tool gate | Only five read-only tools, each with a strict schema and no fan or club field. Anything else goes to the refusal path. | LLM06, LLM05 | SR-30, SR-33 |
| 6.7 Read-only tools | GET routes in P5 with the scoped token; ownership check and RLS apply as for the fan. | LLM02, LLM06 | SR-04, SR-19, SR-30 |
| 6.8 Output guard | Guardrails on the answer (PII, grounding), then plain-text rendering with links only to MatchPass domains. | LLM02, LLM05, LLM09 | SR-32, SR-33, SR-38 |
| 6.9 Refusal path | A fixed refusal and the "talk to a person" option; no model text is shown. | LLM01, LLM09 | FR-36, SR-38 |
| 6.10 History and audit | Redacted transcript to D6; tool calls, interventions and refusals to D4; tokens never logged. | LLM02 | SR-22, SR-37 |

Read-only tools: `list_my_orders`, `get_my_order`, `get_refund_status`, `search_policy`, `get_public_fixture`.

**Added in v2.1 from the [threat model v1](../../security/2026-12-07_threat-model_v1.md):** only the current session's turns reach the model (D-32, SR-62); the refund form in the chat UI loads the order from the API and treats the model's draft as quoted fan text (SR-64); free-text tool fields written by clubs pass the context guard (SR-65); a kill switch can turn tools off (K1) or chat off (K2) without a deploy (SR-69); each turn writes metadata without content to D4 (SR-78).

| Flow | From | To | Data | Class |
| --- | --- | --- | --- | --- |
| C1 | E1 Fan | P1 Chat UI | Chat message | Per |
| C2 | P1 | 6.1 | Message and fan JWT | Per |
| C3 | 6.1 | 6.2 | Message and scoped token | Per |
| C4 | 6.2 | 6.3 | Checked message | Per |
| C5 | 6.3 | D7 | Filtered query carrying the fan's question (reclassified Per in v2.1, SR-75); matching chunks back | Per |
| C6 | 6.3 | 6.4 | Chunks | Pub |
| C7 | 6.4 | 6.5 | Prompt with guarded context | Per |
| C8 | 6.5 | E6 Bedrock | Model call and answer | Per |
| C9 | 6.5 | 6.6 | Tool request (untrusted) | Per |
| C10 | 6.6 | 6.7 | Allow-listed GET with scoped token | Per |
| C11 | 6.7 | D1 | Fan's own records (ownership, RLS) | Per |
| C12 | 6.7 | 6.4 | Tool results to be guarded | Per |
| C13 | 6.5 | 6.8 | Draft answer | Per |
| C14 | 6.8 | P1 | Answer as plain text, streamed through P8 | Per |
| C15 | 6.2 | 6.9 | Blocked prompt | Sec |
| C16 | 6.6 | 6.9 | Blocked tool request | Sec |
| C17 | 6.8 | 6.9 | Blocked answer | Sec |
| C18 | 6.9 | P1 | Refusal and handoff offer | Pub |
| C19 | 6.9 | 6.10 | Refusal record | Per |
| C20 | 6.8 | 6.10 | Answer record | Per |
| C21 | 6.10 | D6 | Redacted transcript | Per |
| C22 | 6.10 | D4 | Audit events | Sec |

## Delivery and profile boundaries (TB8, TB9)

![Delivery and profile boundaries](diagrams/11-delivery-and-profiles.png)

New in v2.1 (threat model v1, HB-01). Drawn as its own diagram so Level 1 stays readable.

| Flow | From | To | Data | Class | Control |
| --- | --- | --- | --- | --- | --- |
| F37 | E7a Maintainer | P12 GitHub repository | Pull request | Sec | Protected main (SR-99); GitHub MFA |
| F38 | E7b Coding agents | P12 | Pull request | Sec | Agents hold no cloud credentials and cannot approve or merge (SR-81) |
| F39 | P12 | P13 CI | Workflow run | Sec | Actions pinned to commit SHA; no `pull_request_target` with PR code (SR-80) |
| F40 | P13 | D9 ECR | Signed image and SBOM | Sec | Signing key held by CI only (SR-82) |
| F41 | P13 | D10 Terraform state | State | Sec | Apply role only; no secrets in state (SR-89) |
| F42 | D9 | P14 EKS admission | Image pull | Sec | Signature verified at admission (SR-83) |
| F43 | P14 | P15 EKS workloads | Admitted pods | Sec | Restricted pod security; IMDSv2 hop limit 1 (SR-83) |
| F44 | P13 | P15 | Terraform apply through OIDC | Sec | PRs use a read-only plan role; apply only from main with approval (SR-80) |
| F45 | Organisation SCPs | Production account | Deny rules | Sec | No logging changes, no non-EU regions, no IAM users with keys (SR-87) |
| F46 | P15 | D4 log-archive account | Audit records, CloudTrail | Sec | Write only; conditional writes (SR-77) |
| F47 | Local Cognito pool | Demo account API | Token (refused) | Sec | Issuer pinned per profile (SR-41, SR-91) |

## Level 2: checkout, payment webhook and follow-up work

![DFD Level 2 payment](diagrams/04-dfd-level2-payment.png)

Updated from v1 where the platform changed: ticket issue writes an outbox event in the same transaction, the outbox relay on EKS moves it to SQS, and the email sender runs on Lambda (ADR-21, ADR-22). Webhook handling stays in the back-end API on EKS, because it needs the database and RLS.

| Flow | From | To | Data | Class |
| --- | --- | --- | --- | --- |
| L2-1 | E1 Fan | 5.1 Checkout | Seats, fan JWT, queue token | Per |
| L2-2 | 5.1 | D1a Seat holds | Hold with row lock, 10-minute expiry | Com |
| L2-3 | 5.2 | D1b Orders | Pending order; club from the fixture | Per, Com |
| L2-4 | 5.2 | E4 Payment provider | Checkout session: amount, order reference | Com |
| L2-5 | E4 | 5.3 Webhook receiver | Signed webhook | Com |
| L2-6 | 5.3 | D1d Processed webhook IDs | Seen this event? | Sec |
| L2-7 | 5.4 | D1b | Compare amount, currency and order | Com |
| L2-8 | 5.5 | D1c Tickets | Tickets with unique codes | Per |
| L2-9 | 5.5 | D1a | Release hold | Com |
| L2-10 | 5.6 Hold expiry job | D1a | Release expired holds | Com |
| L2-11 | 5.3, 5.4, 5.5 | D4 Audit log | Audit records | Sec |
| L2-12 | 5.5 | D3 Outbox | Order-completed event, same transaction | Com |
| L2-13 | D3 | 9.1 Outbox relay | Unrelayed events | Com |
| L2-14 | 9.1 | D8 SQS | Email job, IDs only | Com |
| L2-15 | D8 | 9.2 Email sender | Email job | Com |
| L2-16 | 9.2 | E5 Email delivery | Order email | Per |

| Control | Flow | Requirement |
| --- | --- | --- |
| Webhook receiver finds the order's club through an audited ID-only function, then reads under that club's RLS | L2-6, L2-7 | SR-42, D-33 |
| Price and amount from the database, never the request | L2-3, L2-4, L2-7 | NFR-08, SR-09, SR-14 |
| Webhook signature checked with a secret from Secrets Manager | L2-5 | SR-14, D-14 |
| Each webhook processed once | L2-6 | NFR-07 |
| Row lock on seat holds | L2-2 | FR-12, NFR-07 |
| Club taken from the fixture, never the request | L2-3 | FR-07, NFR-01 |
| Queue messages carry IDs only; consumers reload under RLS | L2-14, L2-15 | SR-03, ADR-22 |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.1 | 2026-12-07 | Threat model v1 hand-backs HB-01, HB-07, HB-11, HB-12, HB-14, HB-15: TB8 and TB9 with flows F37 to F47 and diagram 11; L0-15; L0-8, F8, F25, F34 updated; C5 reclassified Per; AI changes noted under Level 2; webhook club lookup control. |
