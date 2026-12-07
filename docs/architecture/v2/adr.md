# Architecture decision records (v2)

| | |
| --- | --- |
| **Version** | 2.1 (draft) |
| **Status** | Draft for review. Supersedes [docs/adr.md](../../adr.md) v1.0. ADR-01 to ADR-09 are carried over unchanged in substance; replaced ADRs are kept and marked, never deleted. |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.5 |
| **Owner** | Owais |

> Fictional company, simulated data.

Each ADR recommends one option. "Accepted" means Owais approved the decision: ADR-01 to ADR-09 on 2026-12-06 in v1, ADR-10 to ADR-26 and ADR-28 on 2026-12-06 when he approved the stack proposal and the v2 plan. ADR-27 is still Proposed because it depends on a regional availability check (GQ-02).

## Index

| ADR | Decision | Choice | Status |
| --- | --- | --- | --- |
| ADR-01 | Compute for the back-end API | Amazon EKS, with ECS Fargate as a fallback | Superseded by ADR-23 |
| ADR-02 | Database and club separation | RDS PostgreSQL, shared schema, `club_id` and row-level security | Accepted; amended by the threat model v1 |
| ADR-03 | API front door | CloudFront and WAF to ALB for fan and admin; API Gateway for partners only | Accepted; amended by the threat model v1 |
| ADR-04 | Sales events stream | Defer MSK; outbox table in RDS | Superseded by ADR-25 |
| ADR-05 | Chatbot access to data | Through the back-end API with a scoped, short-lived token | Superseded by ADR-26 |
| ADR-06 | Tamper-resistant audit log | S3 Object Lock, compliance mode | Accepted; amended by D-21 and D-24; amended by the threat model v1 |
| ADR-07 | Front-end hosting | Static sites on S3 and CloudFront, two distributions | Accepted |
| ADR-08 | Infrastructure as code | Terraform with encrypted remote state | Accepted; amended by D-19 and ADR-10 |
| ADR-09 | High-demand sales | Virtual waiting room in front of checkout | Accepted |
| ADR-10 | Deployment profiles | One set of Terraform modules; tfvars allow-list per profile | Accepted |
| ADR-11 | Identity | Amazon Cognito, separate fan and staff pools | Accepted; amended by the threat model v1 |
| ADR-12 | AI model platform and guardrails | Amazon Bedrock with Bedrock Guardrails | Accepted |
| ADR-13 | Network | VPC with public, private and isolated tiers; NAT; VPC endpoints | Accepted; amended by the threat model v1 |
| ADR-14 | DNS, certificates and email domain | Route 53, ACM, Amazon SES | Accepted |
| ADR-15 | Keys and secrets | AWS KMS customer-managed keys; Secrets Manager | Accepted; amended by the threat model v1 |
| ADR-16 | Upload malware scanning | GuardDuty Malware Protection for S3 | Accepted |
| ADR-17 | Monitoring and security alerting | CloudWatch, CloudTrail, GuardDuty, Security Hub, Config | Accepted; amended by the threat model v1 |
| ADR-18 | Build and delivery | CI pipeline with five scanner types; ECR | Accepted; amended by the threat model v1 |
| ADR-19 | Cost control, tags and teardown | AWS Budgets, default tags, leftovers check | Accepted |
| ADR-20 | Workload map | One platform per kind of workload | Accepted; amended by the threat model v1 |
| ADR-21 | Event-driven functions | AWS Lambda for the file mover and email sender only | Accepted; amended by the threat model v1 |
| ADR-22 | Asynchronous work | Amazon SQS with dead-letter queues, fed by the outbox relay | Accepted |
| ADR-23 | Container platform | Amazon EKS for every long-running workload, in every profile | Accepted; supersedes ADR-01; amended by the threat model v1 |
| ADR-24 | Live updates | Server-sent events from the back-end API on EKS | Accepted |
| ADR-25 | Streaming | No data stream; outbox and SQS, with a written trigger for Kinesis | Accepted; supersedes ADR-04 |
| ADR-26 | Chat orchestration | Chat service on EKS with read-only tools, layered guards and a refusal path | Accepted; supersedes ADR-05; amended by the threat model v1 |
| ADR-27 | Vector store for the knowledge base | Amazon S3 Vectors if offered in eu-west-2, otherwise OpenSearch Serverless | Proposed |
| ADR-28 | Model region | Claude through the EU geographic inference profile; Titan embeddings in eu-west-2 | Accepted (D-25); amended by the threat model v1 |
| ADR-29 | Organisation guardrails | AWS Organizations SCPs, root controls and break-glass | Accepted |
| ADR-30 | Turnstile validation | Signed rotating codes; public key and revocation list on devices; 10-minute staleness limit | Accepted |

