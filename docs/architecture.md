# Architecture diagram

> Fictional company, fake data only. Draft drawn from [design.md](design.md) and the KAN-12 checklist, using the **proposed** stack in [tech-stack.md](tech-stack.md). The draw.io version (KAN-12) replaces this when it's finished. Dashed boxes are trust boundaries (TB1 to TB5 in design.md).

```mermaid
flowchart LR
    fan([Fan])
    staff([Club and MatchPass staff])
    partner([Partner / turnstile])

    subgraph TB1["TB1: Internet → front doors (WAF, rate limits, auth)"]
        web["Fan website and app<br/>CloudFront + S3 + WAF bot control"]
        admin["Admin portal, separate address<br/>CloudFront + S3 + WAF"]
        papi["Partner API<br/>API Gateway, per-partner keys + usage plans"]
    end

    subgraph IDP["Identity"]
        fanpool["Cognito: fan pool<br/>optional MFA"]
        staffpool["Cognito: staff pool<br/>MFA required"]
    end

    subgraph TB2["TB2: Front doors → back-end API (identity, role, club re-checked)"]
        api["Back-end API on EKS<br/>RBAC deny by default<br/>club ID from session, never request"]
    end

    subgraph TB4["TB4: API ↔ chatbot (model output untrusted)"]
        bot["AI chatbot<br/>Bedrock + Guardrails + policy KB<br/>allow-listed actions, as the fan"]
    end

    subgraph TB3["TB3: API → data stores (filtered by club)"]
        db[("RDS PostgreSQL<br/>row-level security, encrypted")]
        s3[("S3 file store<br/>per-club prefixes, private, signed links")]
        msk[["MSK events"]]
    end

    subgraph OPS["Security services"]
        sm["Secrets Manager + KMS"]
        audit[("Append-only audit log")]
        mon["CloudTrail + CloudWatch alerts"]
    end

    fan -->|HTTPS| web
    staff -->|HTTPS + MFA| admin
    partner -->|HTTPS + API key| papi

    web -.->|sign in| fanpool
    admin -.->|sign in| staffpool

    web -->|JWT from fan pool| api
    admin -->|JWT from staff pool| api
    papi -->|key scoped to contracted clubs| api

    web -->|chat, fan JWT| bot
    bot -->|fan's own token only| api

    api -->|club-filtered queries| db
    api -->|per-club paths| s3
    api --> msk
    api --> audit
    api -.-> sm
    s3 -.->|"TB5: uploads untrusted"| api
    api -.-> mon
```

## Where club data is checked

- **Back-end API**: club taken from the login, never the request (KAN-19, KAN-20).
- **Database**: row-level security (KAN-21).
- **File store**: per-club folders (KAN-44).
- **Partner API**: key scoped to contracted clubs (KAN-35, KAN-37).
- **Chatbot**: no direct line to the database or file store; only route is through the back-end API as the logged-in fan (KAN-39).
