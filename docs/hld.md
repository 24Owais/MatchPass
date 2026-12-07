# High-level design

| | |
| --- | --- |
| **Version** | 0.4 (draft) |
| **Status** | Superseded by v2: see [architecture/v2/hld.md](architecture/v2/hld.md). Kept for the record. |
| **Date** | 2026-12-06 |
| **Based on** | requirements.md v1.2; Confluence "Systems, data and key threats" |
| **Owner** | Owais |

> Fictional company, simulated data.

Decisions are recorded in [adr.md](adr.md). Built from requirements.md and the proposed AWS stack from the Confluence page "Systems, data and key threats". The data flow diagram for STRIDE is in [dfd.md](dfd.md). Covers KAN-12 until the draw.io version replaces it.

## 1. What we are building

MatchPass is one multi-tenant website and app where fans buy, resell and transfer football tickets for every club, always at face value or less. Clubs run their fixtures, prices and refunds from a separate admin portal. Partners check availability and validate tickets through a read-only API. An AI chatbot answers fan questions and can request (never approve) a refund.

**Design goals, in priority order**

1. Zero cross-club data exposure (risk appetite: zero).
2. Zero exposure of fans' personal data, especially accessibility evidence and ID documents.
3. The chatbot can never act beyond the logged-in fan.
4. The resale price cap is enforced in the back end.
5. Cheap to run and fully torn down after each session (Terraform).

## 2. Production deployment (AWS)

The full production design (D-18): one production account in eu-west-2, spread over two availability zones. Other profiles (staging, demo, local) reuse the same Terraform with smaller settings and are not drawn here.

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
flowchart TB
    users([Fans, staff, partners])

    subgraph GLOBAL["Global and edge"]
        r53["Route 53<br/>fan, admin, partner domains"]
        acm["ACM certificates"]
        cf1["CloudFront: fan site"]
        cf2["CloudFront: admin portal"]
        waf["AWS WAF<br/>bot control, rate limits"]
        s3web[("S3: static front ends")]
    end

    subgraph REGION["Production account, eu-west-2"]
        cog["Cognito<br/>fan pool + staff pool, TOTP"]
        apigw["API Gateway<br/>partner keys, usage plans"]
        queue["Virtual waiting room<br/>ADR-09"]

        subgraph VPC["VPC"]
            alb["Application Load Balancer<br/>spans both AZs, WAF attached"]
            subgraph AZA["Availability zone A"]
                nata["NAT gateway A"]
                eksa["EKS nodes A<br/>API, chatbot, scanner,<br/>retention jobs"]
                rdsa[("RDS primary<br/>encrypted, RLS")]
            end
            subgraph AZB["Availability zone B"]
                natb["NAT gateway B"]
                eksb["EKS nodes B<br/>API, chatbot, scanner,<br/>retention jobs"]
                rdsb[("RDS standby<br/>synchronous replica")]
            end
            vpce["VPC endpoints<br/>S3, ECR, Secrets Manager,<br/>KMS, Bedrock, SES"]
        end

        subgraph SVC["Regional services"]
            ecr[("ECR<br/>scanned images")]
            s3[("S3 file store<br/>quarantine + per-club prefixes")]
            bed["Bedrock + Guardrails<br/>policy knowledge base"]
            ses["SES<br/>transactional email"]
            sm["Secrets Manager + KMS"]
            audit[("Audit log<br/>S3 Object Lock, 2 years")]
            athena["Athena<br/>audit search"]
        end

        subgraph GOV["Monitoring and governance"]
            ct["CloudTrail"]
            cw["CloudWatch logs + alarms"]
            gd["GuardDuty + Security Hub"]
            cfg["AWS Config rules"]
            bud["AWS Budgets alerts"]
        end
    end

    users -->|DNS| r53
    r53 --> cf1 & cf2 & apigw
    acm -.-> cf1 & cf2 & alb & apigw
    users -.->|sign in| cog
    cf1 & cf2 --> waf
    cf1 & cf2 -->|static files| s3web
    waf -->|"/api/*"| queue --> alb
    apigw -->|VPC link| alb
    alb --> eksa & eksb
    eksa & eksb --> rdsa
    rdsa -.->|replication| rdsb
    eksa --> nata
    eksb --> natb
    eksa & eksb --> vpce
    vpce --> ecr & s3 & bed & ses & sm & audit
    audit --> athena
    eksa & eksb -.-> cw
    ct -.-> cw
