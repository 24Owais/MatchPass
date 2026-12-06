# Risk appetite and success metric

> Fictional company, fake data only. Source: Confluence page "Risk appetite and success metric".

## Risk appetite

"Zero" means any occurrence is a stop-the-line incident, and we design so it cannot happen.

| Area | Appetite | What that means in practice |
| --- | --- | --- |
| **One club seeing or changing another club's data** | **Zero** | Club isolation is enforced on every API route, database query and file path, and tested automatically on every change |
| **Exposure of fans' personal data** (including accessibility evidence and ID documents) | **Zero** | Least privilege, encryption at rest and in transit, strict access logging, minimum data kept for the minimum time |
| **Chatbot taking an action nobody asked for** | **Zero** | The chatbot can only *request* a refund for the logged-in fan; a human always approves |
| **Resale above face value** | **Zero** | The price cap is enforced in code by the back-end API, not just shown in the interface |
| **Fan account takeover** | **Low** | MFA offered to every fan, rate limiting, breached-password checks, alerts on unusual logins |
| **Bots and touts buying up tickets** | **Low** | Bot detection, purchase limits per fan and per match, queueing for high-demand fixtures |
| **Short outages on non-match days** | **Moderate** | Acceptable if recovered quickly; match days need higher availability |
| **Cloud cost overruns** | **Low** | Budget alerts; everything built with Terraform and torn down after each session |

## Success metric

**The percentage of match tickets that reach a verified fan at face value or less**, including resales.

- **Target:** at least 98% of tickets for every fixture.
- **Measured:** per fixture, per club, from completed orders and resales in the database.
- **Guardrail:** zero confirmed cross-club data incidents. Success on price never counts if isolation fails.
