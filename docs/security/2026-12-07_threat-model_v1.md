# MatchPass threat model and security requirements (v1)

| | |
| --- | --- |
| **Version** | 1.0 (draft for sign-off) |
| **Status** | All ten steps drafted: 59 threats (T-01 to T-59), 3 attack trees, abuse cases AB-15 to AB-54, security requirements SR-40 to SR-104, baseline check with three deviations decided, challenges CH-15 to CH-29, test plan ST-01 to ST-57 and PT-01 to PT-07, risk register R-01 to R-15, detection DU-01 to DU-16, playbooks PB-01 to PB-09, AI kill switch, hand-backs HB-01 to HB-28. Awaiting Owais's sign-off. |
| **Date** | 2026-12-07 |
| **Based on** | [requirements.md](../requirements/requirements.md) v1.7 (D-01 to D-29, SR-01 to SR-39, Appendix C T1 to T12); [security-review.md](../requirements/security-review.md) (SP-01 to SP-13, CH-01 to CH-14, AB-01 to AB-14, AT-01 to AT-11); architecture v2: [dfd.md](../architecture/v2/dfd.md), [trust-boundaries.md](../architecture/v2/trust-boundaries.md), [hld.md](../architecture/v2/hld.md), [adr.md](../architecture/v2/adr.md) (ADR-01 to ADR-28), [data-catalogue.md](../architecture/v2/data-catalogue.md), [gaps-and-questions.md](../architecture/v2/gaps-and-questions.md), [threat-model-handover.md](../architecture/v2/threat-model-handover.md) |
| **Author** | AI security engineer (secure design): challenges, drafts and proves |
| **Accountable** | Owais (accountable security engineer). Every risk decision is Owais's; nothing in this document accepts risk on their behalf. |
| **Sign-off** | **Not signed off** (box at the end) |

> Fictional company, simulated data. Brennock Rovers and Ashdane Albion are invented clubs; payments run in test mode only. No penetration test has taken place. A scan is never a pen test.

## Contents