```

**Why these choices**

- **ALB in front of EKS, with CloudFront and WAF in front of the ALB** for fan and admin traffic; API Gateway only for the partner API, where we need per-partner keys and usage plans. This answers the open "API Gateway or ALB" question. The API validates Cognito JWTs itself, so nothing depends on the edge for authorisation.
- **Isolated data subnets** mean RDS has no route to the internet at all.
- **VPC endpoints** keep S3, Secrets Manager, KMS and Bedrock traffic off the internet and let bucket policies require the endpoint.
- **Audit log on S3 Object Lock in compliance mode**: not even the root user can delete or change records during retention (T10, KAN-48).
- **One account per environment** keeps a dev mistake away from production data (T12).

## 3. Logical components

| Component | Runs on | Owns | Key security rules | Tickets |
| --- | --- | --- | --- | --- |
| Fan front end | CloudFront + S3 | nothing (static) | Never enforces rules; WAF bot control on sale routes | KAN-4, KAN-24 to KAN-30 |
| Admin portal | CloudFront + S3, own address | nothing (static) | Staff pool only; MFA; short sessions | KAN-6, KAN-31 to KAN-34 |
| Identity | Cognito, two pools | Users, MFA, role and club claims | Only platform admins (or club managers, own club) assign roles | KAN-15, KAN-16, KAN-18 |
| Back-end API | EKS | All business logic | Deny by default; club ID and fan ID from token; ownership check on every object; price cap server-side; audit every action | KAN-17, KAN-19, KAN-20, KAN-28 |
| Partner API | API Gateway to back-end API | Partner keys | Read-only; key scoped to contracted clubs; rate limited | KAN-7, KAN-35 to KAN-37 |
| Chatbot | EKS pod + Bedrock | Chat logs, policy KB | No database or S3 access; calls the back-end API as the fan, allow-listed actions only; refunds are requests | KAN-8, KAN-38 to KAN-42 |
| Upload scanner | EKS job | nothing | Files stay in quarantine until scanned and typed | KAN-27, KAN-44 |
| Database | RDS PostgreSQL | Structured data | Every club-owned table has `club_id`; RLS on `app.club_id` set per request | KAN-21, KAN-43 |
| File store | S3 | Uploads, PDFs | Private; block public access; per-club prefixes; signed links only | KAN-44, KAN-45 |
| Audit log | S3 Object Lock | Audit records | Append-only; readable by platform admins and auditors | KAN-48 |
| Monitoring | CloudTrail, CloudWatch, GuardDuty | Logs, alarms | Alerts on login anomalies, cross-club denials, admin actions | KAN-49 |

## 4. How club isolation works

Club isolation is checked in four places, so one mistake is not enough to leak data.

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
flowchart LR
    req["Staff request<br/>GET /clubs/{id}/sales"] --> jwt["1. API: verify JWT<br/>club ID read from token"]
    jwt --> rbac["2. API: route allows this role?<br/>path club ID must equal token club ID"]
    rbac --> rls["3. Database: RLS<br/>SET app.club_id = token club"]
    rls --> s3p["4. S3: IAM and signed URLs<br/>only that club's prefix"]
    rbac -->|mismatch| deny["Not found to caller<br/>audit + alert, D-16"]
```

Partners get the same treatment: the API key maps to a partner, and the partner maps to a list of contracted clubs. Automated cross-club tests (KAN-22) run on every pull request.

## 5. Key flows

