# Requirements challenge log (enterprise architect)

> Fictional company, simulated data. Review of [requirements.md](requirements.md) v1 before design (TOGAF: Requirements Management, before Phase B). Status: **not signed off**.

## What was checked

- Every requirement traces to a business goal (the success metric or a risk appetite line).
- Nothing is missing that the architecture will need.
- Requirements don't conflict with each other, the business model or the constraints (cost, teardown after each session).
- Every requirement is testable, with no vague words ("short", "high", "when no longer needed").
- The terms the success metric depends on are defined.
- Requirements are feasible at their cost.
- **Inference risk:** whether a club could work out another club's data, or a fan another fan's, from what they can legitimately see.

## Findings (RC-xx)

Types: gap, conflict, ambiguity, untestable, orphan, infeasible, solution-led, inference risk.

| ID | Requirement(s) | Type | Finding | Why it matters for the architecture | Proposed change | Blocker | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RC-01 | D-05, DR-04, NFR-24 | Ambiguity | **"Verified fan" is not defined**, and the success metric depends on it. | Can't design the data needed to measure the metric, or know which checks the account must pass. | Define as verified email plus passed purchase checks (AS-01). Count resales at the final price paid, including fees. | **Yes** | Resolved (D-13) |
| RC-02 | FR-11, FR-27 | Gap | **No payment provider anywhere** in the Confluence design or Jira (DFD gap G1). No seat hold during checkout. | Buying, refunds and webhooks shape the API, the data model and a new trust boundary. | Hosted checkout with signed webhooks (AS-02); add seat hold FR-12. | **Yes** | Resolved (D-14) |
| RC-03 | FR-08, D-01 | Inference risk | Fan accounts are shared across clubs. If club staff can search fans by email across the platform, Brennock Rovers learns that a fan also has an account (or orders) with Ashdane Albion. | A platform-wide fan lookup for club staff is a cross-club leak without any bug. | Club staff reach a fan only through their own club's orders, listings or requests (FR-09). | No | Draft |
| RC-04 | KAN-33, FR-25 | Gap | Approval is covered, but **nothing says what happens after approval**: where the money goes and what happens to the ticket. | Needs a refund call to the payment provider and ticket invalidation; affects turnstile data. | FR-27: refund to the original payment method, ticket invalidated (AS-07). | No | Open (AS-07) |
| RC-05 | KAN-29, KAN-36, G6 | Conflict | **Offline turnstile fallback vs instant invalidation.** Transfers and resales must kill the old ticket immediately, but an offline list could still let the old one in. | Decides whether validation is online-only, cached, or code-rotating; a safety issue on match day. | New code on every transfer and resale (FR-19), online validation first, offline list refreshed every 60 s (AS-03, FR-32). | **Yes** | Resolved (D-15) |
| RC-06 | Risk appetite "match days need higher availability" | Untestable | No numbers for availability, load or sale-opening peaks. | Drives queueing, autoscaling and Multi-AZ choices and cost. | NFR-02 (99.9% in match-day windows), NFR-03 (99.5% otherwise), NFR-06 (20,000 queued, 500 checkouts/min). | No | Draft |
| RC-07 | KAN-46, proposed AWS stack | Conflict | **Cost vs proposed stack.** EKS, MSK and Multi-AZ RDS are expensive; cost overruns are "low" appetite with no ceiling number; everything is torn down each session. | The architect can't size anything without a ceiling. | Set a dev idle ceiling (AS-08, NFR-18); defer MSK; production ceiling before launch. | No | Partly resolved: teardown and environments by D-18; ceiling Open (AS-08) |
| RC-08 | KAN-42, KAN-45 | Untestable | Retention is "short" and "when no longer needed". | Retention drives storage lifecycle rules and deletion jobs. | Fixed periods (AS-06): ID docs 7 days after match, accessibility evidence 12 months after last use, chat logs 30 days, audit 2 years. | No | Open (AS-06) |
| RC-09 | Roles matrix (Auditor "read-only, via audit log") | Ambiguity | Auditors read orders through the audit log, so the **audit log holds personal data**. Not stated anywhere. | Audit storage then needs personal-data controls and retention. | DR-05; minimise personal data in audit records (IDs, not names). | No | Draft |
| RC-10 | KAN-20 vs draft HLD section 4 | Conflict | **KAN-20 says return 404** for another club's record; the draft HLD shows **403 + audit + alert**. | Both can't be implemented; affects the shared middleware. | Return not-found to the caller (hides existence), but record internally as a denied cross-club attempt and alert (SR-02). | **Yes** | Resolved (D-16) |
| RC-11 | KAN-28 | Ambiguity | "Face value" isn't fixed: clubs can change prices after a sale. | The price cap needs one stored number per ticket. | Face value fixed at first sale, including fees (AS-09, FR-22). | No | Open (AS-09) |
| RC-12 | KAN-16, KAN-18 | Gap | **Account lifecycle incomplete**: staff leavers, removing the last club manager, fan account deletion. | Identity design and data retention depend on it. | FR-06 (disable + kill sessions, last-manager rule), FR-17 and AS-10 (fan deletion with order records anonymised). | No | Draft |
| RC-13 | All personal data | Gap | **No data residency** stated, including for the AI model. | Region choice, Bedrock model availability and cross-region calls. | One UK or EU region (AS-05, NFR-11). | No | Open (AS-05) |
| RC-14 | KAN-39, G2 | Solution-led / gap | Chat goes from browser to chatbot, which then holds a full fan token. | A prompt-injected chatbot could use the full token beyond the allow-list. | Down-scoped, short-lived chatbot token (SR-19), or route chat through the back-end API. | No | Open (G2) |
| RC-15 | KAN-34, proposed stack (MSK) | Solution-led | MSK is named as a requirement-level choice and puts every club's sales events in one stream (G5). | Adds cost and a new cross-club data store before it's needed. | Make it a need only (INF-12); release one reports from the database. | No | Draft |
| RC-16 | FR-40 | Gap | **No notifications requirement** at all, though buying, transfer, resale and refunds all need the fan told. | Adds an email service and a new leak path (see CH-09). | FR-40 plus SR-26. | No | Draft |
| RC-17 | D-11, NFR-18, NFR-20, KAN-46 | Conflict | **Environment model vs "design for production".** Dev, staging and production all torn down after each session treats production as disposable, and cost reasons for the demo leak into production decisions. | The HLD and ADRs must describe one production system, with cheaper settings only as demo configuration. | Four deployment profiles from the same modules, differing only by tfvars (D-18); state per profile account (D-19); NFR-18 moved to the demo profile; NFR-20 reworded. | No | Resolved (D-18 to D-21) |

## Blockers for Owais

**All four decided by Owais on 2026-12-06, as recommended** (decisions D-13 to D-16 in requirements.md). Design can start.

1. **RC-01 Verified fan:** verified email plus passed purchase checks.
2. **RC-02 Payment provider:** hosted checkout, signed webhooks, test mode.
3. **RC-05 Turnstiles:** new code on every transfer and resale; online validation with a 60-second offline list.
4. **RC-10 404 or 403:** not-found to the caller, alert internally.

Recorded as Q1 to Q4 and D-13 to D-16 in [requirements.md](requirements.md#10-open-questions-for-owais).

## Change history

| Date | Change |
| --- | --- |
| 2026-12-06 | Added RC-17 (environment model vs "design for production"); RC-07 partly resolved by D-18. Requirements v1.3. |