## ADR-01 Compute for the back-end API

- **Status:** Superseded by ADR-23 on 2026-12-06. Kept for the record.
- **Context:** one back-end API, chatbot orchestrator and scanner jobs; NFR-06 needs a burst of 500 checkouts a minute.
- **Options:** (a) EKS, (b) ECS Fargate, (c) Lambda.
- **Decision:** EKS, with per-pod IAM for the API, chatbot and scanner.
- **Consequences:** ECS Fargate was named as a fallback if cost became a problem. ADR-23 removes the fallback, because a second container platform would mean a second design (D-18), and moves the scanner out of the cluster (ADR-16, ADR-21).
- **Serves:** NFR-06, NFR-20.

## ADR-02 Database and club separation

- **Status:** Accepted, 2026-12-06 (Owais).
- **Context:** zero appetite for cross-club exposure (D-01, NFR-01).
- **Options:** (a) shared schema with `club_id` and RLS, (b) schema per club, (c) database per club.
- **Decision:** (a) shared schema, `club_id` on every club-owned table, PostgreSQL RLS keyed to `app.club_id`, set per request from the token.
- **Consequences:** one database to run and migrate; isolation is enforced twice (API and RLS) and tested on every pull request (NFR-01). The application's database role must not own the tables or hold `BYPASSRLS`.
- **Amendment (threat model v1, 2026-12-07; D-33, SR-42 to SR-44):** No runtime database role has `BYPASSRLS` or owns a table. Each cross-club system path (outbox relay, webhook receiver, retention jobs, metric reports, multi-club partner calls) has its own role that can only call audited `SECURITY DEFINER` functions returning IDs, then sets that club's context and reads under RLS. Fan routes use a fan context (`app.fan_id`) so fans see their own records across clubs. Context is set per transaction (`SET LOCAL`) and pooled connections are reset; with no context set, every club table returns zero rows.
- **Serves:** FR-07, FR-08, NFR-01, SR-03, SR-23.

## ADR-03 API front door

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) API Gateway for everything, (b) ALB for everything, (c) ALB for fan and admin, API Gateway for partners.
- **Decision:** (c). Partners need per-key usage plans (FR-31); fan and admin traffic gets WAF bot control on CloudFront and the ALB (FR-21).
- **Consequences:** two entry patterns to secure; both end at the same API, which checks every token itself (FR-04).
- **Amendment (threat model v1, 2026-12-07; SR-46, SR-47, D-40):** The ALB accepts traffic only from CloudFront (managed prefix list and origin secret header) and the API Gateway VPC link. Partner identity is accepted only on a dedicated partner listener, and CloudFront and the ALB strip partner headers on other paths. Authenticated API and stream responses are never cached. Availability is returned to partners in bands.
- **Serves:** FR-21, FR-23, FR-29 to FR-31, NFR-05.

## ADR-04 Sales events stream

- **Status:** Superseded by ADR-25 on 2026-12-06. Kept for the record.
- **Options:** (a) Amazon MSK, (b) EventBridge, (c) outbox table in RDS.
- **Decision:** (c) outbox table for release one; reports read it, filtered by `club_id` with RLS.
- **Consequences:** removed a cross-club data store (v1 gap G5). ADR-25 keeps the outbox, adds SQS for delivery and replaces "move to EventBridge or MSK if volume grows" with a measurable trigger.
- **Serves:** FR-26, NFR-24.

