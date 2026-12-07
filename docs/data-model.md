# Logical data model

| | |
| --- | --- |
| **Version** | 0.1 (draft) |
| **Status** | Superseded by v2 as the entity list: see [architecture/v2/data-catalogue.md](architecture/v2/data-catalogue.md). The logical model below stays valid. |
| **Date** | 2026-12-06 |
| **Based on** | requirements.md v1.2; Appendix B data inventory |
| **Owner** | Owais |

> Fictional company, simulated data.

**Rule:** every club-owned record carries `club_id` (FR-07). It is set by the server from the fixture or the staff member's login, never from the request, and every table that has it is protected by PostgreSQL row-level security (NFR-01, ADR-02). Fans are shared across clubs (FR-08), so `FAN` has no `club_id`; a club only reaches a fan through its own orders, listings and requests (FR-09).

**Legend:** PK primary key; FK foreign key; `club_id` = club key (RLS); classification: Pub public, Per personal, Spec special category (health), Com commercial confidential, Sec security.

```mermaid
%%{init: {'theme':'base','flowchart':{'nodeSpacing':70,'rankSpacing':80},'themeVariables':{'background':'#ffffff','primaryColor':'#f1f3f5','primaryTextColor':'#212529','primaryBorderColor':'#343a40','secondaryColor':'#ffffff','tertiaryColor':'#f8f9fa','lineColor':'#868e96','textColor':'#212529','edgeLabelBackground':'#ffffff','clusterBkg':'#ffffff','clusterBorder':'#c92a2a','noteBkgColor':'#ffffff','noteTextColor':'#212529','noteBorderColor':'#343a40','actorBkg':'#f1f3f5','actorBorder':'#343a40','actorTextColor':'#212529','signalColor':'#868e96','signalTextColor':'#212529','labelBoxBkgColor':'#f1f3f5','labelBoxBorderColor':'#343a40','labelTextColor':'#212529','loopTextColor':'#212529','relationLabelBackground':'#ffffff','relationLabelColor':'#212529','attributeBackgroundColorOdd':'#ffffff','attributeBackgroundColorEven':'#f8f9fa','fontFamily':'Arial, sans-serif'}}}%%
erDiagram
    CLUB ||--o{ STAFF_ACCOUNT : employs
    CLUB ||--o{ FIXTURE : runs
    CLUB ||--o{ PARTNER_CONTRACT : has
    PARTNER ||--o{ PARTNER_CONTRACT : signs
    PARTNER ||--o{ API_KEY : holds
    FIXTURE ||--o{ PRICE_BAND : prices
    FIXTURE ||--o{ SEAT_HOLD : reserves
    FIXTURE ||--o{ TICKET : for
    FAN ||--o{ ORDER : places
    ORDER ||--|{ TICKET : contains
    ORDER ||--o{ PAYMENT_EVENT : "paid by"
    TICKET ||--o{ TICKET : "reissued as (transfer, resale)"
    TICKET ||--o| RESALE_LISTING : "listed as"
    TICKET ||--o{ REFUND_REQUEST : "refund for"
    FAN ||--o{ DOCUMENT : uploads
    CLUB ||--o{ DOCUMENT_GRANT : "may view"
    DOCUMENT ||--o{ DOCUMENT_GRANT : "shared via"
    FAN ||--o{ CHAT_SESSION : opens

    CLUB {
        uuid club_id PK
        string name "Pub"
        string status
    }
    STAFF_ACCOUNT {
        uuid staff_id PK
        uuid club_id FK "null = MatchPass staff"
        string role "matrix role"
        string cognito_sub "Sec"
        bool mfa_totp "D-17"
        string status "active, disabled"
    }
    FAN {
        uuid fan_id PK
        string email "Per"
        string name "Per"
        string phone "Per"
        bool email_verified "D-13"
        string status
    }
    FIXTURE {
        uuid fixture_id PK
        uuid club_id FK "club key"
        datetime kickoff_utc "NFR-16"
        bool prices_released "Com until released"
        int purchase_limit "AS-04"
    }
    PRICE_BAND {
        uuid price_band_id PK
        uuid club_id FK "club key"
        uuid fixture_id FK
        money price "Com"
        int allocation
    }
    SEAT_HOLD {
        uuid hold_id PK
        uuid club_id FK "club key"
        uuid fixture_id FK
        uuid fan_id FK
        datetime expires_at "FR-12"
    }
    ORDER {
        uuid order_id PK
        uuid club_id FK "club key"
        uuid fan_id FK
        money total "Com"
        string status "pending, paid, refunded"
    }
    TICKET {
        uuid ticket_id PK
        uuid club_id FK "club key"
        uuid order_id FK
        uuid fan_id FK "current holder"
        uuid fixture_id FK
        string code "unique, new on reissue, D-15"
        money face_value "fixed at first sale, FR-22"
        uuid replaced_by FK
        string status "valid, used, void"
    }
    RESALE_LISTING {
        uuid listing_id PK
        uuid club_id FK "club key"
        uuid ticket_id FK
        money asking_price "check: <= face_value, NFR-08"
        string status
    }
    REFUND_REQUEST {
        uuid refund_id PK
        uuid club_id FK "club key"
        uuid ticket_id FK
        uuid fan_id FK
        bool raised_by_chatbot "FR-25"
        uuid decided_by FK "club manager"
        string status "pending, approved, rejected"
    }
    PAYMENT_EVENT {
        string provider_event_id PK "idempotency"
        uuid club_id FK "club key"
        uuid order_id FK
        money amount
        string type "paid, failed, refunded"
    }
    DOCUMENT {
        uuid document_id PK
        uuid fan_id FK
        string kind "accessibility = Spec, id_doc = Per"
        string s3_key "quarantine then club path"
        datetime delete_after "AS-06"
    }
    DOCUMENT_GRANT {
        uuid grant_id PK
        uuid club_id FK "club key"
        uuid document_id FK
        datetime expires_at
    }
    PARTNER {
        uuid partner_id PK
        string name
    }
    PARTNER_CONTRACT {
        uuid partner_id FK
        uuid club_id FK "club key"
    }
    API_KEY {
        uuid key_id PK
        uuid partner_id FK
        string key_hash "Sec, never plain"
        string status "active, revoked"
    }
    CHAT_SESSION {
        uuid chat_id PK
        uuid fan_id FK
        datetime delete_after "30 days, AS-06"
    }
```

## Notes

- **Audit log is not in RDS.** It is written append-only to S3 Object Lock (ADR-06), with `actor`, `action`, `club_id`, `target`, `result`, `time` on every record (FR-37).
- **Accessibility evidence is reused across clubs (FR-15)** without copying it: the fan's `DOCUMENT` has no club, and each club gets a time-limited `DOCUMENT_GRANT` carrying its `club_id`. Staff only see documents their club has a live grant for.
- **Ticket codes:** a transfer or resale voids the old `TICKET` and creates a new one with a new code (`replaced_by` keeps the chain), so turnstiles reject old codes (FR-19, FR-20, D-15).
- **Chatbot-ready:** every record the chatbot can reach is either fan-owned (`fan_id`) or club-owned (`club_id`), so the scoped token can be checked against one of the two on every call.
- **Fan deletion (FR-17, AS-10):** `FAN` personal fields are erased; club `ORDER` rows stay for finance with `fan_id` pointing at an anonymised record.
