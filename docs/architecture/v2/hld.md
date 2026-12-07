# High-level design (v2)

| | |
| --- | --- |
| **Version** | 2.2 (draft) |
| **Status** | Draft for review. Supersedes [docs/hld.md](../../hld.md) v0.4. |
| **Date** | 2026-12-06 |
| **Based on** | [requirements.md](../../requirements/requirements.md) v1.5; decisions in [adr.md](adr.md) |
| **Owner** | Owais |

> Fictional company, simulated data. Designed for production, deployed on demand for demonstration. The production profile is designed and documented but not run.

## Contents

1. [What MatchPass is](#1-what-matchpass-is)
2. [Runtime view](#2-runtime-view)
3. [Component catalogue](#3-component-catalogue)
4. [Club isolation](#4-club-isolation)
5. [Key flows](#5-key-flows)
6. [Deployment profiles](#6-deployment-profiles)
7. [Recovery](#7-recovery)

## 1. What MatchPass is

One multi-club website where fans buy, resell and transfer football tickets at face value or less. Clubs run fixtures, prices and refunds from a separate admin portal. Partners check availability and validate tickets through a read-only API. An AI chatbot answers fan questions, reads the fan's own orders and drafts refund requests that the fan submits.

**Design goals, in priority order**

1. No club can see or change another club's data (D-01, NFR-01).
2. No exposure of fans' personal data, above all accessibility evidence and ID documents (D-02).
3. The chatbot can never act beyond the signed-in fan, and holds no write tool (D-03, D-23).
4. The resale price cap is enforced in the back end (D-04).
5. One architecture in every profile; security identical everywhere (D-18, SR-29).

## 2. Runtime view

![HLD runtime view](diagrams/05-hld-runtime.png)

Production profile, eu-west-2, two availability zones. Editable source: [05-hld-runtime.drawio](diagrams/05-hld-runtime.drawio).

The same view simplified, as Mermaid (used in the repository README):

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':40,'rankSpacing':60,'curve':'basis'},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#868e96','fontFamily':'Arial, sans-serif','fontSize':'14px'}}}%%
flowchart LR
    users([Fans, staff, partners])

    subgraph EDGE["Edge (global)"]
        r53["Route 53"]
        cf["CloudFront<br/>fan site, admin portal"]
        waf["AWS WAF<br/>bot control"]
        wr["Virtual waiting room"]
        s3w[("S3 static<br/>front ends")]
        cog["Cognito<br/>fan and staff pools"]
    end

    subgraph ACCT["Production account, eu-west-2"]
        apigw["API Gateway<br/>partner keys"]
        subgraph TB1["TB1 public subnets"]
            alb["Application<br/>Load Balancer"]
            nat["NAT gateways"]
        end
        subgraph TB2["TB2 private subnets: EKS"]
            api["Back-end API<br/>and live updates"]
            wrk["Outbox relay<br/>and workers"]
            lam["Lambda: file mover,<br/>email sender"]
            subgraph TB4["TB4 AI zone"]
                chat["Chat service<br/>tool gate, guards"]
            end
        end
        subgraph TB3["TB3 isolated subnets"]
            rds[("RDS PostgreSQL<br/>Multi-AZ, RLS")]
        end
        vpce["VPC endpoints"]
        subgraph REG["Regional services"]
            s3f[("S3 files<br/>and quarantine")]
            sqs[("SQS and<br/>dead-letter queues")]
            sec["KMS, Secrets Manager,<br/>GuardDuty, CloudWatch"]
            grd["Bedrock Guardrails"]
            kb[("Knowledge base<br/>and vector store")]
        end
    end

    subgraph TB6["TB6 AI model service"]
        bed["Bedrock Claude<br/>EU inference profile"]
    end

    subgraph TB7["TB7 log-archive account"]
        aud[("Audit log<br/>S3 Object Lock")]
        ct["CloudTrail"]
    end

    users --> r53 --> cf --> waf --> wr --> alb
    cf --> s3w
    users -. sign in .-> cog
    users -- partner API --> apigw --> alb
    alb --> api
    api --> chat
    api -- SQL, RLS --> rds
    wrk --> rds
    api --> vpce
    wrk --> vpce
    lam --> vpce
    chat --> vpce
    vpce --> s3f
    vpce --> sqs
    vpce --> sec
    vpce --> grd
    vpce --> kb
    vpce -- PrivateLink --> bed
    api -- write only --> aud
    ct --> aud
    api --> nat

    classDef svc fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef store fill:#ffffff,stroke:#343a40,color:#212529
    class r53,cf,waf,wr,cog,apigw,alb,nat,api,wrk,lam,chat,vpce,sec,grd,bed,ct svc
    class s3w,rds,s3f,sqs,kb,aud store
    style users fill:#f1f3f5,stroke:#343a40,color:#212529
    style EDGE fill:#f8f9fa,stroke:#868e96,color:#212529
    style ACCT fill:#f8f9fa,stroke:#868e96,color:#212529
    style REG fill:#ffffff,stroke:#868e96,color:#212529
    style TB1 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style TB2 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style TB3 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style TB4 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style TB6 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style TB7 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
```

| Tier or zone | What runs there | Why |
| --- | --- | --- |
| Edge (global) | Route 53, CloudFront for the fan site and admin portal, AWS WAF, virtual waiting room, S3 static front ends | Absorb load and bots before they reach the account (ADR-03, ADR-07, ADR-09) |
| Public subnets (TB1) | Application Load Balancer, NAT gateways (one per AZ) | Only load balancers and NAT have public addresses |
| Private subnets (TB2) | EKS cluster: back-end API with live updates (SSE), chat service, outbox relay and workers, retention jobs; Lambda functions attached to the VPC | Workloads have no inbound route from the internet (ADR-13, ADR-23) |
| Isolated subnets (TB3) | RDS PostgreSQL primary and synchronous standby | No route to the internet at all (ADR-02) |
| AI zone (TB4) | Chat service with its tool gate and guards (in EKS); Bedrock Guardrails, knowledge base, vector store and KB source bucket (managed) | Model output, retrieved text and tool requests are untrusted (ADR-26) |
| AI model service (TB6) | Claude through the EU inference profile; Titan embeddings in eu-west-2 | AWS-managed; prompts leave the account but stay in the EU (D-25, ADR-28) |
| Regional services | S3 file store and quarantine, SQS and dead-letter queues, Secrets Manager, KMS, GuardDuty Malware Protection, ECR, SES, CloudWatch, Config | Reached through VPC endpoints, never over the internet (ADR-13) |
| Log-archive account (TB7) | Audit log on S3 Object Lock (compliance mode), CloudTrail organisation trail, Athena | Production writes audit records but cannot change or delete them (D-24, ADR-06) |

## 3. Component catalogue

| Component | Runs on | Owns | Key security rules | Decision | Requirements |
| --- | --- | --- | --- | --- | --- |
| Fan front end | S3 and CloudFront | Nothing (static) | Never enforces rules; WAF bot control on sale routes | ADR-07 | FR-10, FR-11, FR-14, FR-21, NFR-04, NFR-14, NFR-15, NFR-23 |
| Admin portal | S3 and CloudFront, own domain | Nothing (static) | Staff pool only; MFA; short sessions; never linked from the fan site | ADR-07 | FR-23 to FR-28, SR-07 |
| Virtual waiting room | Edge, in front of checkout | Signed queue tokens | Checkout refuses requests without a valid token | ADR-09 | FR-21, NFR-06, SR-13 |
| Identity | Cognito: fan pool and staff pool | Users, MFA, role and club claims | TOTP for club staff; passkeys or security keys for platform admins and content publishers; role and club claims set only from the database; each API accepts only its own pools' issuers; no self sign-up for staff; nobody assigns their own role | ADR-11 | FR-01 to FR-06, SR-05 to SR-08, SR-27, SR-40, SR-41, SR-45, SR-91, SR-101, SR-102, D-07, D-17, D-43 |
| Back-end API | EKS | All business logic | Deny by default; club and fan from the token; ownership check; price from the database; audit every action | ADR-20, ADR-23 | FR-04, FR-07 to FR-32, FR-37, SR-01 to SR-04, SR-09 to SR-11, SR-14, SR-28 |
| Live updates | EKS, inside the back-end API (server-sent events) | Open streams only | Stream bound to the fan's session; one-way; plain text only | ADR-24 | FR-21, FR-33, SR-33 |
| Partner API | API Gateway, VPC link to the back-end API | Partner keys, usage plans | Read-only; contracted clubs only; no personal data; enumeration alarms; partner identity only on its own listener; availability in bands; offline checks with a public key and revocation list | ADR-03, ADR-30 | FR-29 to FR-32, NFR-05, SR-16 to SR-18, SR-46, SR-54, SR-100, SR-104 |
| Chat service | EKS (own namespace and IAM role) | Chat sessions, redacted transcripts | Scoped token bound to the chat session; five read-only tools; Guardrails on input, retrieved text, tool results and output; fails closed; no memory across sessions; platform-wide ceiling and kill switch K1 to K4 (runtime flags in AWS AppConfig); per-turn audit metadata | ADR-12, ADR-26 | FR-33 to FR-36, NFR-22, SR-19 to SR-22, SR-30 to SR-39, SR-62 to SR-69, SR-74, D-03, D-22, D-23, D-32 |
| Guardrails | Bedrock Guardrails, eu-west-2 | Guardrail policy (version-pinned) | Prompt-attack filter high; denied topics; PII filter; contextual grounding on answers | ADR-12 | SR-21, SR-32 |
| Knowledge base | Bedrock Knowledge Bases with a vector store, eu-west-2 | Policy chunks and embeddings | Club, audience and status metadata; filter built server-side | ADR-27 | FR-33, SR-31, SR-36 |
| Model service | Bedrock: Claude (EU inference profile), Titan embeddings (eu-west-2) | Nothing stored by MatchPass | Allow-listed, pinned model IDs; invocation logging off | ADR-28 | NFR-11, SR-34, SR-36, SR-37, D-25 |
| Outbox relay and workers | EKS | Nothing; moves events | Reads the outbox under RLS; queue messages carry IDs only | ADR-22, ADR-25 | FR-19, FR-26, FR-27, FR-40, NFR-24 |
| Queues | SQS with dead-letter queues | Messages in flight | Encrypted with KMS; queue policies per consumer; dead-letter alarms | ADR-22 | FR-27, FR-40 |
| Email sender | Lambda | Nothing | Reads email jobs from SQS; one recipient per email | ADR-14, ADR-21 | FR-40, SR-26 |
| Upload scanning and file mover | GuardDuty Malware Protection for S3 and a Lambda file mover | Nothing | Files never opened in the cluster; only clean files leave quarantine | ADR-16, ADR-21 | FR-15, FR-16, SR-15 |
| Retention jobs | EKS scheduled jobs | Nothing | Delete on schedule and audit each deletion | ADR-20 | FR-39, NFR-12 |
| Database | RDS PostgreSQL, Multi-AZ in production | Structured data and the outbox | `club_id` and RLS on every club-owned table; TLS required; no public access | ADR-02 | FR-07, FR-08, NFR-01, NFR-07, NFR-13, SR-03, SR-23 |
| File store | S3, private | Uploads, seating plans | Block public access; per-club prefixes; signed links only; endpoint required | ADR-07, ADR-13 | FR-15, FR-16, SR-15 |
| Audit log | S3 Object Lock in the log-archive account | Audit records | Compliance mode; write-only role from production; unique keys with conditional writes; hash chain; IDs only; listed actions fail closed; Athena for search | ADR-06 | FR-37, FR-38, NFR-09, NFR-10, D-09, D-21, D-24 |
| Keys and secrets | KMS, Secrets Manager | Keys, credentials, webhook secret | Customer-managed keys; rotation; least privilege per secret | ADR-15 | SR-23 |
| Network | VPC, three subnet tiers, NAT, VPC endpoints | Routes | Isolated data tier; endpoints for every AWS service used | ADR-13 | SR-23, NFR-02 |
| DNS, certificates and email domain | Route 53, ACM, SES | Three domains, sending domain | TLS everywhere; DNSSEC on the public zone; SPF, DKIM and DMARC at enforcement | ADR-14 | FR-23, FR-40, SR-26 |
| Monitoring | CloudWatch, CloudTrail, GuardDuty, Security Hub, Config | Logs, metrics, alarms | Alerts within 5 minutes on the SR-24 events | ADR-17 | NFR-17, SR-24 |
| Build and delivery | ECR, CI pipeline | Images, pipeline | Five scanner types block merges; OIDC only; read-only plan role on pull requests; images signed with an SBOM and verified at admission; protected main | ADR-18, ADR-23 | SR-25, SR-80 to SR-83, SR-99 |
| Cost and tags | AWS Budgets, default tags | Budgets | Tags on every resource; demo budget with alerts | ADR-19 | NFR-18, NFR-25, AS-08 |
| Infrastructure as code | Terraform, state per profile account | State | Same modules in every profile; tfvars allow-list | ADR-08, ADR-10 | NFR-20, SR-29, D-18, D-19 |
| Payment provider (external) | Hosted checkout in test mode | Card data | Card data never reaches MatchPass; signed webhooks | ADR-20 | FR-11, FR-27, SR-14, D-14 |
| Chat history store (D6) | S3 bucket in the AI zone, eu-west-2 | Redacted transcripts | Customer-managed KMS key for personal data; only the chat service writes and only the security role reads; lifecycle expiry at 30 days with expiry events audited; a transcript the fan shares on handoff is copied into the support case, never read from D6 by the back-end API | ADR-26 | SR-22, SR-72, SR-73, D-27, D-35 |
| Kill switch flags | AWS AppConfig feature flags | K1 tools off, K2 chat off | Read by the back-end API and chat service; change audited; no deploy needed; K3 is an SCP held by the break-glass role, K4 a rollback script | ADR-26, ADR-29 | SR-69, SR-95 |
| Organisation guardrails | AWS Organizations | SCPs, break-glass role | Deny non-EU regions, logging changes and IAM users with keys; root MFA; break-glass alerted | ADR-29 | SR-76, SR-87, SR-88 |
| Ticket and chat-token signing keys | KMS asymmetric keys | Signing keys | Ticket codes verified with the public key on turnstiles; chat tokens bound to fan and session; rotation drill | ADR-15, ADR-30 | SR-54, SR-63, SR-96 |

## 4. Club isolation

![Club isolation](diagrams/06-club-isolation.png)

Club isolation is checked in four independent places, so one mistake is not enough to leak data: the API reads the club from the verified token, the route check compares any club in the path with the token, RLS filters every query on `app.club_id`, and S3 access is limited to the club's prefix through IAM and signed URLs. A mismatch returns not-found to the caller and raises an audit record and an alert (D-16, SR-02). The chatbot gets the same treatment because its tools call the same API with a token for the same fan (SR-30). Partners map to a list of contracted clubs (SR-16). The cross-club test suite runs on every pull request and blocks the merge on failure (NFR-01). Jobs that must work across clubs (outbox relay, webhook receiver, retention, reports, multi-club partner calls) have their own database roles with no `BYPASSRLS`: they call audited functions that return IDs only, then read under the club's RLS context (D-33, SR-42), as the lower row of the diagram shows.

## 5. Key flows

### 5.1 Cross-club request refused

![Cross-club request refused](diagrams/08-seq-cross-club-refused.png)

### 5.2 Chatbot refuses an injection

![Chatbot refuses an injection](diagrams/09-seq-chatbot-refusal.png)

A fan's message, or text hidden in a retrieved document, asks the chatbot to act outside the fan's rights. The input or context guard blocks it, or the tool gate refuses a call that is not on the allow-list. The fan sees a fixed refusal and the option to talk to a person; no model text is shown; the attempt is audit-logged and counted toward the unusual-chatbot-behaviour alert (SR-24, SR-32, FR-36).

### 5.3 Buying a ticket

![Buying a ticket](diagrams/10-seq-buy-ticket.png)

The waiting room admits the fan, checkout holds seats with a row lock and prices from the database, the hosted checkout takes the card, and the signed webhook issues the tickets. The order email leaves through the outbox, SQS and the Lambda email sender (ADR-21, ADR-22).

## 6. Deployment profiles

![Deployment profiles](diagrams/07-deployment-profiles.png)

All four profiles (D-18) use the same application code and Terraform modules. Each profile has its own AWS account and state backend (D-19). Only keys on the tfvars allow-list may differ (SR-29), and CI rejects any other key.

### Production and demo, setting by setting

| Setting | Production | Demo | Why demo differs | Risk accepted in demo |
| --- | --- | --- | --- | --- |
| Availability zones | 2 | 1 | Halves NAT, node and load-balancer cost for a short demo | An AZ outage during a demo stops it; the recorded walkthrough is the fallback (NFR-26) |
| RDS | Multi-AZ, db.r6g.large class | Single-AZ, smallest burstable class | Cost; no standby needed for a demo | No failover; a fault ends the demo |
| RDS automated backups | 35 days, point-in-time recovery | 1 day | Nothing in demo is worth restoring; data is seeded fake data | Demo data lost on fault; reseeded by script |
| RDS deletion protection | On | Off | `terraform destroy` must remove everything in one command (NFR-20) | Accidental deletion of demo data, which is fake |
| EKS node groups | At least 3 nodes per group across 2 AZs, autoscaling for sale openings | 2 small nodes, no scale-out | Cost | Cannot show a high-demand sale at real load |
| NAT gateways | One per AZ | One | Cost | Single point of failure for outbound traffic |
| Audit log Object Lock retention | 2 years | 1 day | Compliance mode cannot be shortened, so the demo bucket must expire quickly for teardown (D-21) | Demo audit records are not kept; they describe fake data |
| KMS key deletion window | 30 days | 7 days (the minimum) | Teardown leaves fewer pending keys | Shorter time to cancel an accidental key deletion |
| Secrets Manager recovery window | 30 days | 7 days | Same as above | Shorter time to recover a deleted secret |
| CloudWatch log retention | 90 days | 3 days | Cost and teardown | Little history to debug a past demo |
| Bedrock chat limits (SR-35) | Production limits | Lower limits and a lower spend alarm | Protects the £25 demo budget | Fewer chats per demo |
| Budget alerts | Monthly estimate | £25 monthly budget with alerts (AS-08) | Cost control | None |
| Resource tags | Project, Profile, Owner, ManagedBy, DataClass | Same plus ExpiresAt | Leftovers check after teardown (NFR-25) | None |

### Identical in both (SR-29)

| Control | Production and demo |
| --- | --- |
| Authentication and MFA | Same Cognito modules; TOTP mandatory for staff |
| Authorisation | Same roles and permissions matrix; deny by default |
| Club isolation | API checks and RLS, same migrations |
| Encryption | KMS at rest, TLS in transit, same key policies |
| Audit logging | Object Lock in compliance mode, separate log-archive account (only the retention period differs) |
| WAF and bot control | Same rule sets |
| Guardrails | Same pinned guardrail version and filters |
| Model access | Same allow-listed model IDs and EU inference profile |
| Least privilege | Same IAM roles and policies |
| Secrets handling | Secrets Manager; nothing in tfvars or code |

**Showcase** is the static front end with a recorded walkthrough, always on, with no back end. **Local** runs on a laptop with the same migrations and RLS and signs in against the small always-on Cognito pool (D-20).

### Cost

Production cost is estimated per month and never spent (AS-08). The estimate is still to be produced with the AWS Pricing Calculator for eu-west-2 and is listed in [gaps-and-questions.md](gaps-and-questions.md) (GQ-07).

## 7. Recovery

NFR-13 sets RPO 15 minutes and RTO 4 hours for production. RDS point-in-time recovery (5-minute log shipping) and S3 versioning on the file store meet the RPO. The RTO depends on rebuilding the stack from Terraform into the same account and restoring the database; the restore drill each quarter is the test. The backup and restore flow is not drawn yet (GQ-08).

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.2 | 2026-12-07 | Threat model v1 hand-backs: identity, partner API, chat service, audit log and delivery rows updated; chat history store, kill switch flags, organisation guardrails and signing keys added; club isolation system paths described. |
| 2.1 | 2026-12-07 | Simplified Mermaid version of the runtime view added. |
| 2.0 | 2026-12-06 | New in architecture v2: runtime view with three subnet tiers, AI zone, VPC endpoints and the log-archive account; component catalogue with decisions and requirement IDs; Lambda, SQS and live updates added; deployment profiles table, production against demo, setting by setting. |
