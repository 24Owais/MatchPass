# MatchPass

A multi-club football ticketing platform where fans buy, resell and transfer tickets at face value or less.
Each club's data is isolated from every other club, and an AI assistant answers fan questions with read-only access to the fan's own orders.

![Status](https://img.shields.io/badge/status-design%20complete%2C%20build%20starting-495057)
![Cloud](https://img.shields.io/badge/cloud-AWS%20eu--west--2-495057)
![Platform](https://img.shields.io/badge/platform-Amazon%20EKS-495057)
![IaC](https://img.shields.io/badge/IaC-Terraform-495057)

> Fictional company, simulated data. Brennock Rovers and Ashdane Albion are invented clubs, and payments run in test mode only. Designed for production, built by me, deployed on demand for demonstration.

## Contents

1. [Problem](#problem)
2. [Capabilities](#capabilities)
3. [Architecture](#architecture)
4. [Technology](#technology)
5. [Security by design](#security-by-design)
6. [Key flows](#key-flows)
7. [Environments](#environments)
8. [Requirements](#requirements)
9. [Delivery](#delivery)
10. [Repository](#repository)
11. [Status](#status)

## Problem

Tickets for popular fixtures are bought by bots and resold above face value, and every club runs its own ticketing site. MatchPass gives fans one place to buy from any club, allows resale only at face value or less, and gives each club an admin portal for its fixtures, prices and refunds. Because many clubs share one platform, one club seeing another club's data is treated as the worst possible failure (risk appetite: zero).

The success measure is that at least 98% of tickets for every fixture reach a verified fan at face value or less (D-05).

## Capabilities

| Area | What it does | Requirements |
| --- | --- | --- |
| Fan site | Browse fixtures, buy through a virtual waiting room, view and transfer tickets, upload accessibility evidence once for every club | FR-10 to FR-17, FR-20, FR-21 |
| Fair-price resale | List a ticket at face value or less; the buyer gets a new ticket code and the old one stops working | FR-18, FR-19, FR-22 |
| Admin portal | On its own domain; club staff manage fixtures, prices, refunds and dashboards for their own club only | FR-23 to FR-28 |
| Partner API | Read-only availability and turnstile validation for contracted clubs, with an offline fallback list | FR-29 to FR-32 |
| AI assistant | Answers policy questions, reads the fan's own orders, drafts refund requests that the fan submits; can always hand over to a person | FR-33 to FR-36 |
| Audit | Every action recorded; nobody can change or delete the log | FR-37, FR-38 |

## Architecture

![HLD runtime view](docs/architecture/v2/diagrams/05-hld-runtime.png)

The production profile runs in one AWS account in eu-west-2 across two availability zones. Fan and admin traffic enters through CloudFront, AWS WAF and a virtual waiting room. Partner traffic enters through API Gateway. Long-running workloads run on Amazon EKS in private subnets, and the database sits in isolated subnets with no route to the internet. The AI assistant has its own trust boundary. The audit log is kept in a separate log-archive account. Full design: [architecture v2](docs/architecture/v2/README.md).

| Document | Contents |
| --- | --- |
| [Data flow diagrams](docs/architecture/v2/dfd.md) | Level 0, Level 1, Level 2 AI assistant and Level 2 payment, with a classification on every flow |
| [High-level design](docs/architecture/v2/hld.md) | Runtime view, component catalogue, club isolation, key flows, deployment profiles |
| [Decisions](docs/architecture/v2/adr.md) | ADR-01 to ADR-28 |
| [Trust boundaries](docs/architecture/v2/trust-boundaries.md) | Every boundary crossing with its control |
| [Data catalogue](docs/architecture/v2/data-catalogue.md) | Owner, classification, club key and retention per entity |

## Technology

| Concern | Choice | Decision |
| --- | --- | --- |
| Long-running workloads | Amazon EKS (back-end API, live updates, chat service, workers) | ADR-23 |
| Event-driven work | AWS Lambda (upload file mover, email sender) | ADR-21 |
| Database | RDS PostgreSQL with row-level security per club | ADR-02 |
| Front ends | S3 and CloudFront, two distributions | ADR-07 |
| Edge | CloudFront, AWS WAF, virtual waiting room; API Gateway for partners | ADR-03, ADR-09 |
| Identity | Amazon Cognito, separate fan and staff pools, TOTP for staff | ADR-11 |
| Asynchronous work | Outbox table, Amazon SQS with dead-letter queues | ADR-22, ADR-25 |
| Live updates | Server-sent events | ADR-24 |
| AI | Amazon Bedrock: Claude through the EU inference profile, Titan embeddings in London, Guardrails, Knowledge Bases | ADR-12, ADR-26, ADR-27, ADR-28 |
| Upload scanning | GuardDuty Malware Protection for S3 | ADR-16 |
| Keys and secrets | AWS KMS, Secrets Manager | ADR-15 |
| Monitoring | CloudWatch, CloudTrail, GuardDuty, Security Hub, Config | ADR-17 |
| Infrastructure as code | Terraform, one state backend per profile account | ADR-08, ADR-10 |
| Delivery | CI with secret, code, dependency, container and IaC scans; ECR | ADR-18 |

## Security by design

| Control | How | Requirements |
| --- | --- | --- |
| Club isolation | Club ID taken from the verified token only; route checks; PostgreSQL row-level security; per-club S3 prefixes. A cross-club request returns not-found and raises an alert | NFR-01, SR-01 to SR-03, D-16 |
| Fan data | Ownership check on every object; accessibility evidence treated as special-category data; uploads quarantined and scanned | SR-04, SR-15, D-02 |
| Staff access | Separate identity pool, TOTP for every staff login, short sessions, step-up for sensitive actions | SR-06, SR-07, D-17 |
| Payments | Hosted checkout; card data never reaches MatchPass; signed webhooks; prices from the database | SR-09, SR-14, D-14 |
| AI assistant | Scoped read-only token; five read-only tools; Guardrails on input, retrieved text, tool results and output; plain-text answers; fails closed | SR-19, SR-30 to SR-39, D-23 |
| Audit | S3 Object Lock in compliance mode in a separate account; production can write but cannot delete | FR-37, D-09, D-24 |
| Same security everywhere | Every deployment profile runs the same controls; only sizes and retention periods differ | SR-29 |

Threats are recorded in the [security review](docs/requirements/security-review.md) (AI threats AT-01 to AT-11, mapped to the OWASP LLM Top 10 2025 and MITRE ATLAS) and handed over for threat modelling in [threat-model-handover.md](docs/architecture/v2/threat-model-handover.md). No threat-model session or penetration test has taken place yet.

## Key flows

| Flow | Diagram |
| --- | --- |
| Buying a ticket | [Sequence](docs/architecture/v2/diagrams/10-seq-buy-ticket.png) |
| A cross-club request is refused | [Sequence](docs/architecture/v2/diagrams/08-seq-cross-club-refused.png) |
| The AI assistant refuses a prompt injection | [Sequence](docs/architecture/v2/diagrams/09-seq-chatbot-refusal.png) |
| AI assistant data flow with OWASP LLM mapping | [DFD Level 2](docs/architecture/v2/diagrams/03-dfd-level2-ai-assistant.png) |

## Environments

One architecture and one codebase, deployed as four profiles that differ only by allow-listed configuration (D-18, SR-29).

| Profile | What it is | Running |
| --- | --- | --- |
| Production | The full design, two availability zones, Multi-AZ database | Designed and documented, not run |
| Demo | The same modules in one availability zone with small sizes | Created before a demo, destroyed after |
| Showcase | Static front end and a recorded walkthrough | Always on |
| Local | Laptop, same migrations and row-level security, real Cognito sign-in | On the developer's machine |

How a live demo is run, from pre-flight checks to teardown, is in the [demo plan](docs/demo-plan.md). The setting-by-setting comparison of production and demo, with the risk accepted for each difference, is in the [HLD](docs/architecture/v2/hld.md#production-and-demo-setting-by-setting).

## Requirements

| Document | Contents |
| --- | --- |
| [requirements.md](docs/requirements/requirements.md) | Decisions D-01 to D-25 and 110 numbered requirements (FR, DR, NFR, SR) with priority, status and Jira trace |
| [requirements-challenge-log.md](docs/requirements/requirements-challenge-log.md) | Enterprise architect review (RC-01 to RC-17) |
| [security-review.md](docs/requirements/security-review.md) | Security review, including the AI threat model |
| [traceability.md](docs/architecture/v2/traceability.md) | Every requirement and decision mapped to the design, checked by script |

## Delivery

Work is tracked in Jira (project KAN), and every commit carries a ticket key. Changes reach main through pull requests. The pipeline design blocks merges on high or critical findings from secret, code, dependency, container and IaC scans (SR-25). It also runs the cross-club test suite and the AI test suite on every pull request (NFR-01, SR-39).

## Repository

| Path | Contents |
| --- | --- |
| [docs/requirements/](docs/requirements/) | Requirements and reviews |
| [docs/demo-plan.md](docs/demo-plan.md) | How a live demo of the demo profile is created, checked, presented and torn down |
| [docs/architecture/v2/](docs/architecture/v2/) | Current architecture: documents, draw.io diagrams with PNG previews, generator scripts |
| [docs/](docs/) | Architecture v1 files, kept for the record and marked as superseded (journeys remain current apart from J-03) |

## Status

Requirements, the architect and security reviews, and architecture v2 are written; the requirements are not yet signed off and some assumptions are still open (see [gaps and questions](docs/architecture/v2/gaps-and-questions.md)). The build is starting. There is no application code, deployed environment, customer or production traffic yet, and no test or uptime results to report.
