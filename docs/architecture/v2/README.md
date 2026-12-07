# MatchPass architecture v2

| | |
| --- | --- |
| **Version** | 2.1 (draft) |
| **Status** | Draft for review. Supersedes the v1 architecture files in [docs/](../../) (dfd.md, hld.md, adr.md, data-model.md, journeys.md, traceability.md), which are kept unchanged apart from a "Superseded by v2" line. |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.5, [security-review.md](../../requirements/security-review.md) |
| **Owner** | Owais |

> Fictional company, simulated data. Brennock Rovers and Ashdane Albion are invented clubs; payments run in test mode only. Designed for production, deployed on demand for demonstration.

## Change history from v1

| Change | Why | Decision or requirement |
| --- | --- | --- |
| One platform per kind of workload, recorded as a map | Make every platform choice explicit and justified | ADR-20 |
| EKS confirmed for every long-running workload; the ECS fallback removed | One architecture in every profile; the fallback implied a second design | ADR-23 supersedes ADR-01; D-18 |
| Upload scanning and the email sender move to Lambda | Untrusted files are never opened inside the cluster; event-driven work costs nothing when idle | ADR-21; SR-15 |
| SQS queues with dead-letter queues carry asynchronous work from the outbox | Emails, refund payouts and ticket reissue must retry safely | ADR-22; FR-19, FR-27, FR-40 |
| No data stream; the outbox stays, with a written trigger for Kinesis | No workload needs a stream; avoids a cross-club data store | ADR-25 supersedes ADR-04 |
| Live updates by server-sent events from EKS; no WebSocket service or connections store | Requirements need one-way push only (chat answers, queue position) | ADR-24 |
| Chat orchestration: read-only tools, guardrails on retrieved text and tool results, refusal path | Owais's AI design rules; prompt injection cannot reach a write | ADR-26 supersedes ADR-05; D-23; SR-30 to SR-39 |
| Knowledge base with club metadata and a vector store | Retrieval filtered by club on the server | ADR-27; SR-31 |
| Claude through the EU inference profile; Titan embeddings in London | Claude is not offered in eu-west-2 without cross-region inference | ADR-28; D-25; NFR-11 reworded |
| Separate log-archive account for CloudTrail and the audit log | Production can write audit records but cannot delete them | D-24; ADR-06 |
| ADRs for the services that had none (Cognito, network, keys, scanner, monitoring, email, CI, budgets, profiles) | Every service traces to a decision | ADR-10 to ADR-19 |
| AI zone drawn as its own trust boundary; Bedrock as an external entity in Level 0 | Model output is untrusted; the model service is outside MatchPass | DFD Level 0, Level 1, Level 2 AI assistant |
| Diagrams as editable draw.io files with PNG previews, one palette | Presentation standard | Diagrams below |
| v2.1: threat model v1 hand-backs applied (TB8, TB9, system paths, passkeys and content publisher, signed ticket codes, AI kill switch, ADR-29, ADR-30) | Owais approved the hand-backs on 2026-12-07 | [threat model v1](../../security/2026-12-07_threat-model_v1.md) section 10 |
| Chatbot built now, alongside the core | Owais's decision | D-22 |

## Files

| File | Contents |
| --- | --- |
| [dfd.md](dfd.md) | Data flow diagrams Level 0, Level 1, Level 2 AI assistant (with OWASP LLM mapping) and Level 2 payment; every flow with its classification |
| [trust-boundaries.md](trust-boundaries.md) | Every trust boundary crossing with its control and requirement, including the model call, retrieval and document ingestion |
| [data-catalogue.md](data-catalogue.md) | Every data entity with owner, classification, club key and retention; retention questions for Owais |
| [hld.md](hld.md) | Runtime view (network tiers, EKS, AI zone, endpoints, log-archive account), component catalogue with requirement IDs, club isolation, key flows, deployment profiles |
| [adr.md](adr.md) | Every ADR with its status; superseded ADRs kept with a pointer; ADR-10 to ADR-28 in full |
| [gaps-and-questions.md](gaps-and-questions.md) | Open gaps and questions, including data residency of the AI models |
| [traceability.md](traceability.md) | Every requirement and decision mapped to at least one artefact |
| [threat-model-handover.md](threat-model-handover.md) | Ordered input for the threat-model session, AI path first |
| [diagrams/](diagrams/) | Eleven .drawio files with PNG previews; generator scripts in [diagrams/src](diagrams/src/) |
| [src/traceability.py](src/traceability.py) | Generates the traceability tables and fails if any requirement or decision has no artefact |

## Diagrams

| # | Diagram | Used in |
| --- | --- | --- |
| 01 | [DFD Level 0](diagrams/01-dfd-level0.png) | dfd.md |
| 02 | [DFD Level 1](diagrams/02-dfd-level1.png) | dfd.md |
| 03 | [DFD Level 2: AI assistant](diagrams/03-dfd-level2-ai-assistant.png) | dfd.md |
| 04 | [DFD Level 2: payment](diagrams/04-dfd-level2-payment.png) | dfd.md |
| 05 | [HLD runtime view](diagrams/05-hld-runtime.png) | hld.md |
| 06 | [Club isolation](diagrams/06-club-isolation.png) | hld.md |
| 07 | [Deployment profiles](diagrams/07-deployment-profiles.png) | hld.md |
| 08 | [Cross-club request refused](diagrams/08-seq-cross-club-refused.png) | hld.md |
| 09 | [Chatbot refuses an injection](diagrams/09-seq-chatbot-refusal.png) | hld.md |
| 10 | [Buying a ticket](diagrams/10-seq-buy-ticket.png) | hld.md |
| 11 | [Delivery and profile boundaries](diagrams/11-delivery-and-profiles.png) | dfd.md |

Every diagram was rendered with the draw.io viewer and checked by script for overlapping labels and shapes before this version was published.

## Terms

| Term | Meaning |
| --- | --- |
| Club | A football club using MatchPass. Each club is a tenant: its records carry `club_id` and are isolated from other clubs. |
| Fan | A member of the public with a MatchPass account (persona P-01). |
| Staff | Club staff and MatchPass staff, who sign in through the staff pool with MFA. |
| Chatbot | The fan-facing AI assistant feature. The **chat service** is the component that runs it. |
| Profile | A deployment profile (production, demo, showcase, local) from D-18. |
