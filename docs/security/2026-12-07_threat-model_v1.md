# MatchPass threat model and security requirements (v1)

| | |
| --- | --- |
| **Version** | 0.1 (draft, in progress) |
| **Status** | Step 1 of 10 drafted: scope, assets, trust boundaries, AI inventory. Steps 2 to 10 follow after Owais answers each question round. |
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
| Delivery: GitHub repository, CI pipeline, ECR, Terraform and its state, coding agents | Not drawn in the DFDs; see finding F1-03 |
| Demo profile while it runs; the always-on showcase site and the always-on local Cognito pool (D-20) | Internet-facing outside production; see finding F1-04 |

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

**Proposed:** one club sees or changes another club's data (A-01, D-01). The risk appetite already says success on price never counts if isolation fails, and every club's trust in a shared platform depends on it. Exposure of fans' special-category data (A-03, D-02) is ranked a close second because it is the most harmful single breach for fans, but it would damage MatchPass rather than end the multi-club model. Confirm in question round 1.

### 1.6 AI inventory

| ID | Component | Provider and where it runs | Purpose | Inputs | Outputs | Pinned | Autonomy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AI-01 | Claude model (generation and tool selection) | Anthropic model on Amazon Bedrock; EU geographic cross-region inference profile from eu-west-2 (D-25, ADR-28); global profile denied by IAM | Answer fan questions; choose read-only tool calls | System prompt, fan message, guarded knowledge-base chunks, guarded tool results, current session turns | Draft answer, tool requests | Model ID to be chosen and pinned in Terraform (SR-36) | Chooses which allow-listed read-only tool to call, within SR-35 limits; cannot write |
| AI-02 | Titan Text Embeddings V2 | Amazon on Bedrock, eu-west-2 in-region | Embed knowledge-base documents at ingestion and the fan's question at retrieval | Document chunks; fan's question text | Vectors | Model ID pinned (SR-36) | None |
| AI-03 | Bedrock Guardrails | AWS, eu-west-2 in-region guardrail (GQ-03) | Screen input, retrieved text, tool results and output; prompt-attack filter high; PII; denied topics; contextual grounding | All of the above | Allow, mask or block verdict | Guardrail version pinned (SR-32) | None; fails closed (D-28) |
| AI-04 | Knowledge base and vector store | Bedrock Knowledge Bases, eu-west-2; S3 Vectors or OpenSearch Serverless (ADR-27, Proposed) | Retrieve policy chunks filtered by club, audience and status | Filter built server-side from the token (SR-31) | Chunks with metadata | Ingestion pipeline in Terraform | None |
| AI-05 | Knowledge-base source documents | D7s bucket; published by platform admins after review (SR-36, X-09) | The only document corpus the chatbot reads | Policy documents (MatchPass-wide and club-specific) | Ingested chunks | S3 versioning, 2 years (D-27) | None; human publishing step |
| AI-06 | Tools (5) | Back-end API GET routes in P5, called with the scoped 15-minute token (SR-19, SR-30) | `list_my_orders`, `get_my_order`, `get_refund_status`, `search_policy`, `get_public_fixture` | Strict-schema arguments; no fan or club field | The fan's own records under ownership check and RLS | Tool schemas in the chat service code | Read-only; every write route refuses the scoped token |
| AI-07 | Memory | CHAT_SESSION (D1) and redacted transcripts (D6), 30 days (D-27); in-context turns limited per conversation (SR-35) | Continue a conversation; support and security review | Redacted transcript | Context for later turns | Not applicable | Whether earlier sessions are fed back into the model is not stated: question round 1 |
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
| F1-04 | The local profile's Cognito pool and the showcase site are always on and internet-facing, outside the production account. | D-20, D-18 | Step 2, TB9 hand-back; scope confirmed in round 1 |
| F1-05 | Model inference leaves eu-west-2 for other EU regions. This is a deliberate decision (D-25) that conflicts with the baseline "no cross-region inference". | D-25, ADR-28, NFR-11 | Step 5 deviation for Owais's decision |
| F1-06 | Whether earlier chat sessions are fed back to the model is not stated. Cross-session memory would let a stored injection persist (agentic memory poisoning). | data-catalogue.md CHAT_SESSION; ADR-26 | Question round 1 |
| F1-07 | ADR-27 (vector store) is still Proposed; the SR-31 metadata filter must be proven on whichever store is chosen. | adr.md ADR-27; GQ-02 | Step 7 test plan |

## 2. Threat model

Pending (step 2).

## 3. Abuse cases

Pending (step 3).

## 4. Controls and security requirements

Pending (step 4). New requirements start at SR-40.

## 5. Baseline check and deviations

Pending (step 5).

## 6. Challenge log

Pending (step 6). New challenges start at CH-15.

## 7. Security test plan

Pending (step 7).

## 8. Risk register

Pending (step 8).

## 9. Detection use cases and incident playbooks

Pending (step 9).

## 10. Hand-backs

Pending (step 10). Proposals only; nothing is applied to the requirements or architecture until Owais approves.

## 11. Sign-off

| Role | Name | Decision | Date | Notes |
| --- | --- | --- | --- | --- |
| Accountable security engineer | Owais | Not signed off | | |

## Decisions in this document

| # | Question | Recommended | Owais's answer | Date |
| --- | --- | --- | --- | --- |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-12-07 | Step 1: scope, crown-jewel assets, classification, trust boundaries (TB8 and TB9 proposed), company-ending failure, AI inventory, findings F1-01 to F1-07. |
