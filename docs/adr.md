# Architecture decision records

| | |
| --- | --- |
| **Version** | 1.0 |
| **Status** | Superseded by v2: see [architecture/v2/adr.md](architecture/v2/adr.md), which carries ADR-01 to ADR-09 forward and adds ADR-10 to ADR-28. Kept for the record. |
| **Date** | 2026-12-06 |
| **Based on** | requirements.md v1.2 |
| **Owner** | Owais |

> Fictional company, simulated data.

All nine accepted by Owais on 2026-12-06. Each recommends one option.

| ADR | Decision | Recommendation | Status |
| --- | --- | --- | --- |
| ADR-01 | Compute for the back-end API | Amazon EKS | Accepted |
| ADR-02 | Database and how club separation is enforced | RDS PostgreSQL, shared schema, `club_id` + row-level security | Accepted |
| ADR-03 | API front door | CloudFront + WAF to ALB for fan/admin; API Gateway for partners only | Accepted |
| ADR-04 | Sales events stream | Defer MSK; outbox table in RDS | Accepted |
| ADR-05 | Chatbot access to data | Through the back-end API with a scoped, short-lived token | Accepted |
| ADR-06 | Tamper-resistant audit log | S3 Object Lock, compliance mode, 2 years | Accepted |
| ADR-07 | Front-end hosting | Static sites on S3 + CloudFront, two distributions | Accepted |
| ADR-08 | Infrastructure as code | Terraform with encrypted remote state | Accepted (D-11) |
| ADR-09 | High-demand sales | Virtual waiting room in front of checkout | Accepted |

## ADR-01 Compute for the back-end API

- **Status:** Accepted, 2026-12-06 (Owais).
- **Context:** one back-end API, chatbot orchestrator and scanner jobs; NFR-06 needs a burst of 500 checkouts/min; NFR-18 caps dev at £75/month idle.
- **Options:** (a) EKS, (b) ECS Fargate, (c) Lambda.
- **Decision:** **EKS**, because it is the course's proposed stack (KAN-17, tech stack page) and supports per-pod IAM for the API, chatbot and scanner.
- **Consequences:** EKS control plane is about £60/month, close to the dev ceiling. Torn down after each session (D-11). If the ceiling bites, ECS Fargate is the fallback with no design change above the container.
- **Serves:** NFR-06, NFR-18, NFR-20.

## ADR-02 Database and club separation

- **Status:** Accepted, 2026-12-06 (Owais).
- **Context:** zero appetite for cross-club exposure (D-01, NFR-01).
- **Options:** (a) shared schema with `club_id` + RLS, (b) schema per club, (c) database per club.
- **Decision:** **(a) shared schema, `club_id` on every club-owned table, PostgreSQL RLS** keyed to `app.club_id` set per request from the token.
- **Consequences:** one database to run and migrate; isolation is enforced twice (API + RLS) and tested on every PR (NFR-01). The app's DB role must not be the table owner or have `BYPASSRLS`.
- **Serves:** FR-07, FR-08, NFR-01, SR-23.

## ADR-03 API front door

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) API Gateway for everything, (b) ALB for everything, (c) ALB for fan/admin + API Gateway for partners.
- **Decision:** **(c)**. Partners need per-key usage plans (FR-31); fan and admin traffic gets WAF bot control on CloudFront and the ALB (FR-21).
- **Consequences:** two entry patterns to secure; both end at the same API, which checks every token itself (FR-04).
- **Serves:** FR-21, FR-23, FR-29 to FR-31, NFR-05.

## ADR-04 Sales events stream

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) Amazon MSK, (b) EventBridge, (c) outbox table in RDS.
- **Decision:** **(c) outbox table** for release one; reports (FR-26, NFR-24) read it, filtered by `club_id` with RLS.
- **Consequences:** saves the most expensive item against NFR-18 and removes a cross-club data store (gap G5). Move to EventBridge or MSK if volume grows.
- **Serves:** FR-26, NFR-18, NFR-24, AS-08.

## ADR-05 Chatbot access to data

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) browser calls chatbot with the full fan JWT (current Level 1), (b) chat goes through the back-end API, which swaps the JWT for a scoped 15-minute token, (c) chatbot gets read access to the database.
- **Decision:** **(b)**. Option (c) breaks D-03 and SR-19; (a) leaves a full fan token inside the untrusted zone (G2).
- **Consequences:** one more hop for chat; Level 1 F9 is redrawn as P1 to P5 to P6.
- **Serves:** FR-33 to FR-36, SR-19, D-03.

## ADR-06 Tamper-resistant audit log

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) RDS table, (b) CloudWatch Logs, (c) S3 Object Lock in compliance mode.
- **Decision:** **(c)**, 2-year retention, written by a write-only role; searched with Athena by platform admins and auditors.
- **Consequences:** nobody, including root, can delete records during retention (D-09). Retention can't be shortened, so test in dev with a short period.
- **Serves:** FR-37, FR-38, NFR-09, NFR-10.

## ADR-07 Front-end hosting

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** **static builds on private S3 behind CloudFront (origin access control)**, one distribution per front door, each with WAF.
- **Consequences:** no servers to patch; the admin portal has its own domain and is never linked from the fan site (FR-23).
- **Serves:** FR-23, NFR-02, NFR-14, NFR-15.

## ADR-08 Infrastructure as code

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** **Terraform**, S3 remote state encrypted with KMS and locked, one workspace per environment, scanned in CI.
- **Serves:** D-11, NFR-20, SR-25.

## ADR-09 High-demand sales

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) autoscale only, (b) virtual waiting room with signed queue tokens before checkout.
- **Decision:** **(b)**, with WAF bot control in front, so checkout load stays at the rate the database can take.
- **Serves:** FR-21, NFR-06, NFR-07.