## ADR-05 Chatbot access to data

- **Status:** Superseded by ADR-26 on 2026-12-06. Kept for the record.
- **Options:** (a) browser calls the chatbot with the full fan JWT, (b) chat goes through the back-end API, which swaps the JWT for a scoped 15-minute token, (c) chatbot reads the database.
- **Decision:** (b). Option (c) breaks D-03 and SR-19; (a) leaves a full fan token inside the untrusted zone (v1 gap G2).
- **Consequences:** ADR-26 keeps the scoped token and adds read-only tools, guards on retrieved text and tool results, and the refusal path.
- **Serves:** FR-33 to FR-36, SR-19, D-03.

## ADR-06 Tamper-resistant audit log

- **Status:** Accepted, 2026-12-06 (Owais). Amended by D-21 and D-24 on 2026-12-06.
- **Options:** (a) RDS table, (b) CloudWatch Logs, (c) S3 Object Lock in compliance mode.
- **Decision:** (c), written by a write-only role and searched with Athena by platform admins and auditors.
- **Amendments:** compliance mode in every profile; only the retention period is configuration, 2 years in production and 1 day in demo (D-21). The bucket, CloudTrail and Athena live in a separate log-archive account; production can write records but holds no permission to change or delete them (D-24).
- **Consequences:** nobody, including the root user, can delete records during retention (D-09). Retention cannot be shortened once set.
- **Amendment (threat model v1, 2026-12-07; D-38, D-42, SR-77, SR-103):** Audit records use unique keys with conditional writes, so no record can be shadowed by a new version, and carry the hash of the previous record, checked daily. Refund approval, role change, partner key issue, knowledge-base publish and cross-club denial fail if their audit write fails. Records hold IDs, action types and results, never amounts or personal content.
- **Serves:** FR-37, FR-38, NFR-09, NFR-10, D-09, D-21, D-24.

## ADR-07 Front-end hosting

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** static builds on private S3 behind CloudFront (origin access control), one distribution per front door, each with WAF.
- **Consequences:** no servers to patch; the admin portal has its own domain and is never linked from the fan site (FR-23).
- **Serves:** FR-23, NFR-02, NFR-04, NFR-14, NFR-15.

## ADR-08 Infrastructure as code

- **Status:** Accepted, 2026-12-06 (Owais). Amended by D-19 and ADR-10.
- **Decision:** Terraform, remote state encrypted with KMS and locked, scanned in CI.
- **Amendment:** "one workspace per environment" is replaced by one state backend in each profile's own account (D-19), with profile differences limited to the tfvars allow-list (ADR-10).
- **Serves:** NFR-20, SR-25, D-11, D-18, D-19.

## ADR-09 High-demand sales

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) autoscale only, (b) virtual waiting room with signed queue tokens before checkout.
- **Decision:** (b), with WAF bot control in front, so checkout load stays at the rate the database can take.
- **Serves:** FR-21, NFR-06, NFR-07, SR-13.

## ADR-10 Deployment profiles

- **Status:** Accepted, 2026-12-06 (Owais).
- **Context:** D-18 requires one architecture deployed as production, demo, showcase and local, with identical security (SR-29).
- **Options:** (a) one module set with a tfvars file per profile and an allow-list of keys that may differ, (b) separate Terraform per profile, (c) feature flags in modules.
- **Decision:** (a). `envs/<profile>.tfvars` may set only allow-listed size, count, retention-period, recovery-period and naming keys. CI rejects any other key and any profile condition in a security module.
- **Consequences:** a security control cannot be switched off for a cheaper profile. The repository's `.gitignore` currently ignores `*.tfvars`, which would hide these files; this is GQ-09.
- **Serves:** NFR-20, SR-29, D-18, D-19, D-20.

