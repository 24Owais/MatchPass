# Data flow diagram (Level 1)

> Fictional company, fake data only. Input for the STRIDE session (KAN-13). Drawn from [requirements.md](requirements/requirements.md): roles in [Appendix A](requirements/requirements.md#appendix-a-roles-and-access), data in [Appendix B](requirements/requirements.md#appendix-b-data-inventory) and threats T1 to T12 in [Appendix C](requirements/requirements.md#appendix-c-key-threats-t1-to-t12). See [hld.md](hld.md) for the high-level design.

**How to read it.** Rounded boxes are external entities, rectangles are processes, cylinders are data stores. Each shaded zone is a trust level, so every arrow that leaves a zone crosses a trust boundary (TB1 to TB5, defined below). Every flow is numbered (F1, F2, ...) and listed in the table below with what it carries, the boundary it crosses and how it is authenticated. Items marked **(assumed)** rest on open assumptions in requirements.md: the payment provider is AS-02 / INF-07 and the upload scanner is INF-05.

## Trust boundaries

1. **TB1 Internet → front doors** (fan site, admin portal, partner API): untrusted traffic; WAF, rate limits, authentication.
2. **TB2 Front doors → back-end API**: every request re-checked for identity, role and club. The front end is never trusted to enforce rules.
3. **TB3 Back-end API → data stores**: queries always filtered by club; the database enforces it too.
4. **TB4 Back-end API ↔ chatbot**: everything the model says or asks for is untrusted; it can only call allow-listed actions, as the logged-in fan.
5. **TB5 Uploaded documents → scanner, chatbot, staff**: uploads are untrusted content and may contain hidden instructions.

```mermaid
flowchart LR
    %% ---------- Untrusted: internet ----------
    subgraph Z0["Untrusted: internet"]
        fan([E1 Fan])
        staff([E2 Club and MatchPass staff])
        partner([E3 Partner / turnstile])
        pay([E4 Payment provider<br/>assumed])
    end

    %% ---------- TB1: edge ----------
    subgraph Z1["TB1 edge: WAF, TLS, rate limits"]
        p1["P1 Fan front end<br/>CloudFront + WAF bot control"]
        p2["P2 Admin portal<br/>CloudFront + WAF, own address"]
        p3["P3 Partner API<br/>API Gateway, keys + usage plans"]
        p4a["P4a Cognito fan pool"]
        p4b["P4b Cognito staff pool, MFA"]
    end

    %% ---------- TB2: application ----------
    subgraph Z2["TB2 app: identity, role and club re-checked"]
        p5["P5 Back-end API on EKS<br/>RBAC deny by default<br/>club ID from token only"]
        p7["P7 Upload scanner<br/>assumed"]
    end

    %% ---------- TB4: chatbot sandbox ----------
    subgraph Z4["TB4 chatbot: model output untrusted"]
        p6["P6 Chatbot orchestrator<br/>allow-listed actions, as the fan"]
        p6m["P6m Bedrock model + Guardrails"]
        d7[("D7 Policy knowledge base")]
        d6[("D6 Chat logs, short retention")]
    end

    %% ---------- TB3: data ----------
    subgraph Z3["TB3 data: club-filtered, encrypted"]
        d1[("D1 RDS PostgreSQL<br/>row-level security")]
        subgraph Z5["TB5 untrusted content"]
            d2q[("D2q S3 upload quarantine")]
        end
        d2[("D2 S3 file store<br/>per-club prefixes")]
        d3[["D3 MSK events"]]
        d4[("D4 Append-only audit log")]
        d5[("D5 Secrets Manager + KMS")]
    end

    fan -->|"F1 HTTPS: browse, buy, resell"| p1
    fan -->|"F2 password, MFA → fan JWT"| p4a
    staff -->|"F3 HTTPS"| p2
    staff -->|"F4 password + MFA → staff JWT"| p4b
    partner -->|"F5 HTTPS + API key"| p3

    p1 -->|"F6 requests + fan JWT"| p5
    p2 -->|"F7 requests + staff JWT"| p5
    p3 -->|"F8 read-only calls + partner ID"| p5

    p1 -->|"F9 chat message + fan JWT"| p6
    p6 <-->|"F10 prompt / reply"| p6m
    p6 -->|"F11 read policies"| d7
    p6 -->|"F12 write transcript"| d6
    p6 -->|"F13 allow-listed calls, fan's token"| p5

    p5 <-->|"F14 club-filtered SQL"| d1
    p5 <-->|"F15 per-club paths, signed URLs"| d2
    fan -->|"F16 upload via signed URL"| d2q
    d2q -->|"F17 file to scan"| p7
    p7 -->|"F18 clean file, club prefix"| d2
    d2 -->|"F19 signed download link"| staff
    p5 -->|"F20 sales and resale events"| d3
    p5 -->|"F21 who, what, club, result"| d4
    p5 -.->|"F22 fetch creds and keys"| d5
    p5 <-->|"F23 checkout session / signed webhook"| pay

    classDef ext fill:#fff4e6,stroke:#d9480f,color:#000
    classDef proc fill:#e7f5ff,stroke:#1971c2,color:#000
    classDef store fill:#ebfbee,stroke:#2f9e44,color:#000
    class fan,staff,partner,pay ext
    class p1,p2,p3,p4a,p4b,p5,p6,p6m,p7 proc
    class d1,d2,d2q,d3,d4,d5,d6,d7 store
    style Z0 fill:#fff5f5,stroke:#e03131,stroke-dasharray: 5 5
    style Z1 fill:#fff9db,stroke:#f08c00,stroke-dasharray: 5 5
    style Z2 fill:#f3f0ff,stroke:#7048e8,stroke-dasharray: 5 5
    style Z4 fill:#fff0f6,stroke:#c2255c,stroke-dasharray: 5 5
    style Z3 fill:#f4fce3,stroke:#5c940d,stroke-dasharray: 5 5
    style Z5 fill:#ffe3e3,stroke:#c92a2a,stroke-dasharray: 3 3
```

## Data flows

| Flow | From → To | Data | Boundary | Authenticated by | Threats |
| --- | --- | --- | --- | --- | --- |
| F1 | Fan → P1 | Page requests, orders, resale listings | TB1 | TLS; WAF bot control and rate limits | T5 |
| F2 | Fan → P4a | Email, password, optional MFA; returns fan JWT | TB1 | Cognito; breached-password checks | T6 |
| F3 | Staff → P2 | Admin portal requests | TB1 | TLS; WAF; separate address | T7 |
| F4 | Staff → P4b | Password + required MFA; returns staff JWT with role and club | TB1 | Cognito, MFA required | T7 |
| F5 | Partner → P3 | Availability and ticket validation requests | TB1 | Per-partner API key, usage plan | T8 |
| F6 | P1 → P5 | All fan API calls | TB2 | Fan JWT verified on every request; fan ID from token | T1, T2, T9 |
| F7 | P2 → P5 | All staff API calls | TB2 | Staff JWT verified; role and club ID from token, never the request | T1, T7 |
| F8 | P3 → P5 | Read-only partner calls | TB2 | Partner ID mapped from key; scoped to contracted clubs | T1, T8 |
| F9 | P1 → P6 | Fan's chat message | TB2 → TB4 | Fan JWT | T3 |
| F10 | P6 ↔ P6m | Prompt, policy context, model reply | TB4 | IAM role; Guardrails on input and output | T3, T4 |
| F11 | P6 → D7 | Policy documents (no personal data) | TB4 | IAM role, read-only | T4 |
| F12 | P6 → D6 | Chat transcript, no secrets or payment data | TB4 | IAM role, write-only | Gap G4 |
| F13 | P6 → P5 | Allow-listed actions: read own orders, request refund | TB4 → TB2 | The fan's own JWT, nothing more | T3 |
| F14 | P5 ↔ D1 | Fans, orders, tickets, listings, refunds, fixtures, sales | TB3 | DB creds from D5; RLS keyed to session club ID | T1, T2 |
| F15 | P5 ↔ D2 | Documents; short-lived signed URLs | TB3 | IAM role limited to the club prefix | T1, T12 |
| F16 | Fan → D2q | Accessibility evidence, ID documents | TB1 → TB5 | Signed upload URL issued by P5, one object, short expiry | T4, Gap G3 |
| F17 | D2q → P7 | Uploaded file | TB5 | IAM role | T4 |
| F18 | P7 → D2 | Clean file moved to club prefix | TB5 → TB3 | IAM role | T4 |
| F19 | D2 → Staff | Document download | TB3 → TB1 | Signed URL issued after role and club check | T1, T4 |
| F20 | P5 → D3 | Sales and resale events, tagged with club ID | TB3 | IAM / SASL | Gap G5 |
| F21 | P5 → D4 | Audit records | TB3 | Write-only role; nobody can update or delete | T10 |
| F22 | P5 → D5 | Database creds, signing keys | TB3 | IAM role per service | T11 |
| F23 | P5 ↔ E4 | Checkout session out; payment result webhook in | TB1 | Provider API key from D5; webhook signature check | Gap G1 |

## STRIDE checklist per element

Use this as the session worksheet. Letters show which STRIDE categories normally apply to that kind of element.

| Element | Type | STRIDE | Existing threats | Notes |
| --- | --- | --- | --- | --- |
| E1 Fan, E2 Staff, E3 Partner, E4 Payment provider | External entity | S, R | T6, T7, T8 | Spoofing an identity is the main risk; every action must be attributable (audit log) |
| P1 Fan front end | Process | S T R I D E | T5 | Static site, so the browser is untrusted; never trust it for rules |
| P2 Admin portal | Process | S T R I D E | T7 | Separate address and staff pool keep fans away from admin routes |
| P3 Partner API | Process | S T R I D E | T8 | Read-only; key leaks limited by scope, rotation and rate limits |
| P4a / P4b Cognito pools | Process | S T R I D E | T6, T7 | Role and club claims must only be set by admins (KAN-18) |
| P5 Back-end API | Process | S T R I D E | T1, T2, T9 | Crown jewel; every route checks identity, role, club and object ownership |
| P6 / P6m Chatbot | Process | S T R I D E | T3, T4 | No route to data except F13 as the fan; refunds are only requests |
| P7 Upload scanner | Process | T, D, E | T4 | Assumed; needed by T4's "scan files" control |
| D1 RDS | Data store | T, R, I, D | T1, T2 | RLS as a second line behind P5 |
| D2 / D2q S3 | Data store | T, R, I, D | T1, T4, T12 | Block public access; health and ID documents are the most sensitive data |
| D3 MSK | Data store | T, R, I, D | none yet | Carries every club's sales in one stream |
| D4 Audit log | Data store | T, R, I, D | T10 | Append-only; also the repudiation control for everything else |
| D5 Secrets Manager + KMS | Data store | T, I, D | T11 | |
| D6 Chat logs | Data store | T, R, I, D | none yet | Personal data; short retention (KAN-42) |
| D7 Policy KB | Data store | T, I | T4 | Poisoned policy content would steer the model |
| All flows F1 to F23 | Data flow | T, I, D | | TLS everywhere; flows crossing TB1 also need rate limits |

## Gaps to raise in the STRIDE session

These came up while drawing the DFD and are not in the T1 to T12 register (Appendix C) yet. Some already have requirements: G1 → SR-14, G2 → SR-19, G3 → SR-15, G5 → AS-08, G6 → FR-32.

| # | Gap | STRIDE | Why it matters |
| --- | --- | --- | --- |
| G1 | **Payment provider was missing from the Confluence design** (now AS-02, SR-14). Buying tickets (KAN-25) needs one. Forged "payment succeeded" webhooks would issue free tickets. | S, T | Use hosted checkout so card data never touches MatchPass; verify webhook signatures; confirm amount and order server-side |
| G2 | **Chat goes straight from the browser to the chatbot (F9)**, so the chatbot holds a live fan JWT. A prompt-injected chatbot could misuse it outside the allow-list. | E, S | Route chat through P5, or give the chatbot a down-scoped, short-lived token that only allows the allow-listed actions |
| G3 | **Direct uploads to S3 (F16)** can be abused: oversize files, malware, or writing outside the intended path. | T, D, E | Signed URLs fix the key, size and content type; files land in quarantine until scanned |
| G4 | **Chat logs (D6) hold personal data** and may capture things fans paste in, like card numbers. | I | Redact before storing; short retention; no staff browsing without a reason |
| G5 | **MSK carries every club's sales events in one place.** A reporting consumer could read other clubs' events. | I | Per-club topics or ACLs, or defer MSK for the first build (see hld.md) |
| G6 | **Match-day denial of service** on the fan site and partner validation. Turnstiles failing is a real-world safety issue. | D | WAF rate limits, queueing, autoscaling; offline fallback for turnstile validation |
