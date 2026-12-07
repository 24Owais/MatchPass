# Traceability: requirements to diagrams

| | |
| --- | --- |
| **Version** | 0.2 (draft) |
| **Status** | Superseded by v2: see [architecture/v2/traceability.md](architecture/v2/traceability.md). Kept for the record. |
| **Date** | 2026-12-06 |
| **Based on** | requirements.md v1.3 |
| **Owner** | Owais |

> Fictional company, simulated data.

Maps every FR and NFR in requirements.md v1.3 to the diagram elements that serve it.

**Where the IDs come from:** J-xx = [journeys.md](journeys.md); L0 / P, D, E, F = [dfd.md](dfd.md) Level 0 and Level 1; 5.x, 6.x, L2-x, Cx = dfd.md Level 2; entities = [data-model.md](data-model.md); ADR-xx = [adr.md](adr.md); HLD = [hld.md](hld.md).

## Functional requirements

| ID | Requirement (short) | Diagram elements |
| --- | --- | --- |
| FR-01 | Fan sign-up, verify, login, reset | P4a, F2; FAN.email_verified |
| FR-02 | Fan MFA | P4a, F2 |
| FR-03 | Staff pool, no self sign-up | P4b, F4; J-05; STAFF_ACCOUNT |
| FR-04 | Every route checks role | P5; HLD club isolation check 2; J-05 |
| FR-05 | Role assignment rules | J-05; STAFF_ACCOUNT.role |
| FR-06 | Disable staff, keep one manager | STAFF_ACCOUNT.status; **gap: no journey** |
| FR-07 | Every club record has one club | data model `club_id`; L2-3; ADR-02 |
| FR-08 | Fan seen per club | FAN (no club_id) + ORDER.club_id; ADR-02 |
| FR-09 | No platform-wide fan search for clubs | data model note; P5 |
| FR-10 | Browse fixtures | P1, F1, F6; FIXTURE |
| FR-11 | Buy tickets | J-01; 5.1 to 5.5; ORDER, TICKET |
| FR-12 | Seat hold and release | J-01; 5.1, 5.6, L2-2, L2-10; SEAT_HOLD |
| FR-13 | Purchase limit | J-01; 5.1; FIXTURE.purchase_limit |
| FR-14 | My orders | J-01; F6; ORDER |
| FR-15 | Reusable accessibility evidence | F16 to F19; DOCUMENT, DOCUMENT_GRANT |
| FR-16 | ID documents for away travel | F16; DOCUMENT.kind |
| FR-17 | Delete account | data model note; **gap: no journey** |
| FR-18 | List for resale at face value | J-02; RESALE_LISTING |
| FR-19 | New code on resale | J-02, J-04; TICKET.replaced_by |
| FR-20 | Transfer | J-04; TICKET.replaced_by |
| FR-21 | Queue and bot detection | J-01; P1 WAF; ADR-09 |
| FR-22 | Face value fixed at first sale | J-02; TICKET.face_value |
| FR-23 | Admin portal own address | P2; ADR-07 |
| FR-24 | Club fixtures and prices | P2 to P5; FIXTURE, PRICE_BAND |
| FR-25 | Refund approval, chatbot flag | J-03; REFUND_REQUEST.raised_by_chatbot |
| FR-26 | Club sales dashboards | P5, ADR-04 outbox |
| FR-27 | Refund to original method | J-03; F23; PAYMENT_EVENT |
| FR-28 | Onboard a club | J-05; CLUB |
| FR-29 | Partner availability | P3, F5, F8; PARTNER_CONTRACT |
| FR-30 | Ticket validation | J-04; P3 |
| FR-31 | Partner keys, usage plans | P3; API_KEY; ADR-03 |
| FR-32 | Offline fallback list | J-04 |
| FR-33 | Chatbot answers policy questions | J-03; 6.2, D7 |
| FR-34 | Chatbot reads own orders | J-03; C8 |
| FR-35 | Chatbot requests refund after confirm | J-03; 6.4, 6.5, C6, C7 |
| FR-36 | Reach a human | J-03; 6.4 handoff |
| FR-37 | Audit every action | D4, F21, L2-11; ADR-06 |
| FR-38 | Read audit, no edits | D4; ADR-06 |
| FR-39 | Automatic deletion | DOCUMENT.delete_after, CHAT_SESSION.delete_after, C10 |
| FR-40 | Fan emails | L0 email; E5, F24; J-01, J-03 |

## Non-functional requirements

| ID | Requirement (short) | Diagram elements |
| --- | --- | --- |
| NFR-01 | Tenant separation | Every DFD zone TB3; HLD club isolation; ADR-02; J-05 failure path |
| NFR-02 | Match-day availability | HLD deployment (Multi-AZ); ADR-07 |
| NFR-03 | Other-times availability | HLD deployment |
| NFR-04 | Page latency | CloudFront (ADR-07) |
| NFR-05 | Validation latency | J-04; P3; ADR-03 |
| NFR-06 | 20,000 in queue | J-01; ADR-09; ADR-01 |
| NFR-07 | No oversells | L2-2, L2-6; ADR-09 |
| NFR-08 | Price cap | J-02; RESALE_LISTING check |
| NFR-09 | Audit coverage | D4, F21 |
| NFR-10 | Audit retention 2 years | ADR-06 |
| NFR-11 | One region incl. AI model | 6.3 (eu-west-2); HLD deployment |
| NFR-12 | Deletion on schedule | delete_after fields; FR-39 |
| NFR-13 | RPO 15 min, RTO 4 h | HLD deployment (RDS backups); **gap: no backup flow drawn** |
| NFR-14 | WCAG 2.2 AA | P1, P2 (not a diagram concern) |
| NFR-15 | Mobile and offline tickets | J-04; P1 |
| NFR-16 | UTC times | FIXTURE.kickoff_utc |
| NFR-17 | Observability | HLD monitoring; J-05 alert |
| NFR-18 | Demo profile cost ceiling | ADR-01, ADR-04; deployment profiles (D-18) |
| NFR-19 | Fake data, test payments | E4 (test mode); all titles |
| NFR-20 | Same Terraform modules per deployment profile | ADR-08; HLD deployment; D-18, D-19 |
| NFR-21 | Support sees accounts, not sales | P2 to P5 role check |
| NFR-22 | Chatbot quality | 6.2, D7 |
| NFR-23 | Browser support | P1, P2 (not a diagram concern) |
| NFR-24 | Success metric reporting | ADR-04 outbox |
| NFR-25 | Tags on every resource | Not drawn yet: Terraform default tags (D-18) |
| NFR-26 | Demo smoke test | Not drawn yet: demo plan (D-18) |

## Components with no requirement

| Element | Note |
| --- | --- |
| P7 Upload scanner | Traces to SR-15 and INF-05 (security and infrastructure lists), not to an FR or NFR |
| D3 Sales outbox | Replaced MSK (ADR-04); serves FR-26, NFR-24 |

## Gaps

1. FR-06 (disable staff) and FR-17 (delete account) have no journey yet.
2. NFR-13 recovery: backup and restore flows aren't drawn.
3. Closed: Level 1 now routes chat through the API (ADR-05) and uses the outbox instead of MSK (ADR-04).

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 0.2 | 2026-12-06 | Requirements v1.3: NFR-18 and NFR-20 reworded for deployment profiles (D-18); NFR-25 and NFR-26 added. |