## ADR-11 Identity

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) Amazon Cognito, (b) a hosted identity provider outside AWS, (c) self-built authentication.
- **Decision:** (a), with two user pools: fans (self sign-up, optional MFA) and staff (admin-created, TOTP mandatory, role and club claims).
- **Consequences:** two populations cannot be confused; the local profile signs in against a small real pool (D-20).
- **Amendment (threat model v1, 2026-12-07; D-43, SR-40, SR-41, SR-91, SR-101, SR-102):** Role and club claims are set only from the database by a pre-token-generation function; no app client may write authorisation attributes. Platform admins and the new content-publisher role sign in with passkeys or security keys; club staff keep TOTP. Each API accepts only its own profile's pool issuers; the always-on local pool is invitation only.
- **Serves:** FR-01 to FR-06, SR-05 to SR-08, SR-27, D-07, D-17, D-20.

## ADR-12 AI model platform and guardrails

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) Amazon Bedrock with Bedrock Guardrails and Knowledge Bases, (b) a model provider's API outside AWS, (c) a self-hosted open model on EKS.
- **Decision:** (a). Prompts stay inside AWS under the account's IAM and VPC endpoints; Guardrails can be applied separately to input, retrieved text, tool results and output (ApplyGuardrail).
- **Consequences:** model choice is limited to Bedrock's catalogue and regions (ADR-28). Model IDs and the guardrail version are pinned in Terraform (SR-36).
- **Serves:** FR-33 to FR-36, NFR-11, SR-21, SR-32, SR-36, INF-08.

## ADR-13 Network

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** one VPC per profile account with public subnets (load balancer, NAT), private subnets (EKS, Lambda) and isolated subnets (RDS, no route out). VPC endpoints for S3, ECR, Secrets Manager, KMS, SQS, SES, Bedrock and CloudWatch; bucket policies require the endpoint.
- **Consequences:** AWS service traffic stays off the internet; NAT is needed only for the payment provider and similar external calls. NAT count is a profile setting (one per AZ in production, one in demo).
- **Amendment (threat model v1, 2026-12-07; SR-86):** VPC endpoint policies allow only resources in MatchPass's AWS organisation. NAT egress is limited to an allow-list of external hosts such as the payment provider (Should).
- **Serves:** SR-15, SR-23, NFR-02.

## ADR-14 DNS, certificates and email domain

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** Route 53 hosts the fan, admin and partner domains with DNSSEC; ACM issues the certificates; Amazon SES sends transactional email from the MatchPass domain with SPF, DKIM and DMARC at enforcement.
- **Consequences:** the admin portal keeps its own domain (FR-23); email reputation depends on the domain records being correct before the first send.
- **Serves:** FR-23, FR-40, SR-26, INF-11.

## ADR-15 Keys and secrets

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** customer-managed KMS keys per data class; Secrets Manager for database credentials, signing keys and the payment webhook secret, with rotation. Deletion and recovery windows are profile settings (30 days in production, 7 in demo).
- **Amendment (threat model v1, 2026-12-07; D-37, SR-54, SR-63, SR-96):** Two KMS asymmetric keys are added: one signs scoped chat tokens (audience chat-tools, bound to fan and chat session), one signs on-screen ticket codes. Both rotate under a tested procedure.
- **Serves:** SR-14, SR-23, SR-29.

## ADR-16 Upload malware scanning

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) GuardDuty Malware Protection for S3, (b) an open-source scanner in an EKS job, (c) a third-party scanning service.
- **Decision:** (a) on the quarantine bucket. A Lambda file mover (ADR-21) moves only objects tagged clean to the club prefix; infected objects are deleted and alerted.
- **Consequences:** untrusted files are never opened inside the cluster; no signature updates to maintain.
- **Serves:** FR-15, FR-16, SR-15, INF-05.