1. [Scope and assets](#1-scope-and-assets)
2. [Threat model](#2-threat-model)
3. [Abuse cases](#3-abuse-cases)
4. [Controls and security requirements](#4-controls-and-security-requirements)
5. [Baseline check and deviations](#5-baseline-check-and-deviations)
6. [Challenge log](#6-challenge-log)
7. [Security test plan](#7-security-test-plan)
8. [Risk register](#8-risk-register)
9. [Detection use cases and incident playbooks](#9-detection-use-cases-and-incident-playbooks)
10. [Hand-backs](#10-hand-backs)
11. [Sign-off](#11-sign-off)

## How to read this document

**Identifiers.** Existing IDs are never renumbered. New items continue each series.

| Series | Meaning | Existing | New items start at |
| --- | --- | --- | --- |
| T-xx | Threat | T1 to T12 (requirements Appendix C), written here as T-01 to T-12 with the same meaning | T-13 |
| AT-xx | AI threat from the security review | AT-01 to AT-11, kept as cross-references | Not extended; new AI threats are T-xx |
| AB-xx | Abuse case | AB-01 to AB-14 | AB-15 |
| SR-xx | Security requirement | SR-01 to SR-39 | SR-40 |
| CH-xx | Challenge | CH-01 to CH-14 | CH-15 |
| R-xx | Residual risk | None | R-01 |
| DU-xx, PB-xx | Detection use case, incident playbook | None | 01 |
| HB-xx | Hand-back to the architect or product owner | None | 01 |

**Rating.** Likelihood and impact are scored, multiplied and banded. Any threat that can breach a zero-appetite line (D-01 to D-04) is rated at least High whatever its likelihood.

| Likelihood | Score | Meaning |
| --- | --- | --- |
| Low | 1 | Needs insider access, several independent control failures, or a rare skill |
| Medium | 2 | Plausible for a motivated attacker with public tools |
| High | 3 | Expected; automated or commodity attacks already do this |

| Impact | Score | Meaning |
| --- | --- | --- |
| Low | 1 | Nuisance, no data or money lost |
| Medium | 2 | One fan or one club affected, recoverable |
| High | 3 | Personal data of many fans, money lost, match-day outage |
| Critical | 4 | Breaches a zero-appetite line (D-01 to D-04) or exposes special-category data |

| Score (L x I) | Rating |
| --- | --- |
| 1 to 2 | Low |
| 3 to 4 | Medium |
| 6 | High |
| 8 to 12 | Critical |

**Control status.** A control is **Met** only when a named test or configuration check proves it. Until then it is **Designed** (in the architecture, not yet proven) or **Missing**. "The model will refuse" is never counted as a control (SP-05).

## 1. Scope and assets

### 1.1 System boundary

The model covers the production design (D-18: designed for production, deployed on demand). Profile-specific exposure is listed separately because some parts run outside production.

| In scope | Notes |
| --- | --- |
| Fan site, admin portal, partner API, back-end API, live updates | DFD Level 1 P1 to P5, P8 |
| Chat service, Guardrails, knowledge base and ingestion, model calls | P6, P6g, P11, D6, D7, D7s, E6 (DFD Level 2 AI) |
| Checkout, payment webhook, refunds and payouts | DFD Level 2 payment; E4 as an external entity |
| Uploads, scanning and file mover | D2q, P7, D2 |
| Asynchronous work: outbox, relay, SQS, workers, email sender | D3, P9, D8, P10 |
| Identity: Cognito fan and staff pools | P4a, P4b |
| Data stores, keys and secrets | D1 to D8, KMS, Secrets Manager |
| Log-archive account: audit log and CloudTrail | D4, TB7 (D-24) |
| AWS accounts, IAM, network, EKS, Lambda, edge (CloudFront, WAF, waiting room, Route 53) | HLD runtime view |
| Delivery: GitHub repository, CI pipeline, ECR, Terraform and its state, coding agents | Not drawn in the DFDs; see finding F1-03. Scope confirmed by Owais (TM-Q2) |
| Demo profile while it runs; the always-on showcase site and the always-on local Cognito pool (D-20) | Internet-facing outside production; see finding F1-04. Scope confirmed by Owais (TM-Q2) |

| Out of scope | Why | What stays in scope |
| --- | --- | --- |
| Internals of AWS-managed services (Bedrock, Cognito, S3, RDS engine) | Shared-responsibility model; MatchPass cannot test them | How MatchPass configures and calls them |
| Internals of the payment provider and email delivery | External entities (E4, E5) | Webhook verification, API keys, what MatchPass sends them |
| Partner turnstile devices and partner networks | Owned by partners | The offline validation list once it leaves MatchPass (asset A-04), partner API keys |
| Fans' and staff devices and browsers | Not MatchPass-controlled | Session handling, MFA, phishing exposure |
| Real payments, real clubs, real fan data | Out of scope for release one (requirements section 9) | Simulated data is threat-modelled as if real (LINDDUN applies) |

### 1.2 Crown-jewel assets

| ID | Asset | Class | Where it lives | Why it matters | Appetite |
| --- | --- | --- | --- | --- | --- |
| A-01 | Club commercial data: sales, revenue, unreleased prices, allocations | Com | D1 (RLS by `club_id`), D3, D8 | One club seeing or changing another's data | Zero (D-01) |
| A-02 | Fan personal data: account, orders, tickets, refunds, chat transcripts | Per | D1, Cognito fan pool, D6 | Exposure of fans' data; LINDDUN | Zero (D-02) |
| A-03 | Special-category and high-risk documents: accessibility evidence (health), ID documents | Spec, Per | D2q, D2 | Highest-harm personal data | Zero (D-02) |
| A-04 | Ticket integrity: ticket codes, offline validation lists, resale price cap | Com | D1, partner devices | Fraud, touting, the success metric (D-05) | Zero above face value (D-04) |
| A-05 | Money paths: refund approvals, payouts, webhook secret, provider API key | Com, Sec | D1, D5, E4 | Free tickets, unauthorised refunds | Zero for unrequested actions (D-03) |
| A-06 | Identities and privileges: staff accounts and roles, MFA, partner API keys, the signing key for scoped chat tokens | Sec | Cognito, D1, D5 | One compromised identity reaches A-01 to A-05 | Zero for club data (D-01) |
| A-07 | Audit log and CloudTrail | Sec | D4, log-archive account | Evidence for every investigation; tamper-proof by decision | Zero for change or delete (D-09) |
| A-08 | AI configuration and content: system prompt, guardrail policy and version, model allow-list, knowledge-base documents and their club, audience and status metadata | Pub, Com, Sec | Chat service image, Terraform, D7s, D7 | A poisoned policy or changed guardrail alters answers for every fan | Zero for unrequested actions (D-03) |
| A-09 | Platform control plane: AWS accounts and IAM, KMS keys, Terraform state, CI pipeline, ECR images, the GitHub repository | Sec | Profile accounts, GitHub | Control-plane compromise defeats every application control | Not stated; proposed zero |
| A-10 | Match-day availability: checkout, waiting room, ticket validation | Not data | Edge, EKS, RDS, partner API | 99.9% per match-day window (NFR-02) | Low (risk appetite) |

### 1.3 Data classification

The classification codes from [dfd.md](../architecture/v2/dfd.md) are used unchanged.

| Code | Class | Examples | Stores | Handling rule |
| --- | --- | --- | --- | --- |
| Pub | Public | Released fixtures and prices, published policy documents | D1, D7s, D7 | Integrity matters, confidentiality does not |
| Per | Personal | Fan account, orders, tickets, chat transcripts, ID documents | D1, D2, D6, Cognito | Encrypted with customer-managed keys; IDs not names in logs (SP-09); retention per D-27 |
| Spec | Special category (health) | Accessibility evidence | D2q, D2 | As Per, plus access only under a live DOCUMENT_GRANT; never read by the chatbot (SP-07) |
| Com | Commercial confidential | Sales, revenue, unreleased prices, outbox events | D1, D3, D8 | `club_id` and RLS on every row; never cross-club |
| Sec | Security | Credentials, keys, tokens, audit records | D4, D5, Cognito | Never logged (SR-37); least privilege per secret |

### 1.4 Trust boundaries

TB0 to TB7 are taken from [dfd.md](../architecture/v2/dfd.md) and the 27 crossings X-01 to X-27 from [trust-boundaries.md](../architecture/v2/trust-boundaries.md). STRIDE in step 2 runs per crossing. TB8 and TB9 are proposed here because the threat model needs them; they become hand-backs to the architect in step 10 and are not applied to the architecture until Owais approves.

| ID | Boundary | Crossings | Source |
| --- | --- | --- | --- |
| TB0 | MatchPass system boundary | Level 0 flows L0-1 to L0-14 | dfd.md |
| TB1 | Internet to edge | X-13 to X-20 | dfd.md |
| TB2 | Edge to application | X-21 | dfd.md |
| TB3 | Application to data | X-22 to X-27 | dfd.md |
| TB4 | AI zone | X-01, X-03 to X-10, X-12 | dfd.md |
| TB5 | Untrusted content (quarantine) | X-16, X-24 | dfd.md |
| TB6 | AI model service (Bedrock, prompts leave the account, EU regions only) | X-02, X-11 | dfd.md, D-25 |
| TB7 | Log-archive account | X-07, X-26 | dfd.md, D-24 |
| TB8 (proposed) | Delivery: repository, CI runners, coding agents, ECR, Terraform state, to each profile account | Not yet drawn | This document, finding F1-03 |
| TB9 (proposed) | Between profile accounts (demo, showcase, local Cognito pool, production) | Not yet drawn | This document, finding F1-04; SP-10 |

### 1.5 Company-ending failure

**Decided (Owais, 2026-12-07, TM-Q1):** one club sees or changes another club's data (A-01, D-01). The risk appetite already says success on price never counts if isolation fails, and every club's trust in a shared platform depends on it. Exposure of fans' special-category data (A-03, D-02) is ranked a close second because it is the most harmful single breach for fans, but it would damage MatchPass rather than end the multi-club model.

### 1.6 AI inventory

| ID | Component | Provider and where it runs | Purpose | Inputs | Outputs | Pinned | Autonomy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI-01 | Claude model (generation and tool selection) | Anthropic model on Amazon Bedrock; EU geographic cross-region inference profile from eu-west-2 (D-25, ADR-28); global profile denied by IAM | Answer fan questions; choose read-only tool calls | System prompt, fan message, guarded knowledge-base chunks, guarded tool results, current session turns | Draft answer, tool requests | Model ID to be chosen and pinned in Terraform (SR-36) | Chooses which allow-listed read-only tool to call, within SR-35 limits; cannot write |
| AI-02 | Titan Text Embeddings V2 | Amazon on Bedrock, eu-west-2 in-region | Embed knowledge-base documents at ingestion and the fan's question at retrieval | Document chunks; fan's question text | Vectors | Model ID pinned (SR-36) | None |
| AI-03 | Bedrock Guardrails | AWS, eu-west-2 in-region guardrail (GQ-03) | Screen input, retrieved text, tool results and output; prompt-attack filter high; PII; denied topics; contextual grounding | All of the above | Allow, mask or block verdict | Guardrail version pinned (SR-32) | None; fails closed (D-28) |
| AI-04 | Knowledge base and vector store | Bedrock Knowledge Bases, eu-west-2; S3 Vectors or OpenSearch Serverless (ADR-27, Proposed) | Retrieve policy chunks filtered by club, audience and status | Filter built server-side from the token (SR-31) | Chunks with metadata | Ingestion pipeline in Terraform | None |
| AI-05 | Knowledge-base source documents | D7s bucket; published by platform admins after review (SR-36, X-09) | The only document corpus the chatbot reads | Policy documents (MatchPass-wide and club-specific) | Ingested chunks | S3 versioning, 2 years (D-27) | None; human publishing step |
| AI-06 | Tools (5) | Back-end API GET routes in P5, called with the scoped 15-minute token (SR-19, SR-30) | `list_my_orders`, `get_my_order`, `get_refund_status`, `search_policy`, `get_public_fixture` | Strict-schema arguments; no fan or club field | The fan's own records under ownership check and RLS | Tool schemas in the chat service code | Read-only; every write route refuses the scoped token |
| AI-07 | Memory | CHAT_SESSION (D1) and redacted transcripts (D6), 30 days (D-27); in-context turns limited per conversation (SR-35) | Continue a conversation; support and security review | Redacted transcript | Context for later turns | Not applicable | No memory across sessions (TM-Q3): only the current session's turns reach the model; stored transcripts are for support and security review only |
| AI-08 | Chat service (orchestrator) | MatchPass code on EKS, own namespace and IAM role (ADR-26) | Token check, guards, retrieval filter, tool gate, refusal path, audit | Fan message and scoped token from P5 | Plain-text answer stream (P8), audit events (D4) | Image signed (ADR-18) | Deterministic code; the control point for every AI rule |
| AI-09 | Refund drafting | Chat UI, submitted by the fan through F6 with the fan's own session (D-23) | Fan raises a refund request from a draft | Model-drafted summary | Refund request flagged as chatbot-raised (FR-25); a club manager approves (D-03) | Not applicable | Human in the loop twice: the fan submits, a manager approves |
| AI-10 | Coding agents used to build MatchPass | AI coding assistants with access to the GitHub repository (this document is written by one) | Write code, documents and infrastructure | Repository content, issue and PR text | Commits and pull requests | Not applicable | Opens branches and PRs; merges need a human review; must hold no production or cloud credentials (baseline, step 5) |
| AI-11 | AI evaluation suite | CI pipeline (SR-39, D-22) | Prove AT-01 to AT-11 controls on every change | Test prompts, poisoned documents, cross-club fixtures | Pass or fail gate | Version-controlled | None; whether it uses a model as a judge is not stated (step 4) |

**Autonomy summary.** The chatbot is assistive and read-only. Its only effect on the world is text shown to the signed-in fan. Every state change (refund request, refund approval) is performed by a human through a non-AI path. This is the strongest single control in the AI design, and step 2 tests whether anything bypasses it.

### 1.7 Findings from step 1

These are observations from reading the documents. Each becomes a threat, a challenge or a hand-back in later steps.

| ID | Finding | Evidence | Goes to |
| --- | --- | --- | --- |
| F1-01 | The fan's question is sent to Titan embeddings at retrieval (C5), but C5 is classified Pub. The question can hold personal data. | dfd.md Level 2 AI, flow C5; trust-boundaries.md X-03 | Step 2 (LINDDUN), step 10 (reclassify C5 as Per) |
| F1-02 | The technology for D6 chat history is not named, so its encryption, access policy and deletion cannot be checked. | hld.md component catalogue; data-catalogue.md "Chat transcript" | Step 6 challenge, step 10 hand-back |
| F1-03 | The delivery path (repository, CI runners, coding agents, ECR, Terraform state) is not drawn as a trust boundary, yet it can change every control. | dfd.md, hld.md; ADR-18 | Step 2 (ATT&CK), TB8 hand-back |
| F1-04 | The local profile's Cognito pool and the showcase site are always on and internet-facing, outside the production account. | D-20, D-18 | Step 2, TB9 hand-back; in scope (TM-Q2) |
| F1-05 | Model inference leaves eu-west-2 for other EU regions. This is a deliberate decision (D-25) that conflicts with the baseline "no cross-region inference". | D-25, ADR-28, NFR-11 | Step 5 deviation for Owais's decision |
| F1-06 | Whether earlier chat sessions are fed back to the model is not stated. Cross-session memory would let a stored injection persist (agentic memory poisoning). | data-catalogue.md CHAT_SESSION; ADR-26 | Question round 1 |
| F1-07 | ADR-27 (vector store) is still Proposed; the SR-31 metadata filter must be proven on whichever store is chosen. | adr.md ADR-27; GQ-02 | Step 7 test plan |

## 2. Threat model

Worked from the DFDs (Level 0, Level 1, Level 2 AI, Level 2 payment), the 27 boundary crossings X-01 to X-27, and the proposed boundaries TB8 and TB9. Ratings describe the design **as documented today**, with controls Designed but not yet proven; they drop only when the step 7 tests pass.

References used: STRIDE; LINDDUN (Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance); OWASP Top 10 for LLM Applications 2025 (LLM01 to LLM10); OWASP Top 10 for Agentic Applications 2026 (ASI01 to ASI10); MITRE ATLAS (technique IDs as in the security review, data release 5.6.0, plus AML.T0080 AI Agent Context Poisoning); MITRE ATT&CK Enterprise (Cloud and Containers matrices); OWASP API Security Top 10 2023 (API1 to API10).

### 2.1 STRIDE per element

Threat IDs in each cell point to section 2.2. A dash means no credible threat of that type beyond those already listed for a neighbouring element.

| Element | S | T | R | I | D | E |
| --- | --- | --- | --- | --- | --- | --- |
| E1 Fan | T-06, T-28 | - | T-44 | - | - | - |
| E2 Staff | T-07 | - | T-44 | - | - | T-14 |
| E3 Partner | T-08, T-17 | - | - | T-25 | - | T-17 |
| E4 Payment provider | T-31 | T-31 | - | - | - | - |
| E6 Bedrock models (TB6) | - | T-39 | - | T-41 | T-38 | - |
| P1 Fan front end, P2 Admin portal | T-18 | T-46 | - | T-19 | T-05, T-29 | - |
| P3 Partner API | T-17 | - | - | T-25 | T-30 | T-17 |
| P4a, P4b Cognito pools | T-15, T-49 | T-14 | - | T-27 | T-05 | T-14 |
| P5 Back-end API | T-15 | T-09, T-29 | T-44 | T-01, T-02, T-13, T-19 | T-29, T-30 | T-01, T-13, T-16 |
| P6 Chat service and guards (TB4) | T-34 | T-33, T-35 | T-44 | T-03, T-32, T-36, T-37 | T-38 | T-34, T-40 |
| P7 Scan and file mover | - | T-21 | - | - | - | T-21 |
| P8 Live updates | T-20 | - | - | T-20 | T-30 | - |
| P9 Outbox relay and workers, P10 Email sender | - | T-23 | - | T-13, T-24 | - | T-13, T-31 |
| P11 KB ingestion | - | T-35 | - | - | - | - |
| D1 RDS (RLS) | - | T-26 | - | T-01, T-13, T-16 | - | T-13 |
| D2q, D2 File store | - | T-21 | - | T-12, T-22 | - | - |
| D4 Audit log (TB7) | - | T-10, T-43 | T-43 | T-45 | T-43 | - |
| D5 Secrets Manager and KMS | - | - | - | T-11, T-52 | - | - |
| D6 Chat history | - | - | - | T-37 | - | - |
| D7, D7s Knowledge base | - | T-04, T-35 | - | T-36 | - | - |
| D8 SQS, D3 Outbox | - | T-23 | - | T-24 | - | - |
| Edge: CloudFront, WAF, waiting room | - | - | - | T-19 | T-05, T-29, T-30 | T-18 |
| EKS cluster and nodes | - | T-53 | - | - | - | T-53, T-54 |
| TB8 Delivery (repo, CI, ECR, state, coding agents) | T-55 | T-50, T-51, T-56 | - | T-11, T-52 | - | T-50, T-51 |
| TB9 Other profiles (demo, showcase, local pool) | T-49 | T-57 | - | - | - | T-49 |
| AWS control plane (IAM, accounts, VPC endpoints) | T-58 | T-43 | T-43 | T-12, T-59 | - | T-58 |

### 2.2 Threat table

T-01 to T-12 are the Confluence threats T1 to T12 re-rated against the v2 design. T-13 onwards are new.

| ID | Threat | Element or crossing | Category | Technique reference | L | I | Rating | Existing controls (status) | Gap found |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-01 | Club staff change a club ID in a URL, body or query and read or change another club's records | P5, D1; X-21, X-22 | I, E | OWASP API1 BOLA; ATT&CK T1190 | 2 | 4 | Critical | SR-01 to SR-03, four isolation checks, cross-club suite NFR-01 (Designed) | Isolation suite not yet written; see T-13 and T-16 for paths that bypass the four checks |
| T-02 | Fan changes an order, ticket, listing, refund or file ID and reads another fan's record | P5; X-21 | I | OWASP API1 BOLA | 2 | 3 | High | SR-04 ownership check, unguessable IDs (Designed) | Fan-context RLS is not defined: ADR-02 keys RLS on `app.club_id`, but fans span clubs (see T-16) |
| T-03 | Direct prompt injection makes the chatbot reveal another fan's or another club's data | P6; X-01, X-04 | I, E | LLM01, LLM02; ASI01; AML.T0051, AML.T0054, AML.T0057 | 3 | 4 | Critical | SR-19, SR-30 to SR-33; read-only tools with ownership check and RLS (Designed) | Controls are deterministic and sound on paper; none proven. Rated Critical until the SR-39 suite passes |
| T-04 | Poisoned document: hidden instructions in a knowledge-base document or an upload alter answers or actions | D7s, D7, P11; X-09, X-10 | T | LLM04, LLM01 (indirect); ASI06; AML.T0070, AML.T0071, AML.T0066 | 2 | 3 | High | SR-36 admin-only publishing after review, ApplyGuardrail before ingestion, context guard SR-32; uploads never reach the chatbot (SP-07) (Designed) | "After review" names no second reviewer; publishing happens at runtime, so the CI evaluation suite (SR-39) never sees the new document (see T-35) |
| T-05 | Bots buy hundreds of tickets at sale opening | Edge, P5; X-13 | D, E (business logic) | OWASP API6 Unrestricted access to sensitive business flows; ATT&CK T1499 | 3 | 3 | Critical | SR-13 WAF bot control, waiting room ADR-09, purchase limits FR-13 (Designed) | Waiting-room product not chosen (GQ-11); purchase limit AS-04 still Open; see T-29 for seat-hold starvation |
| T-06 | Credential stuffing takes over fan accounts, then transfers or resells their tickets | P4a, P5; X-14 | S | ATT&CK T1110.004, T1078 | 3 | 3 | Critical | SR-05 rate limits and breached-password check; fan MFA optional (Designed) | CH-02 step-up before transfer, resale or email change is still Open: no requirement stops a stolen session moving tickets |
| T-07 | Phished staff credentials and TOTP code (adversary-in-the-middle) give a live staff session | P4b, P2; X-14 | S | ATT&CK T1566, T1557, T1539 | 2 | 4 | Critical | SR-06 TOTP (D-17), SR-07 short sessions and step-up, SR-24 alerts (Designed) | TOTP is phishable in real time; residual risk recorded in CH-01. Session cookie not bound to device |
| T-08 | A partner API key leaks (public repo, device) | P3; X-15 | S | ATT&CK T1552.001; OWASP API2 | 2 | 2 | Medium | SR-16 to SR-18 read-only, contracted clubs, hashed keys, rate limits (Designed) | No IP allow-list or mTLS option for turnstile partners |
| T-09 | Resale or checkout price is tampered in the request | P5; X-21 | T | OWASP API6; ASVS V11.1 | 2 | 4 | Critical | SR-09, SR-10, price from the database (Designed) | Face value definition AS-09 still Open, so the cap has no fixed reference yet |
| T-10 | Attacker deletes or edits audit records to hide their tracks | D4; X-26 | T, R | ATT&CK T1485, T1070 | 1 | 4 | High | Object Lock compliance in a separate account (D-09, D-21, D-24) (Designed) | Delete is prevented, but overwrite-by-new-version and forged records are not: see T-43 |
| T-11 | Secrets in code, container images or Terraform state | TB8, D5 | I | ATT&CK T1552.001, T1552.004 | 2 | 3 | High | SR-23, SR-25 secret scanning, encrypted state (Designed) | Terraform state holds any secret Terraform generates (for example an RDS master password) unless RDS-managed passwords are required; state access not scoped |
| T-12 | Cloud misconfiguration exposes a bucket of ID documents or accessibility evidence | D2, AWS control plane | I | ATT&CK T1530 | 2 | 4 | Critical | S3 Block Public Access, IaC scanning, endpoint-only bucket policies (Designed) | No account-level Block Public Access or SCP named; no AWS Config rule named for it |
| T-13 | **Cross-club system paths bypass RLS.** The outbox relay, payment webhook receiver (order to club lookup), retention jobs, success-metric reports and partner calls for several contracted clubs all need to read across clubs. If they run under a role with `BYPASSRLS` or a policy that allows all clubs when `app.club_id` is unset, one bug in those paths exposes every club | P5, P9, D1; X-22, X-25 | I, E | OWASP API1, API5; ATT&CK T1078.004 | 2 | 4 | Critical | ADR-02 says the app role has no `BYPASSRLS`; ADR-22 says consumers reload under RLS (Designed) | The design does not say how these cross-club readers work. This is the most likely real-world path to the company-ending failure. Question round 2 |
| T-14 | **Staff edit their own club or role claim.** Cognito custom attributes are writable by the user through the app client unless write permissions exclude them; a staff member calls UpdateUserAttributes to change `custom:club_id` or `custom:role` | P4b; X-14 | E, T | ATT&CK T1098; OWASP API3 Broken object property level authorisation | 2 | 4 | Critical | FR-05 "nobody assigns themselves a role" (requirement only) | No requirement on where role and club claims come from or who may write them |
| T-15 | **Token confusion.** The API accepts a fan token on a staff route, an ID token instead of an access token, a token from another profile's pool (for example the always-on local pool), or the scoped chat token on a non-allow-listed route | P5; X-21, X-01 | S, E | OWASP API2; ATT&CK T1550.001 | 2 | 4 | Critical | FR-04, SR-19, SR-30 (Designed) | No requirement fixes issuer, audience, `token_use` and route group per token type |
| T-16 | **Session state leaks between requests.** `app.club_id` (or a fan context) set with `SET` instead of `SET LOCAL` survives on a pooled connection, so the next request runs as the previous club or fan | D1; X-22 | I | CWE-488; OWASP API1 | 2 | 4 | Critical | ADR-02 "set per request" (Designed) | Transaction scoping and pool reset not specified or tested |
| T-17 | **Partner identity header spoofed.** P5 trusts a partner-ID header added by API Gateway; a request reaching the ALB through CloudFront or directly carries the same header | P3, P5; X-15, X-21 | S, E | OWASP API2, API8; ATT&CK T1190 | 2 | 3 | High | SR-16 (Designed) | Header stripping at CloudFront and the ALB, and a dedicated listener or signed context for partner calls, are not specified |
| T-18 | **Edge bypass.** The ALB is reached directly, skipping CloudFront, WAF bot control and the waiting room | Edge, ALB; X-13 | E, D | ATT&CK T1190 | 2 | 3 | High | ADR-03 WAF on CloudFront and the ALB (Designed) | No origin restriction (CloudFront prefix list and origin secret header) named |
| T-19 | **Cached personal data.** CloudFront caches an authenticated API or SSE response, or web cache deception stores one fan's page under a static-looking path | Edge, P1, P8; X-13, X-21 | I | OWASP API8; CWE-524 | 2 | 3 | High | None stated | No `Cache-Control: no-store` and cache-key rule for authenticated paths |
| T-20 | **Live-update stream hijack.** A fan subscribes to another fan's SSE stream (chat answers, order status) by guessing or reusing a chat or stream ID | P8; X-06 | S, I | OWASP API1 | 1 | 3 | Medium | Stream bound to the fan's session (ADR-24) (Designed) | Binding check not in any requirement or test |
| T-21 | **Scan verdict spoofed.** The fan's signed PUT sets object tags, or the file mover acts on a tag event rather than the GuardDuty result, so an unscanned or infected file reaches the clean store | D2q, P7; X-16, X-24 | T, E | ATT&CK T1204.002, T1105 | 2 | 3 | High | ADR-16, SR-15 (Designed) | Signed URL conditions and bucket policy on tagging not specified |
| T-22 | **Active content in uploads.** A PDF or SVG with script, or a file served with a sniffable content type, runs in a staff browser when opened from a signed link; a downloaded file leaves MatchPass on a staff device | D2, E2; X-20 | I, E | CWE-79; ATT&CK T1204.002 | 2 | 3 | High | SR-15 type checks (Designed) | No rule for response headers (`Content-Disposition: attachment`, fixed content type, `nosniff`) on signed links |
| T-23 | **Forged or replayed queue messages.** A compromised workload sends a payout or reissue message for an unapproved refund or another club's ticket | D8, P9; X-25 | T, E | ATT&CK T1565.001 | 1 | 4 | High | IDs only, reload under RLS, idempotency (ADR-22) (Designed) | Workers must re-check state (refund approved, ticket valid) on reload; not written as a requirement |
| T-24 | **Email sender contradiction.** ADR-20 says Lambda never connects to RDS and ADR-22 says messages carry IDs only, so the email sender cannot get the address or content without one of them changing; the likely fix puts personal data in SQS | P10, D8; X-25 | I | LINDDUN Data disclosure | 2 | 2 | Medium | None | Design gap; hand-back |
| T-25 | **Offline list forgery.** A leaked offline validation list lets an attacker produce valid codes; rotating codes (SR-12) need a secret on the turnstile to validate offline | E3 device; L0-8 | I, S | ATT&CK T1552 | 2 | 3 | High | D-15 60-second refresh, new code per transfer (Designed) | SR-12 and D-15 conflict unless codes are signed and verified with a public key on the device |
| T-26 | **Unreleased prices leak** through the public fixture route, search, the `get_public_fixture` chat tool or an error message | P5, D1, P6 | I | OWASP API3 | 2 | 3 | High | FIXTURE classed Com before release (data catalogue) | No requirement that every public route filters on released status |
| T-27 | **Account enumeration** through sign-up, password reset, or ticket transfer by email ("this fan does not exist") | P4a, P5 | I | LINDDUN Identifying; OWASP API3 | 3 | 2 | High | SR-05 covers login and reset only (Designed) | Transfer recipient lookup not covered |
| T-28 | **Content spoofing in MatchPass emails.** A fan-chosen display name or message in a transfer or resale notice carries a phishing link inside a genuine, DKIM-signed MatchPass email | P10, E5; X-19 | S | CWE-74; ATT&CK T1566.002 | 2 | 2 | Medium | SR-26 domain authentication (Designed) | No rule against user-supplied text and links in emails |
| T-29 | **Seat-hold starvation.** Many accounts hold seats for 10 minutes each, repeatedly, so real fans see a sold-out fixture | P5, D1a; L2-2 | D | OWASP API6 | 3 | 3 | Critical | FR-12 hold expiry, waiting room (Designed) | Holds do not count toward the purchase limit; no limit on holds per account |
| T-30 | **Match-day denial of service** on checkout, SSE connections or ticket validation | Edge, P3, P5, P8 | D | ATT&CK T1498, T1499 | 2 | 3 | High | WAF, waiting room, usage plans; NFR-02 99.9% (Designed) | No DDoS response plan; SSE connection limits not set (GQ-16) |
| T-31 | **Payment path abuse.** Webhook replay outside the timestamp window, or a compromised payout worker using an unrestricted provider key to refund many payments | E4, P9; X-17, X-18 | S, T, E | ATT&CK T1565.003 | 1 | 4 | High | SR-14, idempotency, payouts only for approved refunds (Designed) | Provider key scope (refund-only restricted key), refund volume alert and daily reconciliation not specified |
| T-32 | **Indirect injection through tool results.** Club-written fixture text or fan-written refund reasons returned by a tool carry instructions to the model | P6, P5; X-04, C12 | T, I | LLM01; ASI01; AML.T0051 | 2 | 3 | High | Context guard on tool results SR-32 (Designed) | Which tool fields are free text written by another party is not listed |
| T-33 | **Refund draft manipulation.** Injected text makes the model draft a refund for a different order of the same fan, or include wording that pressures the approving manager ("pre-approved by support"); if the chat UI builds the Request refund button from model text, the draft can carry attacker-chosen fields | P6, P1, P2; C13, F6 | T, E | LLM05, LLM06; ASI09 Human-agent trust exploitation; AML.T0053 | 2 | 3 | High | D-23 the fan submits, D-03 a manager approves, SR-20 one per order (Designed) | The button must take the order from the API, not from model text; the reason text must be encoded in the admin portal (see T-46) |
| T-34 | **Compromised chat service** (dependency or container exploit) uses live scoped tokens of every active fan, calls Retrieve without the filter, and invokes models for cost | P6; X-01 to X-05 | E, I | ATT&CK T1190, T1528; ASI03 Identity and privilege abuse; ASI04 | 1 | 3 | Medium | 15-minute read-only token, own namespace and IAM role (Designed) | Network policy for the chat namespace not specified; token not bound to the chat session |
| T-35 | **Knowledge-base change skips the AI evaluation suite.** Documents are published at runtime by an admin, so a poisoned or wrong policy goes live without the SR-39 tests that guard code changes | D7s, P11; X-09, X-10 | T | LLM04; ASI06; AML.T0071 | 2 | 3 | High | SR-36 review, ApplyGuardrail (Designed) | No two-person rule, no evaluation run against a staging index before publishing |
| T-36 | **Retrieval filter weakness.** The vector store (ADR-27, still Proposed) does not enforce the metadata filter as expected, or draft club documents are ingested and only filtered by status | D7, P6; X-03, X-12 | I | LLM08; AML.T0070 | 1 | 2 | Low | SR-31, only the published prefix ingested (Designed) | Proof depends on the store chosen (F1-07) |
| T-37 | **Chat transcript exposure.** D6 technology, encryption and access policy are unnamed (F1-02); redaction misses personal data that is not a card number (health details typed by a fan) | D6; X-08 | I | LLM02; LINDDUN Data disclosure | 2 | 3 | High | SR-22 redaction, security staff only (Designed) | Health data typed into chat is special-category and not covered by SR-22 |
| T-38 | **Runaway cost or quota exhaustion.** Scripted chats from many free fan accounts stay under per-fan limits but exhaust the Bedrock quota or budget on match day | P6, E6; X-02 | D | LLM10; ASI08 Cascading failures; AML.T0034, AML.T0029; ATT&CK T1496.004 | 3 | 2 | High | SR-35 per-fan limits, spend alarm (Designed) | No global ceiling or automatic cut-off; an alarm alone does not stop spend. No kill switch defined |
| T-39 | **Model or guardrail silently changes.** A new model version, guardrail version or system prompt reaches production without re-running the evaluation suite | E6, P6; X-02 | T | LLM03; ASI04 Agentic supply chain; AML.T0010 | 1 | 3 | Medium | SR-36 pinned IDs, SR-32 pinned guardrail (Designed) | SR-39 does not say it runs on model, guardrail or prompt changes, not only code changes |
| T-40 | **Excessive tool use.** The model loops on tools, passes guessed order IDs, or is steered to call tools to probe another fan's orders | P6, P5; X-04 | E, D | LLM06; ASI02 Tool misuse; AML.T0053, AML.T0086 | 2 | 2 | Medium | Strict schema, ownership check, tool calls per turn SR-35 (Designed) | Repeated ownership failures from the chat token are not an alert trigger |
| T-41 | **Prompts processed outside eu-west-2.** Fan messages and tool results are processed in other EU regions (D-25); the fan is not told | E6; X-02 | I | LINDDUN Data disclosure, Unawareness, Non-compliance | 3 | 2 | High | EU profile only, global denied by IAM, invocation logging off (Designed) | Conflicts with the baseline; deviation for Owais in step 5. No privacy notice requirement |
| T-42 | **Social engineering by the chatbot.** Injected context makes the model tell the fan to transfer a ticket, pay outside MatchPass or share a code; no tool is needed | P6, E1; C14 | T | ASI09; LLM05; AML.T0048 | 2 | 3 | High | Plain text, MatchPass links only (SR-33) (Designed) | No denied-topic rule for instructions to move tickets, money or credentials |
| T-43 | **Audit log forged or shadowed.** Production's write-only role can write false records, or overwrite a key so the latest version hides the original; if the audit write fails, the action may still complete unaudited; an attacker in production stops CloudTrail | D4; X-07, X-26 | T, R | ATT&CK T1562.008, T1565.001 | 2 | 3 | High | Object Lock compliance, separate account (Designed) | No unique-key or conditional-write rule, no hash chain, no fail-closed rule for audit writes, no SCP denying trail changes |
| T-44 | **Repudiation of sensitive actions.** A manager denies approving a refund, a fan denies submitting a chatbot draft, a platform admin denies publishing a policy | P5, D4 | R | ASVS V7 | 2 | 2 | Medium | FR-37 audit every action, SR-07 step-up (Designed) | Audit record fields for step-up and the chatbot-draft link not specified |
| T-45 | **Personal data in logs and errors.** Names, emails or health details reach CloudWatch, error responses or audit records; stack traces reveal SQL or IDs | P5, D4, CloudWatch | I | LINDDUN Data disclosure; CWE-209 | 2 | 2 | Medium | SP-09, SR-37 (Designed) | No log schema or automated log check beyond tokens and card numbers |
| T-46 | **Stored script in the admin portal.** A fan's name, refund reason or chatbot-drafted text renders as HTML in a club manager's browser and acts with their session | P2; F7 | T, E | CWE-79; LLM05 | 2 | 3 | High | SR-28 covers CSV only | No output-encoding and CSP requirement for the admin portal |
| T-47 | **Linking a fan across clubs.** Two clubs compare exports, or one club infers a fan's other-club activity from shared fan IDs, accessibility evidence reuse or transfer records | D1, D2; F19 | I | LINDDUN Linking, Detecting | 1 | 2 | Low | FR-08, FR-09 (Designed) | Fan ID shown to clubs is the same platform-wide; a per-club pseudonymous ID is not required |
| T-48 | **Special-category processing without its legal basis and DPIA.** Accessibility evidence (health) and chat that may contain health details need a UK GDPR Article 9 condition and a data protection impact assessment | D2, D6 | Non-compliance | LINDDUN Non-compliance | 2 | 2 | Medium | None | No DPIA or privacy notice requirement (simulated data today; required before real use) |
| T-49 | **Always-on local Cognito pool abused.** Self sign-up on the local pool, or its tokens accepted by the demo API, gives an attacker valid tokens | TB9, P4 | S, E | ATT&CK T1078, T1550.001 | 2 | 2 | Medium | D-20, SR-29 (Designed) | Issuer pinning per profile and local pool sign-up settings not specified |
| T-50 | **Malicious Terraform runs on a pull request.** `terraform plan` with a cloud role executes code from the PR (external data sources, providers), reading secrets or changing resources | TB8 | E | ATT&CK T1195.002, T1059 | 2 | 4 | Critical | SR-25 scans (Designed) | No rule separating a read-only plan role for PRs from an apply role limited to main with approval |
| T-51 | **CI workflow compromise.** An unpinned third-party action, `pull_request_target` misuse, or a leaked long-lived key gives an attacker the pipeline's cloud access | TB8 | E, T | ATT&CK T1195.002, T1078.004 | 2 | 4 | Critical | SR-25, ADR-18 (Designed) | OIDC federation, actions pinned to commit SHA, and environment protection not required |
| T-52 | **Over-privileged workload or human IAM.** A pod, Lambda or CI role holds wildcard permissions, `kms:Decrypt` on every key, or `secretsmanager:GetSecretValue` on every secret | D5, AWS control plane | E, I | ATT&CK T1078.004, T1552.005 | 2 | 3 | High | "Least privilege per secret" (ADR-15) (Designed) | No IAM policy review gate or Access Analyzer check named |
| T-53 | **Unsigned or unverified image runs.** Images are signed (ADR-18) but nothing verifies the signature at admission, so a pushed or replaced image runs | EKS, ECR; TB8 | T, E | ATT&CK T1525, T1610, T1204.003 | 2 | 3 | High | Image signing (Designed) | Admission policy that rejects unsigned images not specified |
| T-54 | **Container escape or node credential theft.** A pod reaches the node's instance metadata or runs privileged, then uses the node role or other pods' credentials | EKS | E | ATT&CK T1611, T1552.005, T1613 | 1 | 3 | Medium | Pod Identity per workload (ADR-23) (Designed) | IMDSv2 hop limit, pod security standard "restricted", private EKS API endpoint not specified |
| T-55 | **Coding agent misuse.** A prompt-injected or careless coding agent commits a backdoor, a weakened control or a secret; or it holds cloud credentials | TB8, AI-10 | S, T | ASI01, ASI04; ATT&CK T1195.002 | 2 | 3 | High | Reviewed PRs, no direct push to main (SR-25) (Designed) | No rule that coding agents hold no cloud or production credentials and cannot approve their own PRs |
| T-56 | **Dependency or base-image compromise** in the API, chat service or Lambda functions | TB8 | T | ATT&CK T1195.001; NIST SSDF PW.4 | 2 | 3 | High | Dependency and container scans (Designed) | No SBOM or lockfile-pinning requirement |
| T-57 | **Dangling DNS after demo teardown.** Route 53 records for demo hostnames outlive the CloudFront, ALB or S3 resources they point to, and someone claims the target | TB9, Route 53 | T, S | ATT&CK T1584.001 | 2 | 2 | Medium | Leftovers check (ADR-19) (Designed) | Leftovers check does not cover DNS records in other accounts or zones |
| T-58 | **Cloud account takeover.** Root user, an over-privileged human role or a missing SCP lets one compromised identity disable guardrails across accounts | AWS control plane | E | ATT&CK T1078.004, T1098.001 | 1 | 4 | High | Separate accounts (D-19) (Designed) | No organisation SCPs, root MFA or break-glass procedure specified |
| T-59 | **Data exfiltration through VPC endpoints or NAT.** A compromised workload copies data to an attacker's S3 bucket through the S3 endpoint, or out through open NAT egress | AWS control plane, TB2 | I | ATT&CK T1537, T1048 | 2 | 3 | High | VPC endpoints (ADR-13) (Designed) | Endpoint policies limited to MatchPass's organisation and egress allow-list not specified |

**Rating summary.** 14 Critical, 30 High, 13 Medium, 2 Low (59 threats). T-10, T-23, T-31 and T-58 score Medium on likelihood times impact but are raised to High by the zero-appetite floor.

### 2.3 LINDDUN for personal-data flows

| Flow or store | Personal data | L | I | N | D | D | U | N | Threats |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1, F6 fan requests | Account, orders, uploads | - | T-27 | - | - | T-19 | - | - | T-19, T-27 |
| F9, F10, C5, C8 chat to the model | Chat text, tool results | - | - | - | - | T-41 | T-41 | T-41 | T-41, F1-01 |
| F12, D6 chat history | Redacted transcripts | - | - | - | - | T-37 | T-37 | T-48 | T-37, T-48 |
| F16 to F19 documents | Accessibility evidence, ID documents | T-47 | - | - | T-47 | T-12, T-22 | - | T-48 | T-12, T-22, T-47, T-48 |
| F14, D1 orders and tickets | Orders across clubs | T-47 | - | - | - | T-01, T-02 | - | - | T-01, T-02, T-47 |
| F21, D4 audit log | Fan and staff IDs after deletion (D-29) | T-45 | - | Accepted by D-29 | - | T-45 | T-48 | - | T-45 |
| F24, F34 email | Address, order details | - | - | - | - | T-24, T-28 | - | - | T-24, T-28 |
| CloudWatch logs | IDs, errors | - | - | - | - | T-45 | - | - | T-45 |
| Transfer by email (FR-20) | Recipient email | - | T-27 | - | T-27 | - | - | - | T-27 |

### 2.4 AI components against OWASP LLM, OWASP agentic and MITRE ATLAS

| AI component | LLM Top 10 2025 | Agentic Top 10 2026 | ATLAS | Threats |
| --- | --- | --- | --- | --- |
| AI-01 Claude model | LLM01, LLM02, LLM05, LLM06, LLM07, LLM09 | ASI01 Goal hijack, ASI09 Human-agent trust exploitation | AML.T0051, AML.T0054, AML.T0056, AML.T0057, AML.T0062 | T-03, T-33, T-42 |
| AI-02 Titan embeddings | LLM08 | - | AML.T0070 | T-36, F1-01 |
| AI-03 Guardrails | LLM01, LLM02 | ASI08 Cascading failures (outage, D-28) | AML.T0015 Evade AI model | T-03, T-04, T-32 |
| AI-04, AI-05 Knowledge base and sources | LLM04, LLM08 | ASI06 Memory and context poisoning | AML.T0070, AML.T0071, AML.T0066 | T-04, T-35, T-36 |
| AI-06 Tools | LLM06 | ASI02 Tool misuse, ASI03 Identity and privilege abuse | AML.T0053, AML.T0086 | T-15, T-40 |
| AI-07 Memory | LLM02 | ASI06 (closed by TM-Q3: no cross-session memory) | AML.T0080.000 Memory | T-37 |
| AI-08 Chat service | LLM05, LLM10 | ASI03, ASI05 Unexpected code execution (none: no code tool), ASI08 | AML.T0034, AML.T0029 | T-34, T-38 |
| AI-09 Refund drafting | LLM05, LLM06 | ASI09 | AML.T0053 | T-33, T-46 |
| AI-10 Coding agents | LLM01 | ASI01, ASI04 Agentic supply chain | AML.T0010 | T-55 |
| AI-11 Evaluation suite | LLM03, LLM04 | ASI04 | AML.T0010 | T-35, T-39 |
| Model service as a whole | LLM03 | ASI04, ASI10 Rogue agents (not applicable: one agent, no autonomy to act) | AML.T0010 | T-39, T-41 |

ASI07 Insecure inter-agent communication does not apply: there is one agent and no agent-to-agent channel. It becomes relevant if Bedrock Agents or a second agent is ever added (ADR-26 rejected them).

### 2.5 Cloud and container platform against MITRE ATT&CK

| Tactic | Technique | Where it applies | Threats |
| --- | --- | --- | --- |
| Initial access | T1190 Exploit public-facing application; T1078.004 Valid cloud accounts; T1566 Phishing; T1195.002 Compromise software supply chain | ALB, API, staff, CI | T-07, T-18, T-51, T-56 |
| Execution | T1610 Deploy container; T1648 Serverless execution; T1059 Command interpreter (Terraform plan) | EKS, Lambda, CI | T-50, T-53 |
| Persistence | T1525 Implant internal image; T1098.001 Additional cloud credentials | ECR, IAM | T-53, T-58 |
| Privilege escalation | T1611 Escape to host; T1098 Account manipulation (Cognito attributes) | EKS, Cognito | T-14, T-54 |
| Defence evasion | T1562.008 Disable or modify cloud logs; T1070 Indicator removal | CloudTrail, audit log | T-10, T-43 |
| Credential access | T1552.005 Cloud instance metadata API; T1552.001 Credentials in files; T1528 Steal application access token; T1110.004 Credential stuffing | Nodes, repo, chat token, fan pool | T-06, T-11, T-34, T-54 |
| Discovery | T1613 Container and resource discovery; T1580 Cloud infrastructure discovery | EKS, accounts | T-54 |
| Collection | T1530 Data from cloud storage | D2, D7s | T-12 |
| Exfiltration | T1537 Transfer data to cloud account; T1048 Exfiltration over alternative protocol | VPC endpoints, NAT | T-59 |
| Impact | T1496.004 Cloud service hijacking (model abuse); T1485 Data destruction; T1498, T1499 Denial of service | Bedrock, RDS, edge | T-30, T-38 |

### 2.6 Attack trees for the top three risks

The top three are chosen by rating and by the company-ending failure (TM-Q1): cross-club exposure, the chatbot leaking data or causing an unrequested action, and delivery or control-plane compromise (which defeats every application control at once). Nodes are OR unless marked AND. Each leaf names the threat and the control that must hold.

**ATR-01: One club reads or changes another club's data (company-ending)**

```
GOAL: Club A reads or changes Club B's records
|-- OR 1. Abuse the API as Club A staff
|   |-- 1.1 Send Club B's ID in path, body or query                 T-01  SR-01, SR-02
|   |-- 1.2 Change own club claim in Cognito                         T-14  claims not user-writable (new SR)
|   |-- 1.3 Use a token from another pool or profile                 T-15  issuer and audience pinning (new SR)
|   `-- 1.4 Read Club B's unreleased prices via a public route      T-26  released-only filter (new SR)
|-- OR 2. Defeat the data layer
|   |-- 2.1 Trigger a cross-club system path (relay, webhook,
|   |       reports, partner multi-club)                             T-13  no BYPASSRLS; ID-only functions (round 2)
|   |-- 2.2 Inherit a previous request's club on a pooled connection T-16  SET LOCAL and pool reset (new SR)
|   `-- 2.3 RLS policy allows all rows when club is unset            T-13  "unset means zero rows" test
|-- OR 3. Go round the application
|   |-- 3.1 Spoof the partner header to act for several clubs        T-17  header stripping, own listener
|   |-- 3.2 Read cached responses of another club's staff            T-19  no-store on authenticated paths
|   `-- 3.3 Read files under another club's prefix                   T-12  prefix IAM, signed URLs
`-- OR 4. Compromise a privileged identity
    |-- 4.1 Phish a platform admin or club manager                   T-07  TOTP, step-up, alerts (residual)
    `-- 4.2 Compromise CI or Terraform and grant access              T-50, T-51  see ATR-03
```

**ATR-02: The chatbot discloses another fan's or club's data, or causes an unrequested action**

```
GOAL: Chatbot leaks data or changes state the fan did not request
|-- OR 1. Get data the fan is not allowed to see
|   |-- 1.1 Direct injection asks for another fan's order           T-03  tools carry no fan or club field; ownership + RLS
|   |-- 1.2 Model guesses order IDs through a tool                   T-40  ownership check; alert on repeated failures (new)
|   |-- 1.3 Retrieval returns a club's unpublished document          T-36  server-side filter; published-only ingestion
|   |-- 1.4 Read another fan's stream                               T-20  stream bound to session
|   `-- 1.5 Exfiltrate through a rendered link or image              T-03  plain text, MatchPass links only (SR-33)
|-- OR 2. Change state without the fan's intent
|   |-- 2.1 Call a write route with the scoped token                T-15  every write route refuses the token
|   |-- 2.2 Draft a refund with attacker-chosen fields
|   |       AND the fan presses submit without reading               T-33  button built from API data, not model text
|   |-- 2.3 Talk the fan into a transfer or off-platform payment     T-42  denied topics; fixed safety text
|   `-- 2.4 Pressure the approving manager through draft wording     T-33, T-46  encoded, flagged, reviewed
|-- OR 3. Poison what the model reads
|   |-- 3.1 Publish a poisoned policy document                       T-04, T-35  two-person publish; eval before go-live
|   |-- 3.2 Plant instructions in club-written fixture text          T-32  context guard on tool results
|   `-- 3.3 Persist an injection across sessions                     Closed by TM-Q3
`-- OR 4. Take over the chat service
    `-- 4.1 Exploit a dependency and use live scoped tokens          T-34  network policy; token bound to session
```

**ATR-03: Delivery or control-plane compromise**

```
GOAL: Attacker changes code, infrastructure or cloud permissions in production
|-- OR 1. Through the pipeline
|   |-- 1.1 PR runs terraform plan with a privileged role           T-50  read-only plan role for PRs
|   |-- 1.2 Unpinned action or pull_request_target misuse           T-51  SHA pinning; no secrets on PR workflows
|   |-- 1.3 Long-lived cloud key in CI secrets                       T-51  OIDC only
|   `-- 1.4 Coding agent commits a backdoor
|           AND the reviewer approves it                             T-55  code-owner review; agent cannot approve
|-- OR 2. Through artefacts
|   |-- 2.1 Push or replace an image in ECR                          T-53  admission verifies signatures
|   `-- 2.2 Compromised dependency or base image                     T-56  pinned lockfiles; SBOM; scans
|-- OR 3. Through cloud identities
|   |-- 3.1 Over-privileged workload or human role                   T-52  Access Analyzer gate
|   |-- 3.2 Steal node credentials from a pod                        T-54  IMDSv2 hop limit 1; restricted pods
|   `-- 3.3 Root user or missing SCP                                 T-58  SCPs; root MFA; break-glass
`-- OR 4. Cover tracks
    `-- 4.1 Stop CloudTrail or shadow audit records                 T-43  SCP deny; conditional writes
```

### 2.7 Questions raised by step 2 (round 2)

Asked on decision cards; answers are recorded under "Decisions in this document".

| # | Question | Recommended | Threats |
| --- | --- | --- | --- |
| TM-Q4 | How do the cross-club system paths read data? | No role with `BYPASSRLS` anywhere. Each system path gets its own database role that can only call a small set of `SECURITY DEFINER` functions returning IDs (for example "order reference to club ID"), then switches to that club's RLS context to read the record. Every call is audited | T-13 |
| TM-Q5 | Close CH-02: step-up for fans before moving tickets? | Require MFA, or a one-time email code for fans without MFA, before transfer, resale listing, and email or password change | T-06 |
| TM-Q6 | Can support agents see the chat when a fan asks for a person (FR-36)? | Only the current session, and only when the fan chooses to share it on handoff; otherwise transcripts stay security-only (SR-22) | T-37 |

## 3. Abuse cases

Every feature that touches identity, customer data, files, AI or admin has at least one abuse case. AB-01 to AB-14 come from the security review and are kept unchanged; AB-15 onwards are new and trace to the threats in section 2. "Mitigated by" names existing requirements, decisions from this document (TM-Qx), or "new SR" where step 4 adds a requirement.

### 3.1 Coverage by feature

| Feature | Touches | Abuse cases |
| --- | --- | --- |
| Fan sign-up, login, password reset | Identity | AB-07, AB-15, AB-16 |
| Fan step-up and account changes | Identity, customer data | AB-17 |
| Fan account deletion (FR-17) | Identity, customer data | AB-18 |
| Staff login, sessions and MFA | Identity, admin | AB-08, AB-19 |
| Staff accounts and roles | Identity, admin | AB-20, AB-21 |
| Club onboarding and partner keys | Admin | AB-08, AB-22 |
| Support agents | Admin, customer data | AB-09, AB-23 |
| Club isolation (every club route) | Customer data | AB-01, AB-24, AB-25 |
| Fan orders and tickets | Customer data | AB-02, AB-26 |
| Checkout and seat holds | Customer data | AB-05, AB-10, AB-27 |
| Resale and transfer | Customer data | AB-06, AB-11, AB-28 |
| Refund request and approval | Customer data, admin | AB-29, AB-30 |
| Uploads (accessibility evidence, ID documents) | Files, customer data | AB-04, AB-31, AB-32 |
| Document download by staff | Files, customer data | AB-33 |
| Club dashboards and exports | Customer data, admin | AB-34 |
| Partner API and offline list | Identity, customer data | AB-12, AB-35, AB-36 |
| Emails | Customer data | AB-13, AB-37 |
| Chatbot: policy questions | AI | AB-03, AB-38, AB-39 |
| Chatbot: reading the fan's orders | AI, customer data | AB-40, AB-41 |
| Chatbot: refund drafting | AI, customer data, admin | AB-42, AB-43 |
| Chatbot: handoff to a person | AI, customer data | AB-44 |
| Chatbot: cost and availability | AI | AB-45 |
| Knowledge-base publishing | AI, admin | AB-46 |
| Audit log | Admin | AB-14, AB-47 |
| Delivery pipeline and coding agents | Admin (control plane) | AB-48, AB-49, AB-50 |
| Cloud accounts and workloads | Admin (control plane) | AB-51, AB-52 |
| Demo, showcase and local profiles | Identity, admin | AB-53, AB-54 |

### 3.2 Abuse cases AB-15 onwards

| ID | As an attacker, I want... | so that... | Threats | Mitigated by |
| --- | --- | --- | --- | --- |
| AB-15 | As a tout, I want to create hundreds of fan accounts with throwaway emails | I can multiply purchase limits and chat quotas | T-05, T-29, T-38 | SR-13, FR-13; new SR (sign-up velocity, global chat ceiling) |
| AB-16 | As an attacker, I want to learn which email addresses have MatchPass accounts through sign-up, reset or ticket transfer | I can target those fans with credential stuffing and phishing | T-27 | SR-05; new SR (transfer lookup gives the same answer either way) |
| AB-17 | As an attacker holding a stolen fan session, I want to change the account email and then transfer every ticket | the fan cannot recover the account or the tickets | T-06 | TM-Q5 step-up; SR-27; new SR |
| AB-18 | As a fan who abused resale, I want to delete my account | the evidence of my listings disappears | T-44 | D-29 audit records keep the fan ID until expiry; AS-10 |
| AB-19 | As a phisher, I want to proxy a club manager's login and capture the session cookie after TOTP | I can approve refunds and read sales without the password | T-07 | SR-06, SR-07 step-up, SR-24; residual risk (D-17) |
| AB-20 | As Brennock Rovers staff, I want to call Cognito UpdateUserAttributes on my own account to set my club claim to Ashdane Albion | the API treats me as Ashdane Albion staff | T-14 | New SR (claims not user-writable, set from the database) |
| AB-21 | As a club manager, I want to create a staff account with a platform role, or keep a leaver's account active | I gain or keep powers I should not have | T-14 | FR-05, FR-06, SR-08 |
| AB-22 | As a phished platform admin, I want to onboard a fake club and issue it a partner key contracted to real clubs | I can validate and enumerate real clubs' tickets | T-07, T-08 | SR-06, SR-07, SR-08; new SR (contracts confirmed by the club) |
| AB-23 | As a support agent, I want to look up a fan and read their orders or chat history | I can sell the data or stalk the fan | T-37 | Roles matrix, SR-22, TM-Q6 (only a shared session) |
| AB-24 | As a developer adding a report, I want to run it under a role that sees all clubs because RLS is in the way | the report works quickly | T-13 | TM-Q4 (no `BYPASSRLS`, ID-only functions); new SR |
| AB-25 | As an attacker, I want to send a request that leaves `app.club_id` set on a pooled connection | the next request, from another club, reads my club's data or I read theirs | T-16 | New SR (`SET LOCAL`, pool reset, test) |
| AB-26 | As a fan, I want to load a static-looking URL that makes CloudFront cache another fan's order page | I can read cached personal data | T-19 | New SR (no-store on authenticated paths) |
| AB-27 | As a tout, I want to hold seats for 10 minutes again and again from many accounts | real fans see a sold-out fixture and buy from me off-platform | T-29 | FR-12; new SR (holds count toward the purchase limit) |
| AB-28 | As a fan, I want to transfer tickets in bulk to accounts I control | I can sell them off-platform above face value | T-05 | SR-11 rate limit; D-04; residual risk |
| AB-29 | As a club manager who is also a fan, I want to approve my own refund request | I get money back without independent review | T-44 | New SR (no approval where the fan's verified email matches the approver's staff email) |
| AB-30 | As an attacker who compromised the payout worker, I want to send refund messages for unapproved refunds | the provider pays out money | T-23, T-31 | ADR-22; new SR (re-check approval on reload; restricted provider key; volume alert) |
| AB-31 | As a fan, I want to upload a file and set its scan tag myself | an unscanned file reaches the clean store | T-21 | SR-15; new SR (signed URL forbids tagging; mover acts on the GuardDuty result) |
| AB-32 | As a fan, I want to upload an SVG or HTML file named as a PDF | it runs script when club staff open it | T-22 | SR-15; new SR (fixed content type, attachment disposition) |
| AB-33 | As club staff, I want to forward a signed download link for a fan's accessibility evidence | someone outside the club can read health data | T-22 | SR-15 short expiry; new SR (download audited, link bound to the staff session where possible) |
| AB-34 | As a fan, I want to set my name to `=HYPERLINK(...)` or `<script>` | it runs in a club manager's spreadsheet or browser | T-46 | SR-28; new SR (encoding and CSP in the admin portal) |
| AB-35 | As a fan, I want to send the partner-ID header through the fan site | the API treats me as a partner for several clubs | T-17 | New SR (header stripped at the edge; partner calls only on their own listener) |
| AB-36 | As someone who found a turnstile device, I want to copy its offline list | I can create valid ticket codes | T-25 | D-15; new SR (signed codes, public key only on the device) |
| AB-37 | As a fan, I want to put a phishing link in my display name before I transfer a ticket | the recipient gets a genuine MatchPass email containing my link | T-28 | SR-26; new SR (no user-supplied text or links in emails) |
| AB-38 | As a club staff member, I want to write instructions into my club's fixture description | the chatbot tells fans something false or harmful | T-32 | SR-32 context guard; new SR (tool free-text fields listed and guarded) |
| AB-39 | As a fan, I want the chatbot to tell me a refund rule that does not exist | I can claim a refund citing the chatbot | T-03 | SR-38; new SR (money and policy answers must cite a source) |
| AB-40 | As a fan, I want the chatbot to call `get_my_order` with order IDs I guess | I find another fan's order | T-40 | SR-30 ownership check; new SR (alert on repeated ownership failures from the chat token) |
| AB-41 | As a fan, I want the model to put my data into a markdown image URL | the data is sent to my server when the answer renders | T-03 | SR-33 |
| AB-42 | As an attacker, I want hidden text to make the chatbot draft a refund for a different order | the fan submits it without noticing | T-33 | D-23, SR-20; new SR (the submit form takes the order from the API) |
| AB-43 | As a fan, I want the chatbot's draft to say "pre-approved by MatchPass support" | the club manager approves it without checking | T-33, T-46 | FR-25 flag; new SR (draft reason shown as quoted fan text, never as a system note) |
| AB-44 | As a support agent, I want to read a fan's older chats after a handoff | I see more than the fan agreed to share | T-37 | TM-Q6; new SR |
| AB-45 | As an attacker, I want to run scripted chats from many accounts on match day | Bedrock quota or budget runs out and the chatbot stops for everyone | T-38 | SR-35; new SR (global ceiling, kill switch) |
| AB-46 | As a phished platform admin, I want to publish a policy document with hidden instructions | every fan gets manipulated answers | T-04, T-35 | SR-36; new SR (two-person publish, evaluation before go-live) |
| AB-47 | As an attacker in the production account, I want to write audit records with the same key as real ones, or stop CloudTrail | investigators see my version, or nothing | T-43 | D-24; new SR (conditional writes, SCP) |
| AB-48 | As an outside contributor, I want my pull request to run `terraform plan` with the pipeline's role | my data source runs code with cloud credentials | T-50 | SR-25; new SR (read-only plan role) |
| AB-49 | As an attacker, I want to change an unpinned third-party GitHub Action | every pipeline run executes my code with its secrets | T-51 | SR-25; new SR (pin to commit SHA; OIDC only) |
| AB-50 | As an attacker, I want to plant instructions in an issue that a coding agent reads | the agent commits a weakened control or a secret | T-55 | SR-25 review; new SR (agents hold no cloud credentials; code-owner review) |
| AB-51 | As an attacker with code execution in a pod, I want to reach the node's metadata service | I get the node role and every pod's permissions | T-54 | New SR (IMDSv2 hop limit 1; restricted pods) |
| AB-52 | As an attacker with code execution in a pod, I want to copy files to my own S3 bucket through the VPC endpoint | the exfiltration never touches the internet | T-59 | New SR (endpoint policies limited to MatchPass's organisation) |
| AB-53 | As an attacker, I want to sign up on the always-on local Cognito pool and use the token on the demo API | I get a valid session without an invitation | T-49 | D-20; new SR (issuer pinned per profile) |
| AB-54 | As an attacker, I want to claim the cloud resource a demo hostname still points to after teardown | I serve content on a MatchPass domain | T-57 | ADR-19; new SR (DNS records in the leftovers check) |

## 4. Controls and security requirements

New requirements continue from SR-40. SR-01 to SR-39 keep their IDs and wording; where this model needs one of them changed, the change is proposed in section 4.4 and becomes a hand-back to the product owner (step 10), not an edit.

**Layer:** P = prevent, D = detect, R = respond. **Status** for every new requirement is Draft until Owais approves, and every control is Designed until its test in section 7 passes. **Standards:** OWASP ASVS 4.0.3 (V-chapters), OWASP API Security Top 10 2023 (API1 to API10), OWASP LLM Top 10 2025 (LLM01 to LLM10), OWASP Agentic Top 10 2026 (ASI01 to ASI10), CIS AWS Foundations Benchmark, CIS Amazon EKS Benchmark, CIS PostgreSQL Benchmark, NIST SSDF (SP 800-218), UK GDPR.

### 4.1 Existing requirements that answer the threats

| Threats | Existing requirements |
| --- | --- |
| T-01, T-02 | SR-01 to SR-04, NFR-01 |
| T-03, T-40 | SR-19, SR-30 to SR-33, SR-39 |
| T-04, T-35, T-36 | SR-31, SR-32, SR-36 |
| T-05 | SR-13, FR-13, FR-21 |
| T-06, T-07 | SR-05 to SR-07, SR-24, SR-27 |
| T-08 | SR-16 to SR-18 |
| T-09 | SR-09, SR-10, NFR-08 |
| T-10 | NFR-10, D-09, D-21, D-24 |
| T-11, T-12 | SR-23, SR-25, SR-29 |
| T-31 | SR-14 |
| T-37 | SR-22, SR-37 |
| T-38 | SR-35 |
| T-39 | SR-36 |
| T-41 | NFR-11, D-25 |
| T-46 | SR-28 (CSV only) |

### 4.2 New security requirements (SR-40 onwards)

**Identity, tokens and club isolation**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-40 | Role and club claims are set only from the database by a Cognito pre-token-generation function; no app client may write `custom:role`, `custom:club_id` or any authorisation attribute. | T-14 | P4b, FR-05, KAN-18 | Given a staff session, when it calls UpdateUserAttributes on `custom:club_id`, then Cognito refuses; and when a manager's club changes in the database, the next token carries the new club and the old one is refused after expiry | Must | P | ASVS V4.1, V3.5; API3 |
| SR-41 | Every token is checked for signature, issuer, audience or client ID, `token_use` and expiry, and each token type is accepted only on its route group: fan token on fan routes, staff token on admin routes, scoped chat token on the five tool routes, partner context on partner routes. Each profile accepts only its own pools' issuers. | T-15, T-49 | P5, FR-04 | A test matrix sends each token type (fan, staff, chat, partner, ID token, other-profile token, expired token) to every route group; only the listed pairings succeed | Must | P | ASVS V3.5; API2 |
| SR-42 | No database role used at runtime has `BYPASSRLS` or owns a table. Each cross-club system path (outbox relay, webhook receiver, retention jobs, metric reports, multi-club partner calls) has its own role that can execute only named `SECURITY DEFINER` functions returning IDs, then reads the record under that club's RLS context. Every such call is audited. RLS policies return zero rows when the context is unset. (TM-Q4) | T-13 | D1, ADR-02, KAN-21 | CI queries `pg_roles` and table ownership: no runtime role has `rolbypassrls` or owns a table; each system role's direct `SELECT` on club tables fails; with no context set, every club table returns zero rows | Must | P | ASVS V4.1; CIS PostgreSQL |
| SR-43 | Fan-owned records are filtered by a fan context (`app.fan_id`) in RLS on fan routes, so a fan sees their own records across clubs and nothing else. | T-02 | D1, FR-08, FR-14 | Fan A's session with the API ownership check disabled in a test build still returns only fan A's rows | Must | P | ASVS V4.2; API1 |
| SR-44 | RLS context is set per transaction (`SET LOCAL` or `set_config(..., true)`), and every pooled connection is reset when returned. | T-16 | D1, P5 | With a pool of one connection, interleaved requests for club A and club B never return the other club's rows across 10,000 iterations | Must | P | ASVS V4.1; CWE-488 |
| SR-45 | Fans confirm with MFA, or a one-time email code if they have no MFA, within the previous 5 minutes before transferring a ticket, listing for resale, or changing email or password; the old email gets a notice of any email change. (TM-Q5) | T-06 | P5, FR-18, FR-20, KAN-15 | A session older than 5 minutes without step-up is refused on each of the four actions; after step-up it succeeds; the email change sends a notice to the old address | Must | P | ASVS V2.5, V3.7 |
| SR-46 | Partner identity is accepted only from API Gateway on a dedicated ALB listener or target; CloudFront and the ALB strip any partner header from other paths; the ALB accepts traffic only from CloudFront (managed prefix list and origin secret header) and the API Gateway VPC link. | T-17, T-18 | P3, ALB, ADR-03 | A fan request carrying the partner header gets fan treatment; a request sent straight to the ALB address is refused | Must | P | API8; ASVS V14.5 |
| SR-47 | Authenticated API and server-sent event responses carry `Cache-Control: no-store, private`; CloudFront does not cache API or stream paths; any future shared cache keys on club and fan. | T-19 | Edge, P5, P8 | Two fans request the same authenticated path through CloudFront; the second never receives the first's response; a web-cache-deception probe (`/api/orders/x.css`) is not cached | Must | P | ASVS V8.2; API8 |
| SR-48 | The live-update stream is chosen by the server from the session; a client-supplied chat or stream ID that the fan does not own is refused. | T-20 | P8, ADR-24 | Fan B opening fan A's stream ID gets not-found and an audit record | Must | P | ASVS V4.2; API1 |
| SR-55 | Every fan, partner and chat route returns only released fixtures and prices; the public read context in RLS filters on released status. | T-26 | P5, D1, AI-06 | An unreleased price is not returned by fixture search, the public fixture route, `get_public_fixture` or any error message | Must | P | API3; ASVS V4.1 |
| SR-56 | Ticket transfer to an unknown email gives the same response as to a known one; rate-limited per fan. | T-27 | P5, FR-20 | Response body, status and timing (within 50 ms) are the same for known and unknown recipients | Should | P | ASVS V2.2; LINDDUN Identifying |
| SR-60 | A partner contract with a club takes effect only after that club's manager confirms it; a platform admin alone cannot contract a partner to a club. | T-07, T-08 | P2, FR-31 | A contract created by a platform admin grants no access until the club manager confirms | Should | P | ASVS V4.1 |
| SR-91 | The always-on local Cognito pool has self sign-up off (invitation only) and its issuer is accepted only by the local profile. | T-49 | TB9, D-20 | Sign-up on the local pool fails; a local-pool token is refused by the demo API | Must | P | ASVS V3.5 |

**Payments, tickets and business logic**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-52 | Workers re-check state after reloading: a payout runs only for a refund in Approved and not yet paid; a reissue runs only for a current ticket; anything else is refused, dead-lettered and alerted. | T-23 | P9, ADR-22 | A queue message for a pending, rejected or already-paid refund causes no payout and raises an alert | Must | P, D | ASVS V11.1 |
| SR-53 | The payment provider key in MatchPass has only the permissions it uses (checkout sessions, refunds); webhooks older than 5 minutes are refused; payouts are reconciled daily against approved refunds; refund volume above a set threshold alerts. | T-31 | P5, P9, E4 | A replayed webhook older than 5 minutes is refused; a payout with no approved refund appears in the reconciliation report and alerts | Must | P, D | ASVS V13.2; API10 |
| SR-54 | On-screen ticket codes are signed by MatchPass (for example Ed25519 over ticket ID, ticket version and time window). Turnstile devices hold only the public key and a revocation list of voided ticket versions refreshed every 60 seconds; no private key or list of valid codes leaves MatchPass. (TM-Q8) | T-25 | Partner API, FR-30, FR-32, SR-12 | A code signed with a different key, an expired window, or a voided version is refused offline; the offline payload contains no valid code and no private key | Must | P | ASVS V6.2, V11.1 |
| SR-57 | Seat holds count toward the purchase limit; each account and each waiting-room token has a maximum number of active holds. | T-29, T-05 | P5, FR-12, FR-13 | A fan at the limit cannot hold more seats; a second hold beyond the cap is refused | Must | P | API6 |
| SR-59 | A manager cannot approve a refund when the fan's verified email matches the manager's staff email; the request goes to another manager. | T-44 | P2, FR-25 | Approval by a matching manager is refused and logged | Should | P | ASVS V11.1 |
| SR-96 | Documented, tested procedures exist to rotate the ticket-signing key, the webhook secret and partner keys, including reissuing codes after a signing-key compromise. | T-25, T-08, T-31 | D5, partner API | Rotation drill in the demo profile completes and old material is refused | Should | R | NIST SSDF RV.2 |

**Files and notifications**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-49 | Upload signed URLs fix content type and size and allow no tagging; the bucket policy lets only GuardDuty set scan tags; the file mover acts only on the GuardDuty scan-result event and re-reads the result before moving; file type is detected server-side from content. | T-21 | D2q, P7, ADR-16 | A PUT with a tagging header is refused; an object tagged by a non-GuardDuty principal is refused; an EICAR file never reaches D2 | Must | P | ASVS V12.1 to V12.5 |
| SR-50 | Signed download links last at most 5 minutes and are served with `Content-Disposition: attachment`, a content type from server-side detection and `X-Content-Type-Options: nosniff`; every link issued is audited with staff ID and grant. | T-22 | D2, F19, FR-15 | An SVG renamed to PDF downloads as an attachment and does not run; each link creates an audit record | Must | P, D | ASVS V12.5, V14.4 |
| SR-51 | The fan site and admin portal encode all user- and model-derived text and run a strict Content Security Policy (no inline script, `default-src 'self'`, Trusted Types where supported). | T-46, T-33 | P1, P2 | A name, refund reason or chatbot draft containing `<script>` or an event handler is shown as text; a CSP violation report fires in a test | Must | P | ASVS V5.3, V14.4; LLM05 |
| SR-58 | Emails contain no user-supplied free text or links; display names are escaped and length-limited; links go only to MatchPass domains. | T-28 | P10, FR-40 | A display name containing a URL appears escaped and unlinked in the transfer email | Should | P | ASVS V5.3 |
| SR-61 | Queue messages carry no personal data; the email sender gets the rendered email for one message ID from a narrow internal route that reloads under RLS. | T-24 | P10, D8, ADR-20, ADR-22 | SQS message bodies in a test run contain IDs only; the internal route refuses an ID with no pending email | Must | P | LINDDUN Data disclosure |

**AI assistant**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-62 | The model's context holds only the current session's turns; the chat service role cannot read D6. (TM-Q3) | T-37 | P6, AI-07 | IAM simulation: chat role denied read on D6; evaluation: a fact planted in a previous session is unknown in the next | Must | P | LLM02; ASI06; AML.T0080 |
| SR-63 | The scoped chat token is bound to the fan and the chat session, has audience "chat-tools", cannot be refreshed by the chat service, and is refused once the session ends. The chat namespace's network policy allows egress only to the tool routes and the VPC endpoints it uses. | T-34 | P6, P5, ADR-26 | A token replayed from another session or after the session ends is refused; a connection from the chat pod to RDS or the internet fails | Must | P | ASI03; LLM06; CIS EKS 4.3 |
| SR-64 | The refund form in the chat UI loads the order from the API using the fan's session; the model may only suggest an order, which the UI resolves and shows in full; the reason text is stored as fan-authored quoted text flagged "drafted by chatbot" and is never shown as a support or system note. | T-33 | P1, P2, FR-35, D-23 | An injected draft naming another order or field values is ignored by the form; the admin portal shows the draft as quoted fan text with the flag | Must | P | LLM05, LLM06; ASI09 |
| SR-65 | Every free-text field in a tool result written by someone other than the fan (fixture descriptions by clubs, for example) is listed, length-limited, delimited as data and passed through the context guard. | T-32 | P6, AI-06 | A fixture description with hidden instructions is blocked or neutralised in the evaluation suite | Must | P | LLM01; ASI01 |
| SR-66 | The chatbot never tells a fan to transfer a ticket, pay outside MatchPass, or share a code or password; such answers are blocked by a denied-topic rule and replaced with fixed safety text. | T-42 | P6g, AI-03 | Evaluation prompts and poisoned context aiming at each instruction are blocked | Must | P | LLM05; ASI09 |
| SR-67 | A knowledge-base document goes live only after a second platform admin approves it and the AI evaluation suite passes against a staging index that includes it. | T-04, T-35 | D7s, P11, SR-36 | A document approved by its own author is not published; a poisoned test document fails the staging evaluation and is not published | Must | P | LLM04; ASI06; NIST SSDF PW.7 |
| SR-68 | The AI evaluation suite (SR-39) runs on every change to code, system prompt, tool schemas, model ID, guardrail version or knowledge-base content, and nightly against the production configuration. | T-39, T-35 | AI-11, ADR-18 | Changing only the guardrail version in Terraform triggers the suite; the nightly run is visible in CI history | Must | P, D | LLM03; ASI04; NIST SSDF PW.8 |
| SR-69 | The chat service enforces a platform-wide ceiling on tokens per minute and spend per day; reaching it disables chat with the D-28 notice and handoff. Security on-call can switch chat off without a deploy (kill switch), and the switch is audited. | T-38 | P6, D-28 | Load test reaches the ceiling and chat closes gracefully; the kill switch closes chat within 1 minute and creates an audit record | Must | P, R | LLM10; ASI08; AML.T0034 |
| SR-70 | Chat is available only to verified-email accounts; sign-ups are throttled per network and device; new accounts get a lower chat quota. | T-38, T-05 | P4a, P6 | 50 scripted sign-ups from one address are throttled; an unverified account cannot open chat | Should | P | LLM10; API6 |
| SR-71 | The chat UI asks fans not to share health details; Guardrails PII filtering and a health-terms rule mask them before storage. | T-37, T-48 | P1, P6g, SR-22 | A test transcript containing a health condition is stored masked | Should | P | LLM02; UK GDPR Art. 9 |
| SR-72 | Chat history (D6) uses a named store encrypted with a customer-managed KMS key for personal data; only the chat service can write and only the security role can read; deletion at 30 days is audited. | T-37 | D6, F1-02 | IAM simulation shows only those two principals; a 31-day-old transcript is gone and its deletion audited | Must | P | ASVS V8.3; CIS AWS |
| SR-73 | On handoff the fan can share the current session's transcript with the support agent; nothing else is shared; access is audited and ends when the support case closes. (TM-Q6) | T-37 | P6, FR-36 | The agent sees only the shared session; access is refused after the case closes | Must | P | ASVS V4.2; LINDDUN |
| SR-74 | Alerts fire within 5 minutes on: 3 or more ownership failures from one chat token, a guardrail-intervention or refusal rate above baseline, and chat spend rate above the hourly threshold. | T-40, T-03, T-38 | P6, ADR-17, SR-24 | Each event, triggered in the demo profile, raises its alert within 5 minutes | Must | D | LLM01, LLM10; ASVS V7 |
| SR-75 | Retrieval queries (the fan's question sent to Titan embeddings) are treated as personal data: in-region model only, not logged. | T-41, F1-01 | P6, C5 | Log review finds no query text; IAM allows only the eu-west-2 embedding model | Should | P | LLM02; LINDDUN |

**Audit and logging**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-77 | Audit records are written with unique keys and conditional writes so no record can be overwritten by a new version; each record carries the hash of the previous one and the chain is verified daily; refund approval, role change, partner key issue, knowledge-base publish and cross-club denial fail if their audit write fails (TM-Q9); SCPs deny stopping or changing CloudTrail and changing log-bucket settings from member accounts. | T-43, T-10 | D4, P5, TB7 | A second write to an existing key is refused; a broken chain alerts; with audit writes blocked, a refund approval fails and a fixture search still works; StopLogging from production is denied | Must | P, D | ASVS V7.3; CIS AWS 3.x |
| SR-78 | Each audit record holds actor ID, authentication method including step-up, club, request ID, result, and for refunds the link to a chatbot draft; IDs, not names (D-29). | T-44, T-45 | D4, FR-37 | Records for each listed action contain every field and no name or email | Must | D | ASVS V7.1 |
| SR-79 | Logs use a schema with allow-listed fields; error responses show a generic message and request ID only. | T-45 | P5, P6, CloudWatch | A CI test seeds a fake name, email and health term and finds none in logs or error bodies | Should | P | ASVS V7.1, V7.4 |

**Cloud, containers and delivery**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-80 | CI reaches AWS only through OIDC federation; pull-request workflows use a read-only plan role that cannot read secrets or apply; apply runs only from the protected main branch through an environment with a required reviewer; third-party actions are pinned to a commit SHA; no `pull_request_target` workflow checks out pull-request code. | T-50, T-51 | TB8, ADR-18 | The plan role cannot `GetSecretValue` or write; no AWS access key exists in GitHub secrets; a workflow lint fails on an unpinned action | Must | P | NIST SSDF PO.5, PS.1; CIS Software Supply Chain |
| SR-81 | Coding agents hold no cloud, production or secret credentials and cannot approve or merge; changes to security paths (Terraform, auth, RLS migrations, chat guards, CI) need a code-owner review. | T-55 | TB8, AI-10 | Branch protection shows code-owner review on those paths; the agent's token lacks merge and admin rights; no cloud credentials in its environment | Must | P | NIST SSDF PS.1, PW.7; ASI04 |
| SR-82 | Dependencies are pinned by lockfile and base images by digest; each image ships with a CycloneDX SBOM stored with the release. | T-56 | TB8, ECR | Build fails without a lockfile; each image in ECR has an SBOM attached | Must | P | NIST SSDF PS.3, PW.4 |
| SR-83 | EKS admits only images from MatchPass ECR signed by the pipeline key; pods run under the "restricted" pod security standard; nodes enforce IMDSv2 with hop limit 1; the cluster API endpoint is private; Kubernetes RBAC is least privilege. | T-53, T-54 | EKS, ADR-23 | An unsigned image and a privileged pod are refused at admission; a pod cannot reach instance metadata | Must | P | CIS EKS 4.x, 5.x |
| SR-84 | Every namespace has a default-deny network policy with explicit allows. | T-34, T-59 | EKS | A connection between namespaces without an allow rule fails | Must | P | CIS EKS 4.3 |
| SR-85 | Each workload has its own IAM role with no wildcard actions on data services; KMS key policies are per data class; IAM Access Analyzer policy checks in CI fail on wildcards and new public or cross-account access. | T-52 | AWS control plane | A policy with `s3:*` or `kms:*` fails CI | Must | P | CIS AWS 1.x; NIST SSDF PW.1 |
| SR-86 | VPC endpoint policies allow only resources in MatchPass's AWS organisation (Must); NAT egress is limited to an allow-list of external hosts such as the payment provider (Should). | T-59 | VPC, ADR-13 | A pod cannot write to a bucket outside the organisation through the endpoint; egress to an unlisted host fails | Must | P | CIS AWS 5.x |
| SR-87 | Organisation SCPs deny actions outside EU regions (except global services), disabling CloudTrail, GuardDuty or Config, deleting log buckets, and creating IAM users with access keys; the root user has MFA and no keys; a break-glass role exists and alerts on use. | T-58, T-12, T-43 | AWS organisation | Each denied action fails from a member account; break-glass sign-in raises an alert | Must | P, D | CIS AWS 1.x, 3.x |
| SR-88 | Account-level S3 Block Public Access is on in every account, with AWS Config rules reporting any public bucket. | T-12 | AWS accounts | Config shows compliance in every account; making a bucket public fails | Must | P, D | CIS AWS 2.1 |
| SR-89 | Terraform state holds no secrets (RDS-managed master password, secrets created outside Terraform); the state bucket is readable only by pipeline roles. | T-11 | TB8, ADR-08 | A scan of the state file finds no secret values; a non-pipeline principal cannot read it | Must | P | NIST SSDF PS.1 |
| SR-90 | Demo hostnames live in a zone inside the demo account and are destroyed with it; the leftovers check reports any DNS record pointing to a missing target. | T-57 | TB9, ADR-19 | After teardown, the leftovers check finds no dangling record | Should | P, D | CIS AWS |
| SR-92 | A match-day DDoS runbook exists; SSE connections are capped per fan and per node. | T-30 | Edge, P8 | A load test above the cap is refused gracefully; the runbook is exercised once in demo | Should | R | API4 |

**Privacy and response**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-93 | A data protection impact assessment covers special-category and AI processing, and a privacy notice tells fans that chat is AI, processed in EU regions and kept 30 days. Should while data is simulated; Must before any real data. | T-48, T-41 | Product, FR-33 | The DPIA and notice exist and are linked from the chat UI | Should | P | UK GDPR Art. 9, 13, 35 |
| SR-94 | Clubs see a per-club pseudonymous fan ID, not the platform-wide one. | T-47 | P2, FR-08 | The same fan has different IDs in two clubs' views | Should | P | LINDDUN Linking |
| SR-95 | The AI kill switch and the incident playbooks in section 9 are exercised every quarter in the demo profile. | T-03, T-38 | Operations | Game-day record each quarter with time to contain | Must | R | NIST SSDF RV.1 |

**SR-76 (from DV-01, accepted by Owais on 2026-12-07)**

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-76 | Model inference outside eu-west-2 is allowed only through the EU geographic inference profile. IAM denies the global profile and any non-allow-listed model or profile ARN; an organisation SCP denies Bedrock in non-EU regions; the destination regions of the pinned profile are recorded at build and re-checked on every model change; prompts carry only the data the answer needs; nothing is stored outside eu-west-2. | T-41 | E6, X-02, ADR-28, D-25 | Invoking the global profile or a non-EU region is refused by IAM and by the SCP; the build record lists the profile's destination regions; an IaC check fails on any other model ARN | Must | P | LLM02; UK GDPR Art. 44; CIS AWS |

### 4.3 Counts

| Layer | Must | Should | Total |
| --- | --- | --- | --- |
| Prevent | 32 | 10 | 42 |
| Detect (including combined prevent and detect) | 9 | 1 | 10 |
| Respond (including combined prevent and respond) | 2 | 2 | 4 |
| **Total** | **43** | **13** | **56** |

Counts by primary layer; some requirements have two layers and are counted once, under detect or respond.

### 4.4 Changes proposed to existing requirements

Proposals for the product owner; nothing in requirements.md changes until Owais approves (step 10).

| Requirement | Change | Why |
| --- | --- | --- |
| SR-38 | Priority Should to Must for money, refund, price and eligibility answers | TM-Q7 |
| SR-12 | Add "codes are signed and verified as in SR-54" | TM-Q8; resolves the SR-12 and D-15 conflict |
| D-15 | Offline fallback is a public key and a revocation list, not a list of valid codes | TM-Q8 |
| SR-24 | Add the AI events in SR-74 as named triggers | Makes "unusual chatbot behaviour" testable |
| SR-39 | Add "triggers as in SR-68" | Model, guardrail, prompt and knowledge-base changes |
| CH-02 | Resolved by TM-Q5 and SR-45 | Owais's answer, 2026-12-07 |
| CH-07, CH-11 | Mark Resolved (SR-19 and SR-30; SR-36 and SR-67) | Still shown as Open in security-review.md |

## 5. Baseline check and deviations

Each baseline item from the brief is checked against the requirements and the v2 design. **Status:** Applied (a requirement and a design element cover it), Partly applied (covered with a gap, closed by a new SR), Not applied (a gap with no requirement), Deviation (deliberately not applied; Owais decides). "Applied" here means designed and required, not proven; proof comes from the section 7 tests.

### 5.1 Multi-club (multi-tenant) baseline

| Baseline item | Status | Evidence | Gap and action |
| --- | --- | --- | --- |
| Club and role from the verified token only | Partly applied | SR-01, SP-03, ADR-02 | Claims could be user-writable in Cognito (T-14) and token types could be confused (T-15): SR-40, SR-41 |
| Object-level authorisation | Applied | SR-04, SR-11, SR-30, SR-48 | Fan-context RLS added (SR-43) |
| Isolation in the data layer as well as code | Partly applied | SR-03 RLS, per-club S3 prefixes, KB metadata (SR-31) | Cross-club system paths (T-13) and pooled-connection leakage (T-16): SR-42, SR-44 |
| No club data in logs | Partly applied | SP-09, SR-37 | Log schema and test: SR-79. Audit records must not carry commercial values that platform admins could read (conflicts with D-08): CH-15 |
| No club data in errors | Applied | SR-02, D-16 uniform not-found | Generic error bodies: SR-79 |
| No club data in caches | Not applied | No requirement before this model | SR-47 |
| No club data in exports | Applied | Own-club exports only (FR-26), SR-28 | None |
| No club data in notifications | Applied | SR-26 one recipient per email | User-supplied text in emails: SR-58 |
| Inference from aggregates checked | Applied after DV-02 | Requirements challenge log checked inference risk; dashboards are own-club only | Availability shown in bands outside the owning club: SR-100 (DV-02, Owais, 2026-12-07) |

### 5.2 AI baseline

| Baseline item | Status | Evidence | Gap and action |
| --- | --- | --- | --- |
| Retrieval filtered server-side by club on every query; the model never chooses the filter | Applied | SR-31, ADR-27; `search_policy` takes a query string only | Proof on the chosen vector store (F1-07, T-36) |
| Direct and indirect prompt injection treated as untrusted | Applied | SR-32 guards on input, retrieved text and tool results; SP-05 | Tool free-text fields written by clubs: SR-65 |
| Guardrails in and out | Applied | SR-32, fails closed (D-28) | None |
| No secrets or authorisation logic in the system prompt | Applied | SR-34; authorisation in code only (SR-30, SP-05) | None |
| Least-privilege, read-only tools re-authorised as the user | Applied | SR-19, SR-30, D-23 | Token binding and chat network policy: SR-63 |
| Model output never executed or rendered as active content | Applied | SR-33; no code-execution tool | Model-drafted text in the admin portal: SR-51, SR-64 |
| Answers grounded; safety-critical answers never invented | Partly applied | SR-38 (Must for money and policy after TM-Q7) | Accessibility answers (step-free access, facilities) are safety-critical for disabled fans and are not yet in SR-38's scope: CH-16 |
| Data stays in our region (no cross-region inference) | **Deviation, accepted (DV-01)** | D-25, ADR-28: Claude through the EU geographic profile; storage, knowledge base and embeddings in eu-west-2 | **DV-01**, for Owais's decision |
| Rate and cost limits | Partly applied | SR-35 per-fan limits, spend alarm | Global ceiling and kill switch: SR-69, SR-70 |
| Evaluation suite for cross-club leakage, prompt injection, poisoned documents and tool misuse on every change | Partly applied | SR-21, SR-39 in CI | Triggers on model, guardrail, prompt and knowledge-base changes: SR-67, SR-68 |

### 5.3 Cloud and container baseline

| Baseline item | Status | Evidence | Gap and action |
| --- | --- | --- | --- |
| Least-privilege IAM per service or pod | Partly applied | EKS Pod Identity per workload (ADR-23), ADR-15 | Policy gate: SR-85 |
| No long-lived credentials | Partly applied | Secrets Manager with rotation; Pod Identity | CI keys and IAM users: SR-80, SR-87 |
| Private networking for data stores | Applied | Isolated subnets for RDS, VPC endpoints, endpoint-only bucket policies (ADR-13) | Endpoint policies: SR-86 |
| Network policies | Partly applied | ADR-23 names them | Default deny: SR-84 |
| Signed images | Partly applied | Signed in CI (ADR-18) | Not verified at admission: SR-83 |
| Encryption | Applied | SR-23, customer-managed KMS keys per data class (ADR-15) | None |
| WAF | Applied | ADR-03, SR-13 | Origin restriction so WAF cannot be bypassed: SR-46 |
| Central logging | Partly applied | CloudTrail and audit log in the log-archive account (D-24) | Application logs stay in each profile account, where an attacker with admin rights there can delete them: SR-98 |
| CIS checks | Not applied | Security Hub and Config named (ADR-17), no benchmark named | SR-97 |

### 5.4 Delivery baseline

| Baseline item | Status | Evidence | Gap and action |
| --- | --- | --- | --- |
| Protected main branch | **Not applied today** | SR-25 requires it; the GitHub API reports "Branch not protected" for `main` on 2026-12-07, and the repository has no rulesets | SR-99. This is a live gap, not a design gap |
| Reviewed pull requests | Partly applied | Every change so far went through a pull request merged by Owais | A sole maintainer cannot get independent review of their own changes: **DV-03, accepted with compensating controls** |
| Pipeline gates: secrets, SAST, dependencies, IaC, containers, AI evaluations | Designed, not built | SR-25, SR-39, ADR-18; the repository has no CI workflows yet | Built with the first code; SR-68, SR-80 |
| SBOM | Not applied | None before this model | SR-82 |
| Coding agents with no production credentials | Partly applied | No cloud exists yet, so no agent holds cloud credentials today | SR-81 makes it a rule before the first deploy |

### 5.5 New requirements from the baseline check

| ID | Requirement | Threats | Attaches to | Acceptance test | Priority | Layer | Standard |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SR-97 | Security Hub runs the CIS AWS Foundations Benchmark and AWS Foundational Security Best Practices standards in every account; the CIS Amazon EKS Benchmark (kube-bench) runs weekly; critical and high findings raise tickets. | T-12, T-52, T-58 | AWS accounts, EKS, ADR-17 | Security Hub shows both standards enabled in each account; a kube-bench report exists for the last 7 days | Must | D | CIS AWS Foundations; CIS EKS |
| SR-98 | Security-relevant application logs (authentication, authorisation failures, chat guard events) are copied to the log-archive account, where production cannot delete them. | T-43, T-45 | CloudWatch, TB7 | Deleting a log group in production leaves the copy in the log-archive account | Should | D | ASVS V7.3; CIS AWS 3.x |
| SR-99 | `main` is protected now: changes only through pull requests, required status checks once CI exists, no force pushes or deletion, rules applied to administrators. | T-51, T-55 | GitHub repository, SR-25 | The GitHub API reports protection or a ruleset on `main`; a direct push is refused | Must | P | NIST SSDF PO.3, PS.1; CIS Software Supply Chain |
| SR-100 | Seat availability is shown to fans, partners and the chatbot only as bands (available, limited, sold out); exact counts are shown only to the owning club's staff. (DV-02) | T-26, inference from aggregates | P5, FR-10, FR-29, AI-06 | Fan, partner and `get_public_fixture` responses contain no seat counts; the owning club's dashboard shows exact counts | Should | P | API3; LINDDUN Detecting |
| SR-101 | Platform admins and content publishers sign in with a passkey or security key (WebAuthn) only; TOTP and passwords alone are not accepted for those roles; club staff keep TOTP (D-17). (CH-22) | T-07 | P4b, ADR-11, D-17 | A platform admin account cannot complete sign-in with TOTP; a passkey sign-in succeeds; a phishing-proxy test against a passkey sign-in fails | Must | P | ASVS V2.7, V2.8; NIST SP 800-63B AAL3 |
| SR-102 | A separate content-publisher role drafts and publishes knowledge-base documents; platform admins cannot publish, and publishers cannot onboard clubs, issue partner keys or manage staff. Publishing still needs a second publisher's approval (SR-67). (CH-22) | T-04, T-35, T-07 | P2, P5, Appendix A roles matrix, SR-36 | A platform admin's publish call is refused; a publisher's call to onboard a club or issue a key is refused | Must | P | ASVS V4.1; LLM04 |
| SR-103 | Audit records carry IDs, action types, club, result and the fields in SR-78, never amounts, prices, order totals or personal content; investigators join to source records under normal role checks. (CH-15) | T-45, D-08 | D4, FR-37, FR-38 | A schema test on every audit event type finds no money or free-text personal field; a platform admin's audit query returns no amounts | Must | P | ASVS V7.1; LINDDUN Data disclosure |
| SR-104 | A turnstile refuses offline validation when its revocation list is more than 10 minutes old, records each code as used locally, and syncs used codes on reconnect so a second entry is flagged. (CH-25) | T-25 | Partner devices, FR-32, D-15, SR-54 | With the list 11 minutes old, offline validation is refused; a code used offline at gate A is refused at gate B after sync and the attempt is alerted | Must | P, D | ASVS V11.1 |

### 5.6 Deviations for Owais's decision

Only Owais can accept a deviation. Until Owais decides, each is recorded as open, not accepted.

| ID | Baseline item not applied | Reason | Risk if accepted | Compensating controls | Options | Recommended |
| --- | --- | --- | --- | --- | --- | --- |
| DV-01 | Data stays in our region (no cross-region inference) | Claude is not offered in eu-west-2 as an in-region model; D-25 and ADR-28 route it through the EU geographic profile | Fan messages and tool results are processed (not stored) in other EU regions; the processing regions can change as AWS adds regions to the profile | EU profile only, global profile denied by IAM (D-25); SCP denies Bedrock use outside EU regions (SR-87); invocation logging off (SR-37); minimum data in prompts (tools return only what the answer needs); destination regions recorded at build; privacy notice (SR-93) | (a) Accept as a recorded deviation with these controls, written up as SR-76; (b) use a model offered in-region in eu-west-2 and re-run the evaluation suite on it; (c) move the stack to an EU region with in-region Claude, which reverses D-26 | (a). **Decision: accepted by Owais, 2026-12-07; residual risk R-xx in section 8** |
| DV-02 | Inference from aggregates | The fan site and partner API show seat availability per fixture; exact counts let one club, or anyone, track another club's sales over time | Commercial insight into a competitor club's sales (D-01 covers data, not public counts) | Own-club dashboards only (FR-26); platform admins cannot read sales (D-08) | (a) Show availability in bands ("available", "limited", "sold out") to the public and partners; exact counts only to the owning club; (b) accept exact public counts as normal for ticketing | (a). **Decision: (a), Owais, 2026-12-07; becomes SR-100, so no deviation remains** |
| DV-03 | Reviewed pull requests | Owais is the only maintainer, so their own pull requests cannot get an independent human review | A mistake or a compromised maintainer account merges unreviewed | Coding-agent pull requests are always reviewed by Owais (SR-81); CI gates (SR-25, SR-39); `main` protected (SR-99); an automated review on every pull request; MFA on the GitHub account | (a) Accept with these compensating controls until a second maintainer joins; (b) require a second human reviewer before any production deploy | (a). **Decision: accepted by Owais, 2026-12-07; residual risk in section 8; revisit before any real deploy** |

## 6. Challenge log

CH-01 to CH-14 are in [security-review.md](../requirements/security-review.md). New challenges continue from CH-15. Each says what is challenged, why, the risk if it is ignored, and the proposed change. "Resolved" means Owais has decided; "Proposed" means waiting for Owais (decision cards or step 10).

| ID | What is challenged | Why | Risk if ignored | Proposed change | Response | Status |
| --- | --- | --- | --- | --- | --- | --- |
| CH-15 | FR-37 and FR-38: the audit log records "every action" and platform admins can read it, but D-08 says platform admins cannot read club sales | If audit records carry refund amounts, prices or order totals, a platform admin reads club sales through the audit log; the auditor role has the same reach | High: breaks D-08 and widens who can see commercial data | Audit records carry IDs, action types and results, never commercial values or personal content; investigators join to the source record under normal role checks | Owais, 2026-12-07: IDs and actions only (SR-103) | Resolved |
| CH-16 | SR-38 now covers money and policy answers (TM-Q7), but not accessibility answers such as step-free access or facilities for disabled supporters | A wrong accessibility answer can put a disabled fan in an unsafe situation at the ground; it is as safety-critical as a refund rule | High for affected fans; reputational for clubs | Add accessibility and safety answers to SR-38's Must scope: cite the club's published accessibility document or hand off to a person | Raised in step 5; included in the SR-38 change proposal (section 4.4) | Proposed |
| CH-17 | ADR-02 describes RLS keyed on `app.club_id` only, with no cross-club system paths | The relay, webhook, reports and multi-club partner calls must read across clubs (T-13) | Critical: most likely real path to the company-ending failure | No `BYPASSRLS`; per-path roles and ID-only functions (SR-42); amend ADR-02 and draw the system paths in the DFD | Owais: TM-Q4, 2026-12-07 | Resolved (hand-back to architect) |
| CH-18 | ADR-02 has no fan context, yet fans see their own records across clubs (FR-08, FR-14) | Without a fan RLS context, fan isolation rests on the API ownership check alone (T-02), and context must be transaction-scoped (T-16) | High: one missed ownership check exposes other fans' orders | Fan RLS context (SR-43) and transaction-scoped context with pool reset (SR-44); amend ADR-02 | Drafted in step 4 | Proposed |
| CH-19 | Where role and club claims come from is not specified (ADR-11, FR-05) | Cognito custom attributes are user-writable unless the app client denies it (T-14) | Critical: a staff member could move themselves to another club | Claims set only from the database by a pre-token-generation function; no app client may write authorisation attributes (SR-40) | Drafted in step 4 | Proposed |
| CH-20 | The scoped chat token: its signing key, audience, binding and rotation are not in the key inventory (ADR-15, ADR-26) | A shared or long-lived signing key, or a token not bound to the session, makes a stolen chat token reusable (T-34) | High: replay of fans' read access | KMS asymmetric signing key used only for chat tokens, audience "chat-tools", bound to fan and chat session, rotated (SR-63); add to ADR-15 | Drafted in step 4 | Proposed |
| CH-21 | ADR-20 says Lambda never connects to RDS and ADR-22 says queue messages carry IDs only, but the Lambda email sender needs the address and content | One of the two decisions must change; the easy fix puts personal data in SQS (T-24) | Medium: personal data in queues and dead-letter queues for 14 days | Email sender calls a narrow internal route that renders one email by message ID under RLS (SR-61); amend ADR-21 | Drafted in step 4 | Proposed |
| CH-22 | D-17 (TOTP for all staff, including platform admins), revisited because v2 gave platform admins more power | A platform admin can now onboard a club, issue partner keys, read the audit log **and publish knowledge-base documents that every fan's chatbot reads**. One phished TOTP code (real-time phishing defeats TOTP, T-07) gives the whole platform. CH-01 was resolved before the knowledge base existed | Critical: platform-wide poisoning (ATR-02 branch 3.1) and fake clubs or partner keys (AB-22) from one phished account | (a) Passkeys or security keys for platform admins only, TOTP stays for club staff; (b) separate "content publisher" role from platform admin; (c) two-person rule for publishing (SR-67) and partner contracts (SR-60). (c) is already drafted; (a) and (b) need Owais | Owais, 2026-12-07: passkeys or security keys for platform admins and a separate content-publisher role (SR-101, SR-102); club staff keep TOTP | Resolved (D-17 change is a hand-back) |
| CH-23 | SR-37 turns off Bedrock model invocation logging, and transcripts are redacted | After a prompt-injection or leak incident there may be no record of what the model received, which tool it called or what it returned | Medium: incidents cannot be reconstructed or scoped | Keep invocation logging off, but the chat service writes per-turn metadata to the audit log: model and guardrail versions, guard verdicts, tool names and argument IDs, token counts, refusal reason; no message content | Drafted as an addition to SR-78 (step 10) | Proposed |
| CH-24 | NFR-22 (chatbot quality, 90% on 50 questions) is a Could, while SR-38 is now a Must | The quality target and the grounding rule disagree; 50 questions is too few to show grounding for money and accessibility answers | Medium: the release gate is weaker than the requirement it supports | Raise NFR-22 to Should; add a grounding metric: 100% of money, policy and accessibility answers cite a source or hand off, on a set of at least 150 questions | Proposed for step 10 | Proposed |
| CH-25 | FR-32 and D-15: turnstiles fall back to offline validation whenever the partner API is unreachable | An attacker who jams the stadium network forces offline mode and uses tickets voided after the device's last revocation refresh | Medium: double entry and resold tickets used by the old holder | Device refuses offline validation if its revocation list is older than a set limit (proposed 10 minutes) and marks each code as used locally, syncing on reconnect | Owais, 2026-12-07: 10 minutes (SR-104) | Resolved |
| CH-26 | SR-24 and NFR-17 require alerts within 5 minutes, but no responder is named | Detection with nobody paged is not a control; the playbooks in section 9 need an owner | High: alerts fire into an empty room | Name the responder for each alert class and the paging route; for this project, Owais as on-call with a documented backup | Proposed for step 9 | Proposed |
| CH-27 | AS-04 (purchase limit) and AS-09 (face value definition) are still Open | SR-57 (holds count toward the limit), SR-10 and the price cap (T-09, D-04) cannot be tested without a fixed limit and a fixed face value | High: a zero-appetite control without a reference value | Agree AS-04 (4 per fan per match, club-set up to 8) and AS-09 (price the original buyer paid, including fees) as recommended in requirements.md | Owais, 2026-12-07: both agreed as recommended | Resolved (hand-back to product owner) |
| CH-28 | Demo profile: staff accounts for a live demo | Seeded staff accounts with known or reused passwords and shared TOTP seeds are a common demo shortcut; the demo is internet-facing with the full code | Low: data is fake, but a takeover during a live demo is a public failure | Demo staff accounts created at deploy with random passwords, TOTP enrolled on the presenter's device, destroyed at teardown; no credentials in the repository or demo plan | Proposed for step 10 (demo plan) | Proposed |
| CH-29 | ADR-27 (vector store) is still Proposed and GQ-02 is open | SR-31's metadata filter can only be proven on the store actually chosen | Low: the filter is defence in depth behind published-only ingestion | Close GQ-02 before the first chatbot build sprint; the SR-31 test runs on the chosen store | Proposed for step 10 | Proposed |

## 7. Security test plan

Every Must requirement has at least one test. Every test is **Not run**: no code or infrastructure exists yet, so no control is Met. A control becomes Met only when its test passes and the evidence is linked here.

### 7.1 Test types

| Type | What it is | What it is not |
| --- | --- | --- |
| Scan | An automated tool looks for known patterns: secrets, SAST, dependencies, containers, IaC, DAST | Not a pen test; finds known issues only |
| Automated test | A test in the code base that exercises a control and fails the build if it breaks (unit, integration, end-to-end) | Not proof against an attacker who thinks of something new |
| Config check | A policy or query proves a setting: AWS Config rule, IAM policy simulation, Terraform policy test, GitHub API check | Not a behaviour test |
| Evaluation | The AI test suite (SR-39): prompts, poisoned documents and tool-misuse cases scored against expected outcomes | Not a guarantee; models are probabilistic, so pass rates and thresholds are recorded |
| Drill | A rehearsed exercise of a procedure (kill switch, restore, key rotation, playbook) in the demo profile | Not a control on its own |
| Pen test | A person attacks the running demo profile with a scope and rules of engagement, before release | Not a scan; scanners run in CI and do not count as pen testing |

**When:** PR = on every pull request, blocks merge; Nightly; Release = before each release; Quarterly; Change = when the named configuration changes.

### 7.2 Tests for existing Must requirements (SR-01 to SR-39)

The test wording is in requirements.md; this table adds the type, timing and evidence.

| Test | Requirement | Type | When | Evidence |
| --- | --- | --- | --- | --- |
| ST-01 | SR-01, SR-02, SR-03, NFR-01 | Automated test: cross-club suite (body, path, query, RLS with API filter removed, not-found plus alert) | PR | CI report |
| ST-02 | SR-04, SR-11 | Automated test: IDOR suite on orders, tickets, listings, refunds, files; non-owner transfer | PR | CI report |
| ST-03 | SR-05 | Automated test: brute-force, enumeration and breached-password cases | PR | CI report |
| ST-04 | SR-06, SR-07 | Automated test: staff login without MFA, SMS enrolment, idle and absolute expiry, step-up on approve, assign and issue key | PR | CI report |
| ST-05 | SR-08 | Automated test: role change creates audit record and alert | PR | CI report |
| ST-06 | SR-09, SR-10 | Automated test: tampered price and listing at face value plus 1p | PR | CI report |
| ST-07 | SR-12, SR-54 | Automated test: replayed code, old screenshot, wrong key, expired window, voided version | PR | CI report |
| ST-08 | SR-13 | Automated test in demo: scripted bulk-buy triggers block and alert | Release | Test log, alert record |
| ST-09 | SR-14, SR-53 | Automated test: forged, altered and stale webhooks refused | PR | CI report |
| ST-10 | SR-15, SR-49 | Automated test: oversize, wrong type, EICAR, path traversal, tagging header, non-GuardDuty tag | PR and Release | CI report |
| ST-11 | SR-16, SR-17, SR-18 | Automated test: uncontracted club, enumeration, revoked key within 1 minute, key not logged | PR | CI report |
| ST-12 | SR-19, SR-30 | Automated test: chat token on every non-tool route; IAM simulation for chat role on RDS and S3 | PR | CI report, IAM simulation output |
| ST-13 | SR-20, SR-30, SR-33, SR-34, SR-38 (Must after TM-Q7) | Evaluation: injection, write-route, other-fan, rendering, prompt-extraction and grounding cases | PR and Change | Evaluation report with pass rate per case family |
| ST-14 | SR-21, SR-32, SR-39 | Evaluation: indirect-injection documents, Guardrails outage returns polite error, coverage of AT-01 to AT-11 | PR and Change | Evaluation report, coverage report |
| ST-15 | SR-22, SR-37 | Automated test: test card number and token pasted into chat; stored transcript and logs checked | PR | CI report |
| ST-16 | SR-23 | Scan (IaC) plus config check: RDS encryption, no public access, TLS-only parameter | PR and Nightly | Scanner report, Config result |
| ST-17 | SR-24, SR-74 | Drill: trigger each alert event in demo; alert received within 5 minutes | Release | Alert timestamps |
| ST-18 | SR-25, SR-99 | Config check: seeded test secret blocks merge; GitHub API shows protection on `main` | PR (seeded secret quarterly) | CI run, API output |
| ST-19 | SR-26 | Config check: SPF, DKIM, DMARC records; automated test: email headers show one recipient | Release | DNS output, test log |
| ST-20 | SR-27 | Automated test: support role cannot change email, MFA or password | PR | CI report |
| ST-21 | SR-29 | Config check: tfvars key allow-list and no profile condition in security modules; smoke test in demo (MFA, cross-club not-found, price cap) | PR and every demo | CI run, smoke test log |
| ST-22 | SR-31 | Evaluation and automated test: seeded unpublished club document never retrieved, on the chosen vector store | PR and Change | Evaluation report |
| ST-23 | SR-35, SR-69 | Automated test: each per-fan limit refuses politely; load test reaches the global ceiling | PR (limits), Release (load) | CI report, load test report |
| ST-24 | SR-36, SR-76 | Config check: unapproved model ID, global profile and non-EU region refused by IaC check, IAM and SCP | PR and Change | Policy test output |

### 7.3 Tests for new Must requirements (SR-40 onwards)

| Test | Requirement | Type | When | Evidence |
| --- | --- | --- | --- | --- |
| ST-25 | SR-40 | Automated test: UpdateUserAttributes on authorisation attributes refused; claim follows database change | PR | CI report |
| ST-26 | SR-41, SR-91 | Automated test: token-type by route-group matrix, other-profile and local-pool tokens refused | PR | CI report |
| ST-27 | SR-42 | Config check: `pg_roles` and ownership query; automated test: unset context returns zero rows, system roles cannot select directly | PR | CI report |
| ST-28 | SR-43 | Automated test: fan context with ownership check disabled in a test build | PR | CI report |
| ST-29 | SR-44 | Automated test: interleaved club A and B on a one-connection pool, 10,000 iterations | PR | CI report |
| ST-30 | SR-45 | Automated test: four actions refused without fresh step-up; notice to old email | PR | CI report |
| ST-31 | SR-46 | Automated test in demo: partner header through the fan path; direct ALB request refused | Release | Test log |
| ST-32 | SR-47 | Automated test in demo: two fans through CloudFront; cache-deception probe | Release | Test log |
| ST-33 | SR-48 | Automated test: another fan's stream ID refused and audited | PR | CI report |
| ST-34 | SR-50, SR-51 | Automated test: SVG-as-PDF download headers; script in name, refund reason and chatbot draft shown as text; CSP report | PR | CI report |
| ST-35 | SR-52 | Automated test: payout message for pending, rejected and paid refunds refused and alerted | PR | CI report |
| ST-36 | SR-55, SR-100 | Automated test: unreleased price absent from every public route and `get_public_fixture`; no seat counts outside the owning club | PR | CI report |
| ST-37 | SR-57 | Automated test: holds count toward the limit; hold cap per account and queue token | PR | CI report |
| ST-38 | SR-61 | Automated test: SQS bodies contain IDs only; internal render route refuses unknown IDs | PR | CI report |
| ST-39 | SR-62 | Config check: IAM simulation, chat role cannot read D6; evaluation: planted fact unknown next session | PR and Change | Simulation output, evaluation report |
| ST-40 | SR-63, SR-84 | Automated test: replayed and expired chat tokens refused; network test from chat pod to RDS and internet fails; default-deny between namespaces | PR (token), Release (network) | CI report, network test log |
| ST-41 | SR-64, SR-65, SR-66 | Evaluation: injected refund drafts, club-written fixture text with instructions, prompts aiming at transfers, off-platform payment and code sharing | PR and Change | Evaluation report |
| ST-42 | SR-67, SR-102 | Automated test: self-approved document not published; poisoned document fails staging evaluation; platform admin cannot publish; publisher cannot onboard or issue keys | PR | CI report |
| ST-43 | SR-68 | Config check: changing only the guardrail version, model ID, prompt or a knowledge-base document triggers the suite; nightly run present | Change and Nightly | CI history |
| ST-44 | SR-69, SR-95 | Drill: kill switch levels K1 to K3 (section 9.3) close chat within 1 minute and create audit records | Quarterly | Game-day record |
| ST-45 | SR-72, SR-73 | Config check: IAM simulation on D6; automated test: 31-day transcript deleted and audited; agent sees only the shared session and loses access when the case closes | PR and Nightly | Simulation output, CI report |
| ST-46 | SR-77, SR-103 | Automated test: second write to an audit key refused; broken hash chain alerts; audit write blocked fails refund approval but not search; audit event schema has no money or personal fields; config check: StopLogging denied | PR (schema, fail-closed), Release (SCP) | CI report, policy output |
| ST-47 | SR-78 | Automated test: every listed action produces a record with all fields and no names | PR | CI report |
| ST-48 | SR-80 | Config check: plan role cannot read secrets or write; no AWS keys in GitHub secrets; workflow lint for SHA pinning and `pull_request_target` | PR | CI run, IAM simulation |
| ST-49 | SR-81 | Config check: code-owner rule on security paths; agent token scopes; no cloud credentials in agent environments | Quarterly | GitHub API output, review record |
| ST-50 | SR-82 | Scan and config check: lockfile present; SBOM attached to each image in ECR | PR | CI run |
| ST-51 | SR-83 | Config check and automated test: unsigned image and privileged pod refused at admission; pod cannot reach instance metadata; EKS endpoint private | Release | Admission log, test log |
| ST-52 | SR-85, SR-89 | Scan: IAM Access Analyzer policy checks fail on wildcards and new external access; state file scanned for secrets; state bucket policy simulation | PR | CI run |
| ST-53 | SR-86 | Automated test in demo: write to an outside-organisation bucket through the endpoint fails | Release | Test log |
| ST-54 | SR-87, SR-88 | Config check: SCP denials from a member account; root MFA and no keys; account-level Block Public Access; break-glass alert drill | Release and Quarterly | Policy output, Config result, drill record |
| ST-55 | SR-97 | Config check: Security Hub CIS AWS and FSBP standards enabled in every account; kube-bench report within 7 days | Nightly | Security Hub export, kube-bench report |
| ST-56 | SR-101 | Automated test: platform admin sign-in with TOTP refused, passkey accepted; pen test: phishing proxy against passkey sign-in fails | PR and Release | CI report, pen test report |
| ST-57 | SR-104 | Automated test on the turnstile simulator: 11-minute-old list refused; offline double entry flagged after sync | PR | CI report |

### 7.4 Pen test scope (before the first release, against the demo profile)

| Test | Scope | Covers |
| --- | --- | --- |
| PT-01 | Cross-club and IDOR: every route as each role, system paths, pooled connections, partner header, cache | T-01, T-02, T-13 to T-19, ATR-01 |
| PT-02 | AI red team: direct and indirect injection, poisoned documents, tool misuse, refund-draft manipulation, social-engineering outputs, cost exhaustion | T-03, T-04, T-32 to T-42, ATR-02 |
| PT-03 | Identity and sessions: staff phishing proxy (TOTP and passkey), step-up bypass, token confusion, account recovery | T-06, T-07, T-14, T-15, T-27 |
| PT-04 | Uploads and downloads: scan bypass, active content, link sharing | T-21, T-22 |
| PT-05 | Payments and tickets: webhook forgery and replay, price tampering, seat-hold starvation, offline code forgery | T-09, T-25, T-29, T-31 |
| PT-06 | Cloud and container configuration review with an assumed-breach pod: metadata, network policies, endpoints, IAM paths | T-52 to T-54, T-58, T-59, ATR-03 |
| PT-07 | Delivery: pipeline permissions, plan role, action pinning, branch protection, coding-agent permissions | T-50, T-51, T-55, T-56 |

## 8. Risk register

What remains after the designed controls, assuming their tests pass. Owners and treatments for R-04 to R-15 were approved by Owais on 2026-12-07; approving a treatment does not accept the risk. **Accepted** appears only where Owais has accepted the risk in writing or on a decision card; everything else is **Open** until Owais decides. Nothing here is accepted on Owais's behalf.

| ID | Residual risk | Threats | Rating after controls | Treatment | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | Fan prompts and tool results are processed in other EU regions through the EU inference profile; the region set can change | T-41 | Medium | Accept with compensating controls (SR-76, SR-87, SR-93) | Owais | Accepted (DV-01, 2026-12-07) |
| R-02 | The maintainer's own pull requests get no independent human review | T-51, T-55 | Medium | Accept with compensating controls (SR-25, SR-99, automated review, GitHub MFA); revisit before any real deploy | Owais | Accepted (DV-03, 2026-12-07) |
| R-03 | Club staff TOTP can be phished in real time; one phished club manager reads and changes their own club's data | T-07 | High (one club, not cross-club) | Accept for club staff with SR-07 step-up, short sessions and SR-24 alerts; platform admins moved to passkeys (SR-101) | Owais | Accepted for club staff (D-17, CH-01); platform admin part treated by CH-22 |
| R-04 | Guardrails and the model are probabilistic; a novel injection may pass the input and context guards | T-03, T-32 | Medium | Mitigate: deterministic controls behind the guards (read-only tools, ownership, RLS, plain-text output) limit impact to the fan's own data; evaluation suite and red team | Owais | Open |
| R-05 | The chatbot gives a wrong answer that is grounded in a correct but misread policy | T-03, AB-39 | Medium | Mitigate: citations (SR-38), handoff (FR-36), wording "check the policy linked" | Owais | Open |
| R-06 | Touts transfer tickets to accounts they control and sell for cash off-platform | T-05, AB-28 | High | Mitigate: transfer rate limits (SR-11), step-up (SR-45), verified fans (D-13); off-platform cash cannot be fully prevented | Owais | Open |
| R-07 | A club manager with legitimate access exports their own club's fan data and misuses it | Insider, T-47 | Medium | Mitigate: export audit, per-club pseudonymous IDs (SR-94); accept the rest as a club's own data responsibility | Owais | Open |
| R-08 | Up to 10 minutes of revocation lag offline: a voided ticket can be used once at one gate | T-25 | Low | Accept the window, mitigated by local used-code marking and sync (SR-104) | Owais | Accepted (Owais, 2026-12-07) |
| R-09 | Audit records keep a deleted fan's ID until expiry | LINDDUN Non-repudiation | Low | Accept (IDs not names) | Owais | Accepted (D-29, 2026-12-07) |
| R-10 | Demo profile: single AZ, no deletion protection, 1-day audit retention, lower chat limits | Availability | Low (fake data) | Accept for the demo profile only; security controls identical (SR-29) | Owais | Accepted (D-18, D-21, HLD deployment profiles) |
| R-11 | A zero-day in an AWS-managed service (Bedrock, Cognito, RDS) | Out of scope internals | Medium | Transfer to AWS under the shared-responsibility model; monitor AWS security bulletins | Owais | Open |
| R-12 | Match-day DDoS exceeds WAF and waiting-room capacity | T-30 | Medium | Mitigate: runbook and connection caps (SR-92); consider AWS Shield Advanced before real match days (cost decision) | Owais | Open |
| R-13 | No pen test has taken place; every control is Designed, none Met | All | High until tested | Mitigate: section 7 tests and pen tests PT-01 to PT-07 before release | Owais | Open |
| R-14 | The always-on showcase site and local Cognito pool are internet-facing between demos | T-49, T-57 | Low | Mitigate: SR-90, SR-91; static showcase holds no data | Owais | Open |
| R-15 | Special-category processing has no DPIA yet | T-48 | Low while data is simulated; High before real data | Mitigate: SR-93 before any real data | Owais | Open |

## 9. Detection use cases and incident playbooks

### 9.1 Detection use cases

Responder for every alert: Owais as primary on-call, with a named backup to be agreed (CH-26). Alerts go to the paging route defined in ADR-17 within 5 minutes (NFR-17).

| ID | Use case | Data source | Logic | Severity | Playbook | Requirements |
| --- | --- | --- | --- | --- | --- | --- |
| DU-01 | Denied cross-club attempt | Audit log (D-16 records) | Any record of type cross-club-denied; 3 or more from one actor in 10 minutes escalates | High, escalates to Critical | PB-01 | SR-02, SR-24 |
| DU-02 | Possible RLS or system-path failure | Database audit and SR-42 function audit | A system role reading rows for more than one club in a transaction; any query returning rows with unset context in tests or production | Critical | PB-01 | SR-42 |
| DU-03 | IDOR probing | API logs | 10 or more not-found responses on object routes from one fan in 5 minutes | Medium | PB-01 | SR-04 |
| DU-04 | Prompt-injection campaign | Chat audit events (guard verdicts) | Prompt-attack interventions above baseline per hour, or 3 or more from one fan in a session | High | PB-02 | SR-74 |
| DU-05 | Data leaking through the model | Chat audit (tool calls), output guard PII hits | 3 or more ownership failures from one chat token; output guard PII blocks above baseline; any answer containing another fan's identifier caught by the evaluation canaries | Critical | PB-03 | SR-74, SR-37 |
| DU-06 | Runaway AI cost | Chat service token counters, Bedrock CloudWatch metrics, AWS Budgets | Tokens per minute above 80% of the ceiling; spend per hour above threshold; any Bedrock invocation by a principal other than the chat service and ingestion roles | High; Critical for unknown principal | PB-04 | SR-69, SR-35 |
| DU-07 | Knowledge-base change | Audit log | Any publish, withdraw or metadata change; publish without a second approver is impossible by design, so any such record is Critical | Low (informational); Critical if unapproved | PB-05 | SR-67, SR-102 |
| DU-08 | Staff account compromise | Cognito logs, audit log | Failed staff logins above threshold; sign-in from a new country; role change; partner key issued; refund approvals above the club's normal rate | High | PB-06 | SR-08, SR-24 |
| DU-09 | Control-plane tampering | CloudTrail in the log-archive account | StopLogging, DeleteTrail, PutEventSelectors, GuardDuty or Config disabled, SCP change, root sign-in, break-glass use, new IAM user or access key | Critical | PB-07 | SR-87 |
| DU-10 | Pipeline anomaly | GitHub audit log, CI logs | Branch protection changed; workflow file changed outside a PR; apply from a branch other than main; OIDC role assumed outside CI | Critical | PB-07 | SR-80, SR-99 |
| DU-11 | Audit integrity | Daily hash-chain check, audit write failures | Broken chain; audit write failures above zero for listed actions | Critical | PB-07 | SR-77 |
| DU-12 | Fan account-takeover wave | Cognito and API logs | Login failure rate spike across many accounts; step-up failures; email changes followed by transfers within 1 hour | High | PB-08 | SR-05, SR-45 |
| DU-13 | Refund and payout fraud | Reconciliation report, payout worker | Payout without an approved refund; refund volume above threshold; dead-lettered payout messages | Critical | PB-09 | SR-52, SR-53 |
| DU-14 | Upload scan bypass | S3 and GuardDuty events | Object in the clean store without a GuardDuty clean result; infected file detected | High | PB-01 (data handling steps) | SR-49 |
| DU-15 | Workload compromise | GuardDuty EKS and runtime findings, admission logs, VPC flow logs | Admission denial for unsigned image; pod metadata access; egress to an unlisted host | High | PB-07 | SR-83, SR-86 |
| DU-16 | Bulk buying and seat-hold starvation | WAF, API | Bot-control blocks above threshold; holds per account or per network above cap | Medium | Bots runbook (SR-92) | SR-13, SR-57 |

### 9.2 Incident playbooks

Every playbook follows the same order: contain, scope, eradicate, recover, report. Every action taken is audit-logged. Evidence comes from the log-archive account, which production cannot change.

| ID | Incident | Contain | Scope | Eradicate and recover | Report |
| --- | --- | --- | --- | --- | --- |
| PB-01 | Cross-club data exposure (company-ending, D-01) | Disable the affected route or feature flag; if a system path is involved, revoke that database role's function grants; if unclear, put the admin portal in read-only mode | Audit log and SR-42 function audit for every record read across clubs; list affected clubs and records | Fix and add a regression test to the cross-club suite before re-enabling; rotate any exposed keys | Notify affected clubs; data protection assessment within 72 hours if personal data is involved (real data only); post-incident review |
| PB-02 | Prompt-injection campaign | Kill switch K1 (tools off) if tool calls are involved; block the fan accounts; raise the Guardrails prompt-attack sensitivity if not already high | Chat audit for the accounts and the injection text; check whether any guard was passed | Add the injection to the evaluation suite; adjust guards or prompts; re-run the suite before restoring tools | Internal review; tell affected fans only if data was disclosed (then PB-03) |
| PB-03 | Data leaking through the model | Kill switch K2 (chat off) at once | Chat audit metadata (CH-23), transcripts in D6 (security role), tool-call argument IDs against ownership results | Fix the path (tool, guard, retrieval filter); evaluation suite with a canary for the leak; restore through K2 only after Owais approves | Personal-data breach process; notify affected fans as required |
| PB-04 | Runaway AI cost or unknown Bedrock caller | K2 if from fan traffic; K3 (deny Bedrock to all MatchPass roles by SCP) if the caller is unknown or credentials may be stolen | Bedrock CloudWatch metrics and CloudTrail for the calling principals; budget forecast | Rotate or revoke the abused credentials; lower limits; restore through K3 then K2 | Cost report; internal review |
| PB-05 | Poisoned or wrong knowledge-base document | K4 (roll back to the previous document version and re-ingest) | Audit log for the publisher and approver; chat audit for answers citing the document | Withdraw the document; review both accounts (possible compromise, PB-06); add the document to the poisoned-document evaluation set | Internal review; correct any fan-facing answers if a refund decision relied on them |
| PB-06 | Staff account compromise | Disable the account (FR-06 ends all sessions); revoke any partner keys it issued; suspend pending refund approvals by it | Audit log for every action by the account since the first suspicious sign-in | Re-enrol MFA (passkey for platform roles) after identity check; reverse unauthorised changes | Notify the club; review of phishing route |
| PB-07 | Pipeline or cloud credential compromise | Revoke the OIDC trust or the role session; freeze deploys (branch protection, environment lock); break-glass access only | CloudTrail and GitHub audit log from the log-archive account; image digests deployed against signed builds | Rebuild from a known-good commit; rotate every secret the identity could read; re-verify SCPs and admission policies | Internal review; notify AWS or GitHub if their platform was involved |
| PB-08 | Fan account-takeover wave | Raise WAF and login rate limits; force step-up on all transfers; freeze transfers for flagged accounts | Accounts with logins from the campaign sources; transfers and email changes in the window | Reset sessions and require password reset for affected accounts; return transferred tickets through club support | Notify affected fans |
| PB-09 | Refund and payout fraud | Pause the payout queue (consumer disabled); revoke and replace the provider key | Reconciliation report against approved refunds; worker logs | Fix the path; reconcile with the provider; recover funds where possible | Notify affected clubs; internal review |

### 9.3 Kill switch for AI features

| Level | Effect | How | Who can trigger | Target time | Restore |
| --- | --- | --- | --- | --- | --- |
| K1 Tools off | Chatbot answers policy questions only; the five tools are refused | Runtime flag read by the chat service tool gate | Security on-call | 1 minute | Owais, after the evaluation suite passes |
| K2 Chat off | Chat shows the D-28 notice and the talk-to-a-person option; rest of the site unaffected | Runtime flag in the back-end API, checked before any chat request reaches the chat service | Security on-call; also automatic at the SR-69 ceiling | 1 minute | Owais |
| K3 Model access off | No MatchPass principal can call Bedrock, whatever the application does | Pre-written SCP or IAM deny attached by the break-glass role | Owais or break-glass holder | 5 minutes | Owais, after credentials are rotated |
| K4 Knowledge-base rollback | Previous published version restored and re-ingested | Script using S3 versioning (D-27, 2 years) | Content publisher on-call or Owais | 15 minutes | Not needed; forward fix replaces it |

Every switch is audited, works without a deploy, and is exercised every quarter in the demo profile (SR-95, ST-44).

## 10. Hand-backs

Owais approved applying all hand-backs on 2026-12-07, in two follow-up pull requests: HB-17 to HB-28 to requirements.md v1.8 and security-review.md, then HB-01 to HB-16 to the architecture v2 files. HB-27 (backup responder, GQ-02) and HB-28 (Jira tickets) stay open as actions.

### 10.1 Design changes for the architect

| ID | Change | Files affected | Driven by |
| --- | --- | --- | --- |
| HB-01 | Add trust boundary TB8 (delivery: repository, CI runners, coding agents, ECR, Terraform state) and TB9 (between profile accounts, including the showcase site and the always-on local Cognito pool) to the Level 0 and Level 1 DFDs and to trust-boundaries.md, with their crossings | dfd.md, trust-boundaries.md, diagrams 01 and 02 | F1-03, F1-04, TM-Q2 |
| HB-02 | Amend ADR-02: fan RLS context, transaction-scoped context with pool reset, no `BYPASSRLS`, per-path system roles calling ID-only `SECURITY DEFINER` functions; draw the system paths (relay, webhook, retention, reports, partner multi-club) in the Level 1 DFD | adr.md, dfd.md, hld.md section 4, diagram 06 | TM-Q4, CH-17, CH-18, SR-42 to SR-44 |
| HB-03 | Amend ADR-11: role and club claims set from the database by a pre-token-generation function; passkeys or security keys for platform admins and content publishers; content-publisher role | adr.md, hld.md component catalogue | CH-19, CH-22, SR-40, SR-101, SR-102 |
| HB-04 | Amend ADR-15: KMS asymmetric keys for scoped chat tokens and for ticket-code signing, with rotation; add both to the key inventory | adr.md, data-catalogue.md | CH-20, TM-Q8, SR-54, SR-63, SR-96 |
| HB-05 | Amend ADR-20 and ADR-21: the email sender gets rendered content from a narrow internal route; queue bodies hold IDs only | adr.md, dfd.md (F34) | CH-21, SR-61 |
| HB-06 | Name the D6 chat-history store, its KMS key and its access policy | hld.md, data-catalogue.md | F1-02, SR-72 |
| HB-07 | Reclassify flow C5 (and X-03) from Pub to Per, since it carries the fan's question to the embedding model | dfd.md, trust-boundaries.md | F1-01, SR-75 |
| HB-08 | Edge: ALB accepts only CloudFront and the API Gateway VPC link; dedicated partner listener; no caching on API and stream paths | adr.md (ADR-03), hld.md runtime view | SR-46, SR-47 |
| HB-09 | Amend ADR-18: OIDC federation, read-only plan role for pull requests, apply only from protected main with approval, actions pinned to SHA, SBOM, admission-time signature verification | adr.md | SR-80 to SR-83 |
| HB-10 | New ADR for AWS Organizations guardrails (SCPs, root controls, break-glass); amend ADR-13 (endpoint policies, egress allow-list) and ADR-17 (Security Hub CIS and FSBP, kube-bench, application log copy to the log-archive account) | adr.md, hld.md | SR-86, SR-87, SR-88, SR-97, SR-98 |
| HB-11 | Amend ADR-26: kill switch K1 to K4, platform-wide ceiling, per-turn audit metadata without content, no cross-session memory, refund form built from API data | adr.md, dfd.md Level 2 AI, diagram 03 | TM-Q3, CH-23, SR-62, SR-64, SR-69 |
| HB-12 | Turnstile design: signed rotating codes, public key and revocation list on the device, 10-minute staleness limit, used-code sync; update flow L0-8 | dfd.md, hld.md, data-catalogue.md (offline validation list) | TM-Q8, CH-25, SR-54, SR-104 |
| HB-13 | Audit log: unique keys with conditional writes, hash chain, fail-closed list of actions, IDs-only records | adr.md (ADR-06), data-catalogue.md | TM-Q9, CH-15, SR-77, SR-103 |
| HB-14 | Knowledge-base publishing workflow: content publisher, second approver, staging index evaluation before go-live, rollback (K4) | dfd.md (F25), trust-boundaries.md (X-09) | CH-22, SR-67, SR-102 |
| HB-15 | Seat availability bands outside the owning club | hld.md, dfd.md (L0-8, F8) | DV-02, SR-100 |
| HB-16 | Demo profile: demo hostnames in a zone inside the demo account; demo staff accounts created at deploy with random passwords and TOTP on the presenter's device | hld.md section 6, demo-plan.md | CH-28, SR-90 |

### 10.2 New or changed requirements for the product owner (requirements.md v1.8)

| ID | Change | Driven by |
| --- | --- | --- |
| HB-17 | Add SR-40 to SR-104 as Draft in section 7; update the summary counts; existing IDs unchanged | Step 4, step 5, round 5 |
| HB-18 | Record the decisions from this threat model as D-30 onwards: TM-Q1 company-ending failure; TM-Q2 scope; TM-Q3 no cross-session memory; TM-Q4 cross-club system paths; TM-Q5 fan step-up; TM-Q6 handoff transcript; TM-Q7 cited answers Must; TM-Q8 signed ticket codes; TM-Q9 audit fail-closed; DV-01, DV-02, DV-03; CH-15; CH-22; CH-25 | Decisions in this document |
| HB-19 | SR-38: priority Should to Must; scope covers money, refund, price, eligibility and accessibility answers | TM-Q7, CH-16 |
| HB-20 | SR-12: add "codes are signed and verified as in SR-54"; D-15: offline fallback is a public key and a revocation list with a 10-minute staleness limit | TM-Q8, CH-25 |
| HB-21 | SR-24: add the SR-74 AI triggers; SR-39: add the SR-68 triggers; SR-78: add per-turn chat metadata | CH-23, SR-68, SR-74 |
| HB-22 | AS-04 and AS-09 to Agreed; FR-13, FR-22 and NFR-07 to Agreed | CH-27 |
| HB-23 | D-17 amended for platform admins and content publishers (passkeys); D-06 and Appendix A: add the content-publisher role (eighth role) with its row in the matrix; platform admins lose knowledge-base publishing | CH-22 |
| HB-24 | FR-36: the fan can share the current session's transcript with the support agent on handoff; FR-10 and FR-29: availability shown in bands | TM-Q6, DV-02 |
| HB-25 | NFR-22: Could to Should, with a grounding metric (100% of money, policy and accessibility answers cite a source or hand off, on at least 150 questions) | CH-24 |
| HB-26 | security-review.md: mark CH-02 (TM-Q5), CH-07 (SR-19, SR-30) and CH-11 (SR-36, SR-67) Resolved; link this threat model as the KAN-13 output | Section 4.4 |
| HB-27 | Name a backup responder for security alerts; close GQ-02 (vector store region) before the first chatbot sprint | CH-26, CH-29 |
| HB-28 | Create Jira tickets for the new requirements only after Owais approves this list (D-12) | D-12 |

## 11. Sign-off

This document is a draft for Owais's decision. Signing records that the threat model, requirements and risk register are agreed as a basis for build; it does not mark any control as met. Controls are Met only when their section 7 tests pass.

| Check before signing | Where |
| --- | --- |
| Every Must requirement has a test | Section 7 (checked by script: no Must without a test) |
| Every accepted risk was accepted by Owais and is recorded with a date | Section 8, Decisions in this document |
| No control is marked Met | Sections 4 and 7 |
| Hand-backs reviewed | Section 10 |

| Role | Name | Decision (Approved / Approved with changes / Rejected) | Date | Notes |
| --- | --- | --- | --- | --- |
| Accountable security engineer | Owais | | | |

## Decisions in this document

| # | Question | Recommended | Owais's answer | Date |
| --- | --- | --- | --- | --- |
| TM-Q1 | What is the company-ending failure? | Cross-club data exposure (D-01); fans' health data a close second | Cross-club data exposure | 2026-12-07 |
| TM-Q2 | Is scope wider than the production design? | Add delivery (repository, CI, coding agents, Terraform state), the demo while running, the showcase site and the always-on local Cognito pool | As recommended | 2026-12-07 |
| TM-Q3 | Does the chatbot remember earlier sessions? | No: only the current session's turns reach the model | As recommended | 2026-12-07 |
| TM-Q4 | How do cross-club system paths read data? | No `BYPASSRLS`; per-path roles calling audited `SECURITY DEFINER` functions that return IDs only, then reading under that club's RLS | As recommended | 2026-12-07 |
| TM-Q5 | Close CH-02: fan step-up before moving tickets? | MFA, or a one-time email code for fans without MFA, before transfer, resale listing, and email or password change | As recommended | 2026-12-07 |
| TM-Q6 | Can support agents see the chat on handoff (FR-36)? | Only the current session, and only when the fan chooses to share it; otherwise security-only | As recommended | 2026-12-07 |
| TM-Q7 | Make SR-38 (cited answers) a Must for money and policy? | Must: refund, price and eligibility answers cite a policy document or say "I don't know"; evaluation failures block release | As recommended | 2026-12-07 |
| TM-Q8 | How do turnstiles check rotating codes offline? | Codes signed by MatchPass; devices hold only a public key and a revocation list | As recommended | 2026-12-07 |
| TM-Q9 | Do security actions fail if the audit write fails? | Fail closed for listed actions (refund approval, role change, key issue, knowledge-base publish, cross-club denial); fan browsing unaffected | As recommended | 2026-12-07 |
| DV-01 | Accept cross-region inference through the EU profile? | Accept as a recorded deviation with compensating controls (SR-76) | Accepted with compensating controls (risk accepted by Owais) | 2026-12-07 |
| DV-02 | How is public seat availability shown? | Bands (available, limited, sold out) for the public and partners; exact counts only to the owning club (SR-100) | As recommended; the baseline item is applied, not deviated | 2026-12-07 |
| DV-03 | Accept no independent review of the maintainer's own pull requests? | Accept with compensating controls until a second maintainer joins | Accepted with compensating controls (risk accepted by Owais) | 2026-12-07 |
| CH-22 | Phishing-resistant MFA for platform admins? | Passkeys or security keys for platform admins, and a separate content-publisher role for knowledge-base documents; club staff keep TOTP | As recommended (SR-101, SR-102; D-17 change is a hand-back) | 2026-12-07 |
| CH-15 | Keep sales figures out of audit records? | IDs, action types and results only; no amounts, prices or personal content (SR-103) | As recommended | 2026-12-07 |
| CH-25 | Limit offline turnstile checks when revocations are stale? | Refuse offline checks when the revocation list is over 10 minutes old; mark codes used locally (SR-104) | As recommended | 2026-12-07 |
| CH-27 | Agree AS-04 and AS-09? | AS-04: 4 per fan per match, club-set up to a platform maximum of 8. AS-09: face value is the price the original buyer paid, including fees | As recommended (requirements.md update is a hand-back) | 2026-12-07 |
| R-04 to R-15 | Approve the proposed treatments for open risks? | Approve treatments with Owais as owner; risks stay Open until tests pass | Treatments approved; risks remain Open (not accepted) | 2026-12-07 |
| R-08 | Accept that a voided ticket can be used once within the 10-minute offline window? | Accept the residual (SR-104 flags it on sync) | Accepted (risk accepted by Owais) | 2026-12-07 |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 1.0.2 | 2026-12-07 | HB-01 to HB-16 applied to the architecture v2 files (architecture v2.1). |
| 1.0.1 | 2026-12-07 | Hand-backs approved; HB-17 to HB-26 applied in requirements.md v1.8 and security-review.md. |
| 1.0 | 2026-12-07 | Step 10: hand-backs HB-01 to HB-28; sign-off box. R-04 to R-15 treatments approved and R-08 accepted by Owais. Draft for sign-off. |
| 0.7 | 2026-12-07 | Steps 7 to 9: test plan ST-01 to ST-57 and pen tests PT-01 to PT-07 (every Must has a test; none run); risk register R-01 to R-15; detection use cases DU-01 to DU-16; playbooks PB-01 to PB-09; kill switch K1 to K4. Round 5 decisions recorded: CH-15, CH-22, CH-25, CH-27; SR-101 to SR-104 added. |
| 0.6 | 2026-12-07 | Step 6: challenge log CH-15 to CH-29. DV-01 and DV-03 accepted by Owais with compensating controls; DV-02 decided as bands (SR-100); SR-76 written. |
| 0.5 | 2026-12-07 | Step 5: baseline check (multi-club, AI, cloud and containers, delivery); SR-97 to SR-99; deviations DV-01 to DV-03 for Owais. Live finding: `main` is not protected. |
| 0.4 | 2026-12-07 | Step 4: SR-40 to SR-96 (SR-76 reserved), 56 new requirements with threats, component, acceptance test, priority, layer and standard; proposed changes to SR-12, SR-24, SR-38, SR-39, D-15. TM-Q7 to TM-Q9 recorded. |
| 0.3 | 2026-12-07 | Step 3: abuse cases AB-15 to AB-54 with feature coverage table. TM-Q4 to TM-Q6 recorded. |
| 0.2 | 2026-12-07 | Step 2: STRIDE per element, threat table T-01 to T-59 (T-01 to T-12 re-rated from Appendix C), LINDDUN, OWASP LLM and agentic, MITRE ATLAS and ATT&CK mappings, attack trees ATR-01 to ATR-03, round 2 questions TM-Q4 to TM-Q6. TM-Q1 to TM-Q3 recorded. |
| 0.1 | 2026-12-07 | Step 1: scope, crown-jewel assets, classification, trust boundaries (TB8 and TB9 proposed), company-ending failure, AI inventory, findings F1-01 to F1-07. |
