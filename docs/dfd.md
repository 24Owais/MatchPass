# Data flow diagrams (Level 0, 1 and 2)

| | |
| --- | --- |
| **Version** | 0.4 (draft) |
| **Status** | Superseded by v2: see [architecture/v2/dfd.md](architecture/v2/dfd.md). Kept for the record. |
| **Date** | 2026-12-06 |
| **Based on** | requirements.md v1.2; roles, data and threats from Appendices A to C |
| **Owner** | Owais |

> Fictional company, simulated data.

Input for the STRIDE session (KAN-13). Drawn from requirements.md: roles in [Appendix A](requirements/requirements.md#appendix-a-roles-and-access), data in [Appendix B](requirements/requirements.md#appendix-b-data-inventory) and threats T1 to T12 in [Appendix C](requirements/requirements.md#appendix-c-key-threats-t1-to-t12). See [hld.md](hld.md) for the high-level design.

**How to read it.** Rounded boxes are external entities, rectangles are processes, cylinders are data stores. Each shaded zone is a trust level, so every arrow that leaves a zone crosses a trust boundary (TB1 to TB5, defined below). Every flow is numbered (F1, F2, ...) and listed in the table below with what it carries, the boundary it crosses and how it is authenticated. The payment provider is now decided (D-14, hosted checkout, test mode). The upload scanner is still **assumed** (INF-05).

**Legend (all levels):** rounded = external entity; rectangle = process; cylinder = data store; dashed zone = trust level; an arrow leaving a zone crosses that boundary; data classification in brackets: [Pub] public, [Per] personal, [Spec] special category (health), [Com] commercial confidential, [Sec] security.

## Level 0: context

MatchPass as one process, with every outside party and what crosses the edge.

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
flowchart LR
    fan([Fan])
    staff([Club staff<br/>agent, manager])
    mp([MatchPass staff<br/>support, platform admin, auditor])
    partner([Partner / turnstile])
    pay([Payment provider<br/>hosted checkout, test mode])
    mail([Email service])
    mp0["0 MatchPass platform"]

    fan -->|"sign-up, orders, resale, uploads, chat [Per, Spec]"| mp0
    mp0 -->|"tickets, order status, chat replies [Per]"| fan
    staff -->|"fixtures, prices, refund decisions [Com]"| mp0
    mp0 -->|"own-club orders, sales, evidence [Per, Com, Spec]"| staff
    mp -->|"club onboarding, roles, partner keys [Sec]"| mp0
    mp0 -->|"fan account status, audit log [Per, Sec]"| mp
    partner -->|"availability and validation requests, API key [Sec]"| mp0
    mp0 -->|"availability, valid / invalid, offline list [Com]"| partner
    mp0 -->|"checkout session, refunds [Com]"| pay
    pay -->|"signed payment webhooks [Com]"| mp0
    mp0 -->|"order, transfer, resale, refund emails [Per]"| mail
    mail -->|"emails"| fan

    classDef ext fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef proc fill:#f1f3f5,stroke:#343a40,color:#212529
    class fan,staff,mp,partner,pay,mail ext
    class mp0 proc
```

## Level 1: trust boundaries

1. **TB1 Internet to front doors** (fan site, admin portal, partner API): untrusted traffic; WAF, rate limits, authentication.
2. **TB2 Front doors to back-end API**: every request re-checked for identity, role and club. The front end is never trusted to enforce rules.
3. **TB3 Back-end API to data stores**: queries always filtered by club; the database enforces it too.
4. **TB4 Back-end API and chatbot**: everything the model says or asks for is untrusted; it can only call allow-listed actions, as the logged-in fan.
5. **TB5 Uploaded documents to scanner, chatbot, staff**: uploads are untrusted content and may contain hidden instructions.

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
flowchart LR
    %% ---------- Untrusted: internet ----------
    subgraph Z0["Untrusted: internet"]
        fan([E1 Fan])
        staff([E2 Club and MatchPass staff])
        partner([E3 Partner / turnstile])
        pay([E4 Payment provider<br/>D-14, test mode])
        mail([E5 Email service])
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
        d3[("D3 Sales outbox table<br/>in RDS, club_id, ADR-04")]
        d4[("D4 Append-only audit log")]
        d5[("D5 Secrets Manager + KMS")]
    end

    fan -->|"F1 HTTPS: browse, buy, resell"| p1
    fan -->|"F2 password, MFA; returns fan JWT"| p4a
    staff -->|"F3 HTTPS"| p2
    staff -->|"F4 password and MFA; returns staff JWT"| p4b
    partner -->|"F5 HTTPS + API key"| p3

    p1 -->|"F6 requests + fan JWT"| p5
    p2 -->|"F7 requests + staff JWT"| p5
    p3 -->|"F8 read-only calls + partner ID"| p5

    p5 -->|"F9 chat message + scoped 15-min token"| p6
    p6 <-->|"F10 prompt / reply"| p6m
    p6 -->|"F11 read policies"| d7
    p6 -->|"F12 write transcript"| d6
    p6 -->|"F13 allow-listed calls, scoped token"| p5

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
    p5 -->|"F24 order and refund emails"| mail

    classDef ext fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef proc fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef store fill:#ffffff,stroke:#343a40,color:#212529
    class fan,staff,partner,pay,mail ext
    class p1,p2,p3,p4a,p4b,p5,p6,p6m,p7 proc
    class d1,d2,d2q,d3,d4,d5,d6,d7 store
    style Z0 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z1 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z2 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z4 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z3 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z5 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
```

## Data flows

| Flow | From, to | Data | Boundary | Authenticated by | Threats |
| --- | --- | --- | --- | --- | --- |
| F1 | Fan to P1 | Page requests, orders, resale listings | TB1 | TLS; WAF bot control and rate limits | T5 |
| F2 | Fan to P4a | Email, password, optional MFA; returns fan JWT | TB1 | Cognito; breached-password checks | T6 |
| F3 | Staff to P2 | Admin portal requests | TB1 | TLS; WAF; separate address | T7 |
| F4 | Staff to P4b | Password + required MFA; returns staff JWT with role and club | TB1 | Cognito, MFA required | T7 |
| F5 | Partner to P3 | Availability and ticket validation requests | TB1 | Per-partner API key, usage plan | T8 |
| F6 | P1 to P5 | All fan API calls | TB2 | Fan JWT verified on every request; fan ID from token | T1, T2, T9 |
| F7 | P2 to P5 | All staff API calls | TB2 | Staff JWT verified; role and club ID from token, never the request | T1, T7 |
| F8 | P3 to P5 | Read-only partner calls | TB2 | Partner ID mapped from key; scoped to contracted clubs | T1, T8 |
| F9 | P5 to P6 | Fan's chat message (arrives at P5 over F6) | TB2 to TB4 | Scoped token, allow-listed routes only, 15 min (ADR-05) | T3 |
| F10 | P6 and P6m | Prompt, policy context, model reply | TB4 | IAM role; Guardrails on input and output | T3, T4 |
| F11 | P6 to D7 | Policy documents (no personal data) | TB4 | IAM role, read-only | T4 |
| F12 | P6 to D6 | Chat transcript, no secrets or payment data | TB4 | IAM role, write-only | Gap G4 |
| F13 | P6 to P5 | Allow-listed actions: read own orders, request refund | TB4 to TB2 | The scoped token from F9, nothing more (SR-19) | T3 |
| F14 | P5 and D1 | Fans, orders, tickets, listings, refunds, fixtures, sales | TB3 | DB creds from D5; RLS keyed to session club ID | T1, T2 |
| F15 | P5 and D2 | Documents; short-lived signed URLs | TB3 | IAM role limited to the club prefix | T1, T12 |
| F16 | Fan to D2q | Accessibility evidence, ID documents | TB1 to TB5 | Signed upload URL issued by P5, one object, short expiry | T4, Gap G3 |
| F17 | D2q to P7 | Uploaded file | TB5 | IAM role | T4 |
| F18 | P7 to D2 | Clean file moved to club prefix | TB5 to TB3 | IAM role | T4 |
| F19 | D2 to Staff | Document download | TB3 to TB1 | Signed URL issued after role and club check | T1, T4 |
| F20 | P5 to D3 | Sales and resale events, tagged with club ID | TB3 | Same DB role and RLS as D1 (ADR-04) | G5 closed |
| F21 | P5 to D4 | Audit records | TB3 | Write-only role; nobody can update or delete | T10 |
| F22 | P5 to D5 | Database creds, signing keys | TB3 | IAM role per service | T11 |
| F23 | P5 and E4 | Checkout session out; payment result webhook in | TB1 | Provider API key from D5; webhook signature check | Gap G1, SR-14 |
| F24 | P5 to E5 | Transactional emails to fans [Per] | TB1 | Sending domain with SPF, DKIM, DMARC; no ticket codes in email body | FR-40 |

## Level 2: payment and ticket issue (riskiest path 1)

Zooms into P5 for checkout. Risks: free tickets from forged webhooks (G1), oversells (NFR-07), cross-club records (NFR-01).

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
flowchart LR
    subgraph Z0["Untrusted: internet"]
        fan([E1 Fan])
        pay([E4 Payment provider])
    end
    subgraph Z2["TB2 app: back-end API"]
        p51["5.1 Checkout<br/>limit and hold seats"]
        p52["5.2 Create checkout session<br/>price from DB"]
        p53["5.3 Webhook receiver<br/>verify signature, idempotency key"]
        p54["5.4 Confirm order<br/>amount, currency, order match"]
        p55["5.5 Issue tickets<br/>unique code per ticket"]
        p56["5.6 Hold expiry job"]
    end
    subgraph Z3["TB3 data"]
        dh[("D1a Seat holds [Com]")]
        dord[("D1b Orders, club_id [Per, Com]")]
        dtk[("D1c Tickets, club_id, code [Per]")]
        devt[("D1d Processed webhook IDs [Sec]")]
        dk[("D5 Webhook signing secret [Sec]")]
        aud[("D4 Audit log [Sec]")]
    end

    fan -->|"L2-1 seats, fan JWT"| p51
    p51 -->|"L2-2 hold, row lock, 10 min expiry"| dh
    p51 --> p52
    p52 -->|"L2-3 order pending, club_id from fixture"| dord
    p52 -->|"L2-4 session: amount, order ref"| pay
    pay -->|"L2-5 signed webhook [Com]"| p53
    dk -.->|secret| p53
    p53 -->|"L2-6 seen this event?"| devt
    p53 --> p54
    p54 -->|"L2-7 compare to pending order"| dord
    p54 --> p55
    p55 -->|"L2-8 tickets and codes"| dtk
    p55 -->|"L2-9 release hold"| dh
    p56 -->|"L2-10 expired holds released"| dh
    p53 -->|"L2-11 audit, from 5.3 to 5.5"| aud
    p54 --> aud
    p55 --> aud

    classDef ext fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef proc fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef store fill:#ffffff,stroke:#343a40,color:#212529
    class fan,pay ext
    class p51,p52,p53,p54,p55,p56 proc
    class dh,dord,dtk,devt,dk,aud store
    style Z0 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z2 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z3 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
```

| Control | Flow | Requirement |
| --- | --- | --- |
| Price and amount come from the database, never the request | L2-3, L2-4, L2-7 | NFR-08, SR-14 |
| Webhook signature checked with a secret from Secrets Manager; bad signature rejected and audited | L2-5 | SR-14, D-14 |
| Each webhook event processed once (replay safe) | L2-6 | NFR-07 |
| Seat hold uses a row lock so two fans can't buy one seat | L2-2 | FR-12, NFR-07 |
| club_id taken from the fixture, never from the fan's request | L2-3 | FR-07, NFR-01 |

## Level 2: chatbot (riskiest path 2)

Zooms into P6. Risks: prompt injection (T3), poisoned content (T4), the chatbot acting beyond the fan (D-03).

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
flowchart LR
    subgraph Z0["Untrusted: internet"]
        fan([E1 Fan])
    end
    subgraph Z2["TB2 app"]
        p5["P5 Back-end API"]
        tok["5.7 Token exchange<br/>fan JWT to scoped chatbot token"]
    end
    subgraph Z4["TB4 chatbot: model output untrusted"]
        p61["6.1 Input guard<br/>Guardrails, size limits"]
        p62["6.2 Orchestrator<br/>builds prompt"]
        p63["6.3 Bedrock model<br/>eu-west-2"]
        p64["6.4 Tool gate<br/>allow-list: list_my_orders,<br/>request_refund, handoff"]
        p65["6.5 Fan confirmation step"]
        p66["6.6 Output guard + redaction"]
        kb[("D7 Policy KB [Pub]")]
        logs[("D6 Chat logs, 30 days [Per]")]
    end

    fan -->|"C1 message + fan JWT [Per]"| p5
    p5 --> tok
    tok -->|"C2 message + scoped token, 15 min"| p61
    p61 --> p62
    kb -->|"C3 policy text"| p62
    p62 <-->|"C4 prompt / reply + tool requests"| p63
    p63 -->|"C5 tool request (untrusted)"| p64
    p64 -->|"C6 refund needs a yes"| p65
    p65 -->|"C7 fan confirms"| fan
    p64 -->|"C8 allow-listed call, scoped token"| p5
    p63 --> p66
    p66 -->|"C9 reply"| fan
    p66 -->|"C10 redacted transcript"| logs

    classDef ext fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef proc fill:#f1f3f5,stroke:#343a40,color:#212529
    classDef store fill:#ffffff,stroke:#343a40,color:#212529
    class fan ext
    class p5,tok,p61,p62,p63,p64,p65,p66 proc
    class kb,logs store
    style Z0 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z2 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
    style Z4 fill:#ffffff,stroke:#c92a2a,stroke-dasharray: 5 5,color:#c92a2a
```

This Level 2 routes chat through the back-end API (closing gap G2): the chatbot never holds the fan's full JWT, only a short-lived token limited to the allow-listed actions (SR-19). Level 1 F9 matches this (ADR-05 accepted).

| Control | Flow | Requirement |
| --- | --- | --- |
| Scoped token: only the allow-listed routes, 15 minutes | C2, C8 | SR-19 |
| Tool gate rejects any tool not on the allow-list; there is no approve-refund tool | C5, C8 | FR-35, D-03 |
| Refund request needs the fan's explicit yes | C6, C7 | FR-35 |
| Model runs in eu-west-2 | C4 | NFR-11 |
| Transcripts redacted, kept 30 days | C10 | FR-39, AS-06 |
| Handoff to a human is always offered | C9 | FR-36 |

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
| D3 Sales outbox | Data store | T, R, I, D | T1 | Table in RDS under the same RLS; replaces MSK (ADR-04) |
| D4 Audit log | Data store | T, R, I, D | T10 | Append-only; also the repudiation control for everything else |
| D5 Secrets Manager + KMS | Data store | T, I, D | T11 | |
| D6 Chat logs | Data store | T, R, I, D | none yet | Personal data; short retention (KAN-42) |
| D7 Policy KB | Data store | T, I | T4 | Poisoned policy content would steer the model |
| All flows F1 to F24 | Data flow | T, I, D | | TLS everywhere; flows crossing TB1 also need rate limits |

## Gaps to raise in the STRIDE session

These came up while drawing the DFD and are not in the T1 to T12 register (Appendix C) yet. Some already have requirements: G1 (SR-14), G2 (SR-19), G3 (SR-15), G5 (AS-08), G6 (FR-32).

| # | Gap | STRIDE | Why it matters |
| --- | --- | --- | --- |
| G1 | **Payment provider was missing from the Confluence design** (now AS-02, SR-14). Buying tickets (KAN-25) needs one. Forged "payment succeeded" webhooks would issue free tickets. | S, T | Use hosted checkout so card data never touches MatchPass; verify webhook signatures; confirm amount and order server-side |
| G2 | **Chat goes straight from the browser to the chatbot (F9)**, so the chatbot holds a live fan JWT. A prompt-injected chatbot could misuse it outside the allow-list. | E, S | **Closed by ADR-05.** Route chat through P5, or give the chatbot a down-scoped, short-lived token that only allows the allow-listed actions |
| G3 | **Direct uploads to S3 (F16)** can be abused: oversize files, malware, or writing outside the intended path. | T, D, E | Signed URLs fix the key, size and content type; files land in quarantine until scanned |
| G4 | **Chat logs (D6) hold personal data** and may capture things fans paste in, like card numbers. | I | Redact before storing; short retention; no staff browsing without a reason |
| G5 | **MSK carries every club's sales events in one place.** A reporting consumer could read other clubs' events. | I | **Closed by ADR-04:** MSK deferred; outbox table in RDS under RLS |
| G6 | **Match-day denial of service** on the fan site and partner validation. Turnstiles failing is a real-world safety issue. | D | WAF rate limits, queueing, autoscaling; offline fallback for turnstile validation |