## ADR-17 Monitoring and security alerting

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** CloudWatch logs, metrics and alarms for every component; CloudTrail organisation trail into the log-archive account; GuardDuty, Security Hub and Config rules. The SR-24 events (cross-club attempts, failed admin logins, bulk purchases, unusual chatbot behaviour, role changes, audit-log access) raise alerts within 5 minutes.
- **Amendment (threat model v1, 2026-12-07; SR-74, SR-97, SR-98):** Security Hub runs the CIS AWS Foundations and AWS Foundational Security Best Practices standards in every account; kube-bench runs the CIS EKS benchmark weekly; security-relevant application logs are copied to the log-archive account; AI alerts in SR-74 are added to the SR-24 set.
- **Serves:** NFR-17, SR-24, D-16, D-24.

## ADR-18 Build and delivery

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** a CI pipeline that runs secret, code, dependency, container and IaC scans and blocks merges on high or critical findings; images stored in ECR with scanning on push and signed before deploy; no direct pushes to main. The AI test suite runs in the same pipeline (SR-39, D-22).
- **Amendment (threat model v1, 2026-12-07; SR-80 to SR-82, SR-99):** CI reaches AWS only through OIDC; pull requests use a read-only plan role; apply runs only from protected main with a required reviewer; actions are pinned to commit SHA; each image carries a CycloneDX SBOM. Signatures are verified at EKS admission (SR-83), not only produced.
- **Serves:** SR-21, SR-25, SR-39, D-22, INF-14.

## ADR-19 Cost control, tags and teardown

- **Status:** Accepted, 2026-12-06 (Owais).
- **Decision:** default tags (Project, Profile, Owner, ManagedBy, DataClass, plus ExpiresAt in demo) from the Terraform provider; AWS Budgets with alerts in the demo account before its first deploy; a leftovers check after every teardown; a Bedrock spend alarm (SR-35).
- **Serves:** NFR-18, NFR-25, NFR-26, SR-35, AS-08.

## ADR-20 Workload map

- **Status:** Accepted, 2026-12-06 (Owais).
- **Context:** the stack uses several compute and messaging services; each needs a reason.
- **Decision:**

| Kind of workload | Platform | Examples |
| --- | --- | --- |
| Long-running, needs the database and RLS | EKS (ADR-23) | Back-end API, live updates, chat service, outbox relay, payout and reissue workers, retention jobs |
| Short, event-driven, no database | Lambda (ADR-21) | File mover, email sender |
| Static content | S3 and CloudFront (ADR-07) | Fan site, admin portal |
| Asynchronous hand-off | SQS (ADR-22) | Email jobs, refund payouts, ticket reissue |
| Managed AI | Bedrock (ADR-12) | Model calls, guardrails, knowledge base |

- **Consequences:** Lambda never connects to RDS, so RLS has one enforcement path.
- **Amendment (threat model v1, 2026-12-07; SR-61):** Lambda still never connects to RDS. The email sender gets the rendered email for one message ID from a narrow internal route in the back-end API, which reloads under RLS.
- **Serves:** NFR-06, NFR-20.

## ADR-21 Event-driven functions

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) Lambda for the file mover and email sender, (b) EKS jobs for both.
- **Decision:** (a). Both are triggered by events, run for seconds and need no database access.
- **Consequences:** nothing runs when idle; untrusted files stay out of the cluster. Lambda functions sit in private subnets and use VPC endpoints.
- **Amendment (threat model v1, 2026-12-07; SR-61):** The email sender calls the internal render route described in ADR-20; queue bodies hold IDs only.
- **Serves:** FR-40, SR-15, NFR-18.

## ADR-22 Asynchronous work

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) SQS with dead-letter queues, (b) EventBridge, (c) process inside the web request.
- **Decision:** (a). The outbox relay on EKS reads committed events and sends messages carrying IDs only; consumers reload the record under RLS; dead-letter queues are alarmed.
- **Consequences:** emails, payouts and reissues retry safely without double-sending (idempotency keys).
- **Serves:** FR-19, FR-27, FR-40, NFR-07, SR-03.

## ADR-23 Container platform

