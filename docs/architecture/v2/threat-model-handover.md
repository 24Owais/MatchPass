# Threat-model handover (v2)

| | |
| --- | --- |
| **Version** | 2.0 (draft) |
| **Status** | Draft for review. Input for the threat-model session (KAN-13). |
| **Date** | 2026-12-06 |
| **Based on** | [dfd.md](dfd.md), [trust-boundaries.md](trust-boundaries.md), [security-review.md](../../requirements/security-review.md) (AT-01 to AT-11), [requirements.md](../../requirements/requirements.md) Appendix C (T1 to T12) |
| **Owner** | Owais |

> Fictional company, simulated data. No threat-model session or penetration test has taken place; this is the input for one.

## How to use this list

Work through the items in order. The AI path comes first because it is new in v2, crosses the most trust boundaries per request and has the least test history. For each item the session should confirm the threats already recorded, look for new ones (STRIDE for the platform, OWASP LLM Top 10 2025 and MITRE ATLAS for the AI path), and check that each threat has a control and a test.

## Ordered handover list

| Order | Area | Diagram and flows | Crossings | Threats already recorded | Controls to challenge | Open questions |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Prompt injection, direct and indirect | Level 2 AI: 6.2, 6.4, 6.5, C3 to C9 | X-02, X-03, X-05 | AT-01, AT-02, T3, T4 | Input and context guards, prompt-attack filter high, fail closed | GQ-03, GQ-12 |
| 2 | Tool gate and read-only tools | Level 2 AI: 6.6, 6.7, C9 to C12 | X-04 | AT-07, T2, T3 | Five tools, strict schema, no fan or club field, scoped token refused by write routes, ownership check and RLS | None |
| 3 | Scoped token handling | Level 1: F9, F13; Level 2 AI: 6.1 | X-01, X-04 | AT-07, T6 | 15-minute expiry, read-only routes, never logged | None |
| 4 | Retrieval filter and knowledge-base content | Level 2 AI: 6.3, C5; Level 1: F11, F25 to F28 | X-03, X-09 to X-12 | AT-02, AT-05, AT-09, T4 | Metadata set at publish, filter built server-side, admin-only publishing with review, ApplyGuardrail before publishing | GQ-02, RQ-03 |
| 5 | Model call and model supply chain | Level 0: L0-11, L0-12; Level 1: F10, F27 | X-02, X-11 | AT-04, AT-08 | Pinned model IDs, EU profile only, global profile denied, system prompt holds nothing secret | GQ-01, GQ-13 |
| 6 | Output handling and misinformation | Level 2 AI: 6.8, 6.9, C13 to C18 | X-06 | AT-06, AT-10 | Plain text only, MatchPass links only, grounding check, cite a policy or say "I don't know" | None |
| 7 | Chat history, audit and logging | Level 2 AI: 6.10, C21, C22; Level 1: F12, F36 | X-07, X-08 | AT-03 | Redaction, invocation logging off, security staff only, 30-day retention | RQ-01, GQ-14 |
| 8 | Chat cost and availability | Level 1: F9, F10, F30, F31 | X-02, X-06 | AT-11 | SR-35 limits, spend alarm | GQ-13, GQ-16 |
| 9 | Club isolation across every route | Club isolation diagram; Level 1: F6 to F8, F14, F15 | X-21 to X-23 | T1 | Four checks, RLS, not-found plus alert, cross-club test suite | None |
| 10 | Payment and checkout | Level 2 payment: L2-1 to L2-16 | X-17, X-18 | T9, v1 G1 | Signed webhooks, server-side price, idempotency, row locks | None |
| 11 | Uploads and files | Level 1: F16 to F19 | X-16, X-20, X-24 | T4, T12 | Quarantine, GuardDuty scan, Lambda mover, signed URLs, per-club prefixes | RQ-02 |
| 12 | Identity and sessions | Level 1: F2, F4 | X-13, X-14 | T6, T7 | Cognito pools, TOTP for staff, short sessions, step-up | None |
| 13 | Partner API | Level 1: F5, F8 | X-15 | T8 | Hashed keys, usage plans, contracted clubs only, enumeration alarms | None |
| 14 | Bots and sale openings | Runtime view: edge | X-13 | T5, v1 G6 | WAF bot control, waiting room, purchase limits | GQ-11 |
| 15 | Asynchronous work | Level 1: F20, F32 to F35 | X-25 | None yet | IDs-only messages, RLS reload, dead-letter queues, idempotency | RQ-06 |
| 16 | Audit log and log-archive account | Level 1: F21, F36 | X-07, X-26 | T10 | Object Lock compliance, separate account, write-only role | GQ-14 |
| 17 | Secrets, state and cloud configuration | Runtime view; deployment profiles | X-27 | T11, T12 | Secrets Manager, KMS, IaC scans, tfvars allow-list, identical security per profile | GQ-09 |

## What is new for the session since v1

- The AI zone (TB4) and the AI model service (TB6) are separate boundaries; Bedrock is an external entity.
- The chatbot has no write tool; refund requests are submitted by the fan (D-23).
- Retrieved text and tool results are guarded before the model sees them, not only the fan's input.
- Lambda, SQS, the outbox relay and live updates are new processes with new flows (F29 to F36).
- The audit log and CloudTrail moved to a separate log-archive account (TB7, D-24).
- Model inference runs in EU regions outside eu-west-2 (D-25).

## Expected outputs from the session

1. Each threat confirmed, changed or closed, with a STRIDE category or LLM Top 10 and ATLAS reference.
2. New threats added to the register with an ID, likelihood and impact.
3. Every Must threat mapped to a control and to a test in the security test suite or the AI test suite (SR-39).
4. Answers to the open questions above, or owners for them.

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 2.0 | 2026-12-06 | New in architecture v2. |
