# Trust boundary crossings (v2)

| | |
| --- | --- |
| **Version** | 2.1 (draft) |
| **Status** | Draft for review. New in v2. |
| **Date** | 2026-12-06 |
| **Based on** | [dfd.md](dfd.md); [requirements.md](../../requirements/requirements.md) v1.5 |
| **Owner** | Owais |

> Fictional company, simulated data.

Every flow in [dfd.md](dfd.md) that crosses a trust boundary is listed here with what crosses, how it is authenticated, the control at the boundary and the requirement it serves. Boundaries TB0 to TB7 are defined in dfd.md. Rows are grouped by the boundary crossed; the AI rows come first because they are new and carry the most open risk.

## AI zone and model service (TB4, TB6)

| # | Flow | From, to | Data and class | Authentication | Control at the boundary | Requirement |
| --- | --- | --- | --- | --- | --- | --- |
| X-01 | F9 | P5 back-end API to P6 chat service (TB2 to TB4) | Chat message, scoped token; Per | Fan JWT verified by P5; P5 mints a scoped, read-only token for 15 minutes | The full fan JWT never enters the AI zone; the scoped token lists only the read-only tool routes | SR-19, SR-30, ADR-26 |
| X-02 | F10, C8 | P6 to E6 Bedrock models (TB4 to TB6) | Prompt, guarded context, tool results; model answer back; Per | IAM role of the chat service pod (EKS Pod Identity), VPC endpoint for Bedrock | EU inference profile only (never global); allow-listed, version-pinned model ID enforced by IAM condition; invocation logging off; the model answer is treated as untrusted input on return | D-25, SR-34, SR-36, SR-37, ADR-28 |
| X-03 | F11, C5 | D7 knowledge base to P6 (inside TB4) | Fan's question (embedded at retrieval) and policy chunks; Per (reclassified in v2.1, SR-75) | IAM role of the chat service; Retrieve call through the VPC endpoint | Filter on club, audience and status built server-side from the token, never from the prompt; results that fail it are dropped; retrieved text goes through Guardrails before the model sees it | SR-31, SR-32, ADR-27 |
| X-04 | F13, C10 | P6 to P5 read-only tools (TB4 to TB2) | Allow-listed GET calls with the scoped token; Per | Scoped token verified by P5 like any other token | Tool gate: five tools, strict schema, no fan or club field; P5 applies the ownership check and RLS as for the fan; any write route refuses the scoped token | SR-04, SR-19, SR-30, SR-33, D-23 |
| X-05 | F29 | P6 to P6g Guardrails (inside TB4) | Prompt, retrieved text, tool results, answer; Per | IAM role of the chat service | Pinned guardrail version; prompt-attack filter high; fails closed if Guardrails is unavailable | SR-32 |
| X-06 | F30, F31 | P6 to P8 live updates to P1 (TB4 to TB2 to TB1) | Answer stream; Per | Fan session on the SSE connection; stream bound to the fan's chat ID | Only guarded answers are streamed; plain text, links only to MatchPass domains | SR-33, ADR-24 |
| X-07 | F36, C22 | P6 to D4 audit log (TB4 to TB7) | Tool calls, interventions, refusals; Sec | Write-only role into the log-archive account | Object Lock compliance mode; production can write but cannot delete | FR-37, SR-24, D-24 |
| X-08 | F12, C21 | P6 to D6 chat history (inside TB4) | Redacted transcript; Per | IAM role of the chat service | Redaction of card numbers and secrets before storage; tokens never written; readable by MatchPass security staff only | SR-22, SR-37 |

## Knowledge-base ingestion (TB2 to TB4, TB4 to TB6)

| # | Flow | From, to | Data and class | Authentication | Control at the boundary | Requirement |
| --- | --- | --- | --- | --- | --- | --- |
| X-09 | F25 | P5 to D7s source bucket (TB2 to TB4) | Policy document; Pub | Content publisher with a passkey through the admin portal; step-up re-authentication (D-43, SR-101) | Published only by a content publisher after a second publisher approves and the staging evaluation passes (SR-67, SR-102); club, audience and status metadata set by P5, not by the document text; every change audit-logged | SR-31, SR-36, SR-07 |
| X-10 | F26 | D7s to P11 ingestion (inside TB4) | Document to chunk; Pub | Bedrock Knowledge Bases service role, bucket policy limited to that role | Only the published prefix is ingested; P5 runs ApplyGuardrail on the document text before writing it to D7s, so flagged documents never reach ingestion | SR-32, SR-36 |
| X-11 | F27 | P11 to E6 Bedrock embeddings (TB4 to TB6) | Text to embed; Pub | Service role; Titan Text Embeddings V2 in eu-west-2 | Single-region model; no personal data in knowledge-base documents | D-25, NFR-11 |
| X-12 | F28 | P11 to D7 vector index (inside TB4) | Vectors and metadata; Pub | Service role | Metadata copied from the object tags set at F25, never parsed from text | SR-31 |

## Internet to edge (TB1)