- **Status:** Accepted, 2026-12-06 (Owais). Supersedes ADR-01.
- **Options:** (a) EKS for every long-running workload in every profile, (b) EKS in production and ECS Fargate in demo, (c) ECS Fargate everywhere.
- **Decision:** (a). The back-end API, live updates, chat service and workers run on EKS in their own namespaces, with EKS Pod Identity giving each its own IAM role and network policies between them.
- **Consequences:** one platform to secure and test (SR-29); the demo pays the EKS control-plane charge for the hours it runs, inside the per-run ceiling (AS-08).
- **Amendment (threat model v1, 2026-12-07; SR-83, SR-84):** Every namespace has a default-deny network policy; admission accepts only signed images from MatchPass ECR; pods run under the restricted pod security standard; nodes enforce IMDSv2 with hop limit 1; the cluster endpoint is private.
- **Serves:** NFR-06, NFR-20, SR-19, SR-29, D-18.

## ADR-24 Live updates

- **Status:** Accepted, 2026-12-06 (Owais).
- **Options:** (a) server-sent events from the back-end API, (b) API Gateway WebSocket API with a connections table, (c) client polling.
- **Decision:** (a). Every live need is one-way: streamed chat answers, queue position, order status.
- **Consequences:** no WebSocket service or connections store to secure; the ALB idle timeout and CloudFront settings must allow long-lived responses.
- **Serves:** FR-21, FR-33, NFR-04.

## ADR-25 Streaming

- **Status:** Accepted, 2026-12-06 (Owais). Supersedes ADR-04.
- **Options:** (a) no stream: outbox and SQS, (b) Kinesis Data Streams, (c) Amazon MSK.
- **Decision:** (a). Reports read the outbox under RLS; delivery goes through SQS.
- **Trigger to revisit:** sustained events above 1,000 a second, or more than one consumer that needs to replay history. Then Kinesis, partitioned by club, is the first option.
- **Consequences:** no cross-club data store; one fewer service in every profile.
- **Serves:** FR-26, NFR-24, NFR-01.

## ADR-26 Chat orchestration

- **Status:** Accepted, 2026-12-06 (Owais). Supersedes ADR-05.
- **Options:** (a) own chat service on EKS calling Bedrock directly, (b) Bedrock Agents, (c) a hosted agent framework.
- **Decision:** (a). The chat service receives the message and a scoped, read-only 15-minute token from the back-end API, applies Guardrails to input, retrieved text, tool results and output, offers the model five read-only tools with strict schemas, and sends anything blocked to a fixed refusal with a "talk to a person" option. Refund requests are drafted by the chatbot and submitted by the fan with their own session (D-23).
- **Consequences:** every step that matters for security is code MatchPass controls and tests (SR-39); more code to maintain than a managed agent.
- **Amendment (threat model v1, 2026-12-07; D-32, SR-62 to SR-66, SR-69, SR-78):** Only the current session's turns reach the model; the chat service cannot read chat history (D6). The refund form loads the order from the API and shows the model's draft as quoted fan text. Club-written free-text fields in tool results pass the context guard. A platform-wide token and spend ceiling and a four-level kill switch (tools off, chat off, model access off by SCP, knowledge-base rollback) work without a deploy, using runtime flags. Each turn writes metadata without content to the audit log.
- **Serves:** FR-33 to FR-36, SR-19, SR-20, SR-22, SR-30 to SR-39, D-03, D-23.

## ADR-27 Vector store for the knowledge base

- **Status:** Proposed, 2026-12-06. Waiting on GQ-02.
- **Options:** (a) Amazon S3 Vectors, (b) OpenSearch Serverless, (c) Aurora PostgreSQL with pgvector.
- **Decision:** (a) if S3 Vectors is offered in eu-west-2, because it costs nothing when idle and supports metadata filtering; otherwise (b). Option (c) adds a second database engine only for vectors.
- **Consequences:** the club, audience and status filter (SR-31) must be supported by whichever store is chosen; both (a) and (b) support it through Knowledge Bases metadata filtering.
- **Serves:** FR-33, SR-31, NFR-11, NFR-18.

