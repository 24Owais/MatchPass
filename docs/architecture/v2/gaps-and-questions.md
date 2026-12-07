# Gaps and questions (v2)

| | |
| --- | --- |
| **Version** | 2.2 (draft) |
| **Status** | Draft for review. New in v2; takes over the open items from the v1 gap lists (DFD G1 to G6, traceability gaps 1 and 2). |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.5; AWS documentation read on 2026-12-06 |
| **Owner** | Owais |

> Fictional company, simulated data.

IDs use the prefix GQ so they do not collide with gap numbers used elsewhere in the project. Each item says whether it is a **question** for Owais, a **check** to do before building, or a **gap** in the design.

## Summary

| # | Item | Type | Status | Blocks |
| --- | --- | --- | --- | --- |
| GQ-01 | Data residency of the AI models | Question | Closed by D-25; NFR-11 reworded in v1.5 | Nothing |
| GQ-02 | S3 Vectors in eu-west-2 | Check | Open | ADR-27 |
| GQ-03 | Guardrails features in eu-west-2 | Check | Mostly confirmed; feature check left | SR-32 build |
| GQ-04 | Knowledge Bases and Titan embeddings in eu-west-2 | Check | Closed: both listed | Nothing |
| GQ-05 | Hosting region (AS-05) | Question | Closed by D-26: eu-west-2 (London) | Nothing |
| GQ-06 | Retention periods (AS-06, RQ-01 to RQ-09) | Question | Closed by D-27: RQ-01 to RQ-09 approved | Nothing |
| GQ-07 | Production monthly cost estimate | Gap | Open | AS-08 |
| GQ-08 | Backup and restore flow not drawn | Gap | Open (from v1) | NFR-13 |
| GQ-09 | `.gitignore` hides the profile tfvars files | Gap | Open | ADR-10, SR-29 |
| GQ-10 | No journeys for disabling staff and deleting an account | Gap | Open (from v1) | FR-06, FR-17 |
| GQ-11 | Virtual waiting room product not chosen | Gap | Open | ADR-09, NFR-06 |
| GQ-12 | Chat is unavailable when Guardrails is unavailable | Question | Closed by D-28: chat fails closed | Nothing |
| GQ-13 | Bedrock quotas for match-day chat | Check | Open | SR-35, AT-11 |
| GQ-14 | Fan deletion and personal data in chat history and audit records | Question | Closed by D-29: audit records keep the fan ID until expiry | Nothing |
| GQ-15 | When the chatbot is built | Question | Closed by D-22 | Nothing |
| GQ-16 | Long-lived server-sent event connections through CloudFront and the ALB | Check | Open | ADR-24 |
| GQ-17 | Diagram 02 (Level 1) does not draw TB8 and TB9; they are in diagram 11 | Gap | Accepted as drawn: Level 1 stays readable | Nothing |
| GQ-18 | Backup responder for security alerts not named | Question | Open (requirements Q6, threat model CH-26) | Playbooks in the threat model |

## Details

### GQ-01 Data residency of the AI models

**Finding.** Claude models are not offered in eu-west-2 as in-region models. From London they are reached through cross-region inference. AWS states that with the EU geographic profile, "requests originating from London Region can only be routed between available EU Regions and London Region", and that CloudWatch, CloudTrail and model invocation logs are recorded only in the source region. Titan Text Embeddings V2 is offered in eu-west-2 as an in-region model.

**Decision.** D-25: Claude through the EU geographic inference profile only, never the global profile; data and the knowledge base stay in eu-west-2; embeddings in London. NFR-11 is reworded in requirements v1.5: personal data is stored in one region; model inference may run in EU regions.

**Left to do.** At build time, record the exact destination regions for the pinned Claude model from the inference-profile table, and add an IAM condition that denies the global profile.