| # | Flow | From, to | Data and class | Authentication | Control at the boundary | Requirement |
| --- | --- | --- | --- | --- | --- | --- |
| X-13 | F1, F3 | Fan or staff to P1 or P2 | Page and API requests; Per, Spec, Com | TLS; fan or staff JWT on API calls | CloudFront and WAF (bot control, rate limits, managed rules); admin portal on its own domain | FR-21, FR-23, SR-13 |
| X-14 | F2, F4 | Fan or staff to Cognito | Credentials, MFA; Sec | Cognito; TOTP for club staff; passkeys or security keys for platform admins and content publishers (D-43); claims set only from the database (SR-40) | Rate limits, breached-password check, no account enumeration | SR-05, SR-06, D-17 |
| X-15 | F5 | Partner to P3 partner API | Validation and availability requests; Sec | API key (hashed at rest) through API Gateway | Usage plan per key; read-only; contracted clubs only; enumeration alarms; partner identity accepted only on the partner listener (SR-46); availability in bands (D-40) | SR-16, SR-17, SR-18 |
| X-16 | F16 | Fan to D2q quarantine (TB1 to TB5) | Upload; Spec | Signed URL for one object, short expiry, size and type conditions | File lands in quarantine only; nothing in the cluster opens it | SR-15 |
| X-17 | F23, L2-5 | P5 and E4 payment provider | Checkout session out, signed webhook in; Com | Provider API key from Secrets Manager; webhook signature | Signature, amount, currency and order checked; each webhook processed once | SR-14, NFR-07, D-14 |
| X-18 | F35 | P9 workers to E4 | Refund payout; Com | Provider API key | Only for a refund a club manager approved; idempotency key per refund | FR-27, D-03 |
| X-19 | F24 | P10 email sender to E5 | Transactional email; Per | SES with the MatchPass domain | SPF, DKIM, DMARC; one recipient per email | SR-26 |
| X-20 | F19 | D2 to staff (TB3 to TB1) | Document download; Per, Spec | Signed URL issued after role and club check | Short expiry; club must hold a live grant | SR-15, FR-15 |

## Edge to application (TB2)

| # | Flow | From, to | Data and class | Authentication | Control at the boundary | Requirement |
| --- | --- | --- | --- | --- | --- | --- |
| X-21 | F6, F7, F8 | P1, P2, P3 to P5 | API calls; Per, Spec, Com | JWT verified in P5 on every request; partner ID from API Gateway | Deny by default; role check on every route; club ID from the token; ownership check; waiting-room token on checkout | FR-04, SR-01, SR-02, SR-04, ADR-09 |

## Application to data (TB3), untrusted content (TB5) and log archive (TB7)

| # | Flow | From, to | Data and class | Authentication | Control at the boundary | Requirement |
| --- | --- | --- | --- | --- | --- | --- |
| X-22 | F14 | P5 to D1 RDS | Queries; Per, Com | Database user from Secrets Manager, TLS required | `app.club_id` set per transaction; RLS on every club-owned table; app role is not the table owner and has no BYPASSRLS | SR-03, SR-23, ADR-02 |
| X-23 | F15 | P5 to D2 file store | Signed URLs; Per, Spec | Pod IAM role limited to signing | Per-club prefixes; bucket policy requires the VPC endpoint | SR-15 |
| X-24 | F17, F18 | D2q to P7 to D2 (TB5 to TB3) | File; Spec | GuardDuty Malware Protection; Lambda file mover role | Only files tagged clean are moved; infected files deleted and alerted | SR-15, ADR-16, ADR-21 |
| X-25 | F32, F33, F34 | D3 to P9 to D8 to P10 | Event IDs; Com | Pod and Lambda IAM roles; queue policies | Messages carry IDs only; consumers reload under RLS; dead-letter queues alarmed | ADR-22, SR-03 |
| X-26 | F21 | P5 to D4 audit log (TB2 to TB7) | Audit records; Sec | Write-only cross-account role | Object Lock compliance; no delete permission anywhere in the production account; unique keys with conditional writes, hash chain, IDs only (SR-77, SR-103) | FR-37, D-09, D-24 |
| X-27 | F22 | P5 to D5 | Secrets and keys; Sec | Pod IAM role; KMS key policies | Least privilege per secret; rotation | SR-23 |

## Delivery (TB8) and profile accounts (TB9)

Added in v2.1 from the threat model v1 (HB-01). Flows are in [dfd.md](dfd.md#delivery-and-profile-boundaries-tb8-tb9).

| # | Flow | From, to | Data and class | Authentication | Control at the boundary | Requirement |
| --- | --- | --- | --- | --- | --- | --- |
| X-28 | F37, F38 | Maintainer or coding agent to the repository (TB8) | Pull requests; Sec | GitHub account with MFA; agent token without merge or admin rights | Protected main; code-owner review on security paths; agents hold no cloud credentials | SR-81, SR-99 |
| X-29 | F44 | CI to a profile account (TB8 to account) | Terraform plan and apply; Sec | OIDC federation; no long-lived keys | Read-only plan role on pull requests; apply role only from main with a required reviewer | SR-80 |
| X-30 | F40, F42 | CI to ECR to EKS admission (TB8 to TB2) | Images and SBOM; Sec | CI signing key; ECR pull through the endpoint | Admission refuses unsigned images or images from outside MatchPass ECR | SR-82, SR-83 |
| X-31 | F41 | CI to Terraform state (TB8) | State; Sec | Apply role only | No secrets in state; bucket readable only by pipeline roles | SR-89 |
| X-32 | F45 | Organisation to every account | Deny rules; Sec | AWS Organizations | SCPs deny logging changes, non-EU regions and IAM users with keys | SR-87 |
| X-33 | F47 | Local Cognito pool or another profile to an API (TB9) | Tokens; Sec | Issuer and audience per profile | Each API accepts only its own pools' issuers; local pool invitation only | SR-41, SR-91 |
| X-34 | DNS | Demo hostnames (TB9) | DNS records; Pub | Route 53 in the demo account | Demo zone destroyed with the profile; leftovers check covers dangling records | SR-90 |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.1 | 2026-12-07 | Threat model v1 hand-backs: X-03 reclassified Per; X-09, X-14, X-15, X-26 controls updated; X-28 to X-34 for TB8 and TB9. |
| 2.0 | 2026-12-06 | New in architecture v2: every crossing listed, with the model call, retrieval and knowledge-base ingestion first. |