## ADR-28 Model region

- **Status:** Accepted, 2026-12-06 (Owais, D-25).
- **Context:** all data is stored in eu-west-2 (AS-05). Claude models are not offered in eu-west-2 as in-region models, only through cross-region inference.
- **Options:** (a) Claude through the EU geographic inference profile, (b) the global inference profile, (c) move the whole stack to an EU region with in-region Claude, (d) a different model offered in eu-west-2.
- **Decision:** (a). Requests from London are routed only to EU regions and London; logs stay in the source region. Titan Text Embeddings V2 runs in eu-west-2. The global profile is denied by IAM.
- **Consequences:** data is stored in one region but model inference may run in another EU region; NFR-11 is reworded in requirements v1.5 to say so.
- **Amendment (threat model v1, 2026-12-07; D-39, SR-76):** Recorded as an accepted deviation from the baseline "no cross-region inference" (D-39): an SCP also denies Bedrock in non-EU regions, and the destination regions of the pinned profile are recorded at build and re-checked on every model change.
- **Serves:** NFR-11, SR-36, D-25, AS-05, INF-08.

## ADR-29 Organisation guardrails

- **Status:** Accepted, 2026-12-07 (Owais approved the threat model v1 hand-backs, HB-10).
- **Context:** separate accounts per profile (D-19) and a log-archive account (D-24) need controls that no single account's administrator can switch off (threats T-43, T-58).
- **Options:** (a) AWS Organizations service control policies with root controls and a break-glass role, (b) per-account IAM boundaries only, (c) no organisation-level controls.
- **Decision:** (a). SCPs deny actions outside EU regions (except global services), stopping or changing CloudTrail, GuardDuty or Config, deleting log buckets, and creating IAM users with access keys. The root user has MFA and no keys. A break-glass role exists, is alerted on use, and holds the pre-written Bedrock deny used by kill switch K3.
- **Consequences:** an attacker with administrator rights in a profile account still cannot hide their tracks or move data outside the EU; changes to SCPs are themselves alerted (DU-09).
- **Serves:** SR-76, SR-87, SR-88, D-24, D-39.

## ADR-30 Turnstile validation

- **Status:** Accepted, 2026-12-07 (Owais, D-37 and D-44).
- **Context:** rotating on-screen codes (SR-12) and offline validation (D-15) conflicted: validating rotating codes offline needed a secret on the device, and a leaked list of valid codes could be used to produce tickets (T-25).
- **Options:** (a) codes signed by MatchPass and verified with a public key on the device, (b) an offline list of valid codes, (c) online validation only.
- **Decision:** (a). Each code is a signature over ticket ID, ticket version and time window. Devices hold the public key and a revocation list of voided ticket versions, refreshed every 60 seconds; a device refuses offline validation when the list is more than 10 minutes old, marks codes used locally and syncs them on reconnect.
- **Consequences:** a leaked device payload cannot produce valid codes. A voided ticket can be used once at one gate within the offline window; Owais accepted this residual (R-08).
- **Serves:** FR-19, FR-30, FR-32, SR-12, SR-54, SR-104, D-15, D-37, D-44.

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.1 | 2026-12-07 | Threat model v1 hand-backs: ADR-02, 03, 06, 11, 13, 15, 17, 18, 20, 21, 23, 26 and 28 amended; ADR-29 (organisation guardrails) and ADR-30 (turnstile validation) added. |
| 2.0 | 2026-12-06 | ADR-10 to ADR-28 added. ADR-01, ADR-04 and ADR-05 marked superseded by ADR-23, ADR-25 and ADR-26 and kept. ADR-06 amended for D-21 and D-24; ADR-08 amended for D-19 and ADR-10. |
| 1.0 | 2026-12-06 | ADR-01 to ADR-09 accepted by Owais. |