Sources: [AWS blog: cross-region inference for EU data processing](https://aws.amazon.com/blogs/machine-learning/unlocking-ai-flexibility-in-europe-a-guide-to-cross-region-inference-for-eu-data-processing-and-model-access/); [Supported Regions and models for inference profiles](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html); [Supported models and Regions for knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html).

### GQ-02 S3 Vectors in eu-west-2

S3 Vectors is generally available and has expanded to 31 regions. The March 2026 expansion list does not include London, and the earlier list was not checked, so London availability is not confirmed. ADR-27 chooses S3 Vectors if it is offered in eu-west-2 and OpenSearch Serverless otherwise. Check the S3 Vectors region list or the console before ADR-27 is accepted.

Source: [S3 Vectors expands to 17 additional Regions](https://aws.amazon.com/about-aws/whats-new/2026/03/s3-vectors-expands-17-regions).

### GQ-03 Guardrails features in eu-west-2

The cross-region guardrail documentation lists eu-west-2 as the source of a UK guardrail profile whose only destination is eu-west-2, which shows Guardrails runs in London. eu-west-2 is not a source for the EU guardrail profile, so the design uses the in-region guardrail and no guardrail profile. Before building, confirm in the console that the prompt-attack filter, PII filter and contextual grounding check are all offered in eu-west-2.

Source: [Supported Regions for cross-Region guardrail inference](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-cross-region-support.html).

### GQ-04 Knowledge Bases and Titan embeddings in eu-west-2

Closed. Managed knowledge bases list eu-west-2, and Titan Text Embeddings V2 lists eu-west-2 as a single-region model.

Sources: [Supported Regions for managed knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-regions.html); [Supported models and Regions for knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-supported.html).

### GQ-05 Hosting region

AS-05 (one UK or EU region, eu-west-2) was Open; the v2 design, ADR-28 and D-25 all assumed eu-west-2. **Answer (2026-12-07):** Owais agreed eu-west-2 (London), recorded as D-26.

### GQ-06 Retention periods

AS-06 was Open, and v2 added entities with no agreed retention (knowledge-base documents, queues, outbox rows, CloudTrail, logs, backups). The proposals and questions RQ-01 to RQ-09 are in [data-catalogue.md](data-catalogue.md#retention-questions-for-owais). **Answer (2026-12-07):** Owais approved RQ-01 to RQ-09 as proposed, recorded as D-27.

### GQ-07 Production monthly cost estimate

AS-08 says production cost is estimated per month in the HLD, not spent. The estimate has not been produced. It needs the AWS Pricing Calculator for eu-west-2 with the production settings in [hld.md](hld.md#production-and-demo-setting-by-setting), including Bedrock token estimates.

### GQ-08 Backup and restore flow

Carried over from v1 traceability gap 2. NFR-13 (RPO 15 minutes, RTO 4 hours) is described in [hld.md](hld.md#7-recovery) but no restore flow or runbook is drawn.

### GQ-09 Profile tfvars hidden by `.gitignore`

The repository's `.gitignore` ignores `*.tfvars`. ADR-10 commits `envs/<profile>.tfvars` so CI can check the allow-list. Proposed fix when the Terraform code is added: un-ignore `envs/*.tfvars` and keep secrets out of tfvars entirely (they live in Secrets Manager, SR-29).

### GQ-10 Journeys for disabling staff and deleting an account

Carried over from v1 traceability gap 1. FR-06 and FR-17 have no journey diagram.

### GQ-11 Virtual waiting room product

ADR-09 decided a waiting room with signed queue tokens but not which product or build. This affects cost, the edge design and NFR-06 testing.

### GQ-12 Chat unavailable when Guardrails is unavailable

SR-32 says chat fails closed. On a match day a Guardrails outage would stop the chatbot. **Answer (2026-12-07):** yes, chat fails closed; the fan sees a short notice and the "talk to a person" option, and the rest of the site is unaffected (D-28).

### GQ-13 Bedrock quotas for match-day chat

Requests per minute and tokens per minute for the EU inference profile need checking against the expected match-day chat load before production, alongside the SR-35 limits.

### GQ-14 Fan deletion and personal data in chat and audit records

When a fan deletes their account (FR-17), chat transcripts are deleted with the account, but audit records cannot be changed during Object Lock retention (D-09). **Answer (2026-12-07):** yes; audit records keep the fan's ID, not names where avoidable, until their retention ends (D-29).

### GQ-15 When the chatbot is built

Closed by D-22: the chatbot is built now, alongside the core ticketing flows.

### GQ-16 Server-sent events through CloudFront and the ALB

ADR-24 needs long-lived responses. Check the ALB idle timeout, CloudFront response timeout and EKS ingress settings, and decide whether the stream path bypasses the waiting room.

## v1 gaps carried over

| v1 gap | Status in v2 |
| --- | --- |
| DFD G1 payment provider | Closed: D-14, SR-14, Level 2 payment |
| DFD G2 chatbot held a full fan JWT | Closed: ADR-05, then ADR-26 |
| DFD G3 direct uploads to S3 | Closed: SR-15, ADR-16, ADR-21 |
| DFD G4 personal data in chat logs | Closed: SR-22, SR-37; retention in GQ-06 |
| DFD G5 MSK as a cross-club store | Closed: ADR-04, then ADR-25 |
| DFD G6 match-day denial of service | Partly closed: ADR-09, FR-32; product choice in GQ-11 |
| Traceability gap 1 (journeys for FR-06, FR-17) | Open as GQ-10 |
| Traceability gap 2 (backup flow) | Open as GQ-08 |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.2 | 2026-12-07 | GQ-17 and GQ-18 added from the threat model v1 hand-backs. |
| 2.1 | 2026-12-07 | GQ-05, GQ-06, GQ-12 and GQ-14 closed by D-26 to D-29. |
| 2.0 | 2026-12-06 | New in architecture v2. |