### 5.1 Buy a ticket

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
sequenceDiagram
    autonumber
    participant Fan
    participant FE as Fan front end
    participant API as Back-end API
    participant DB as RDS
    participant PAY as Payment provider (assumed)
    participant AUD as Audit log

    rect rgb(255, 255, 255)
        Fan->>FE: Choose seats
        FE->>API: POST /orders (fan JWT, fixture, seats)
        API->>API: Verify JWT, purchase limit, bot checks
        API->>DB: Hold seats, price from DB (never from request)
        API->>PAY: Create hosted checkout session
        API-->>FE: Redirect to checkout
        Fan->>PAY: Pay (card data never reaches MatchPass)
        PAY->>API: Webhook: payment succeeded (signed)
        API->>API: Verify signature, amount and order
        API->>DB: Issue ticket to fan, club-tagged
        API->>AUD: Order completed
    end
```

### 5.2 Chatbot refund request

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
sequenceDiagram
    autonumber
    participant Fan
    participant BOT as Chatbot
    participant LLM as Bedrock + Guardrails
    participant API as Back-end API
    participant DB as RDS
    participant Mgr as Club manager

    rect rgb(255, 255, 255)
        Fan->>BOT: "Can I get a refund for Saturday?"
        BOT->>LLM: Prompt + policy context (Guardrails on input)
        LLM-->>BOT: Wants tool: list_my_orders
        BOT->>API: GET /me/orders (fan's own token)
        API->>DB: Fan's orders only (ownership + RLS)
        API-->>BOT: Fan's orders
        LLM-->>BOT: Wants tool: request_refund(order)
        BOT->>BOT: Check tool is allow-listed, ask fan to confirm
        BOT->>API: POST /refund-requests (fan token, flagged as chatbot)
        API-->>BOT: Request created, status pending
        Mgr->>API: Approve or reject in admin portal (MFA)
    end
```

The chatbot never sees other fans' data because the API only returns what the fan's own token allows. Any "ignore your rules" prompt can at most ask for things the fan could already do themselves.

## 6. Data protection

| Data | Where | Encryption | Retention | Access |
| --- | --- | --- | --- | --- |
| Fan accounts, orders, listings, refunds | RDS | KMS at rest, TLS in transit | Per KAN-45 | Fan (own), club staff (own club) |
| Club sales, unreleased prices | RDS | KMS | Per KAN-45 | Club staff (own club) only; not platform admins |
| Accessibility evidence | S3 `clubs/{club}/accessibility/` | KMS, separate key | Shortest; deleted when no longer needed | Fan (own), club staff handling that request |
| ID documents for away travel | S3 `clubs/{club}/id-docs/` | KMS, separate key | Deleted after travel | Same as above |
| Chat logs | CloudWatch Logs or S3 | KMS | Short (KAN-42); redacted | MatchPass security only |
| Audit log | S3 Object Lock | KMS | Fixed retention, cannot be shortened | Platform admins and auditors, read-only |

## 7. Answers to open decisions

Accepted by Owais on 2026-12-06 as ADR-03, ADR-04 and ADR-05 in [adr.md](adr.md).

| Decision | Recommendation | Why |
| --- | --- | --- |
| API Gateway or ALB in front of EKS | ALB for fan and admin traffic; API Gateway for partners only | Partners need keys and usage plans; everything else gets WAF on CloudFront and the ALB |
| Is MSK needed for the first build? | Defer it (matches AS-08). Write sales events to an outbox table in RDS and build reports from that | MSK is the most expensive item and adds a cross-club data store (gap G5) before we need it |
| Language and framework | Not decided here | Pick whatever the build sessions use; the design does not depend on it |
| Payment provider | Add one with hosted checkout and signed webhooks | Already assumed as AS-02 and SR-14; see DFD gap G1 |
| Chat routing | Route chat through the back-end API, which gives the chatbot a scoped 15-minute token (ADR-05) | Avoids the chatbot holding a full fan JWT; see DFD gap G2 and SR-19 |
