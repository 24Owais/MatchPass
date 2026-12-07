# Demo plan

| | |
| --- | --- |
| **Version** | 1.3 (draft) |
| **Status** | Draft for review |
| **Date** | 2026-12-07 |
| **Based on** | [requirements.md](requirements/requirements.md) v1.3 (D-18 to D-21, D-24, NFR-18, NFR-20, NFR-25, NFR-26, SR-29); journeys in [journeys.md](journeys.md); deployment profiles in [architecture v2](architecture/v2/hld.md#6-deployment-profiles) |
| **Owner** | Owais |

> Fictional company, simulated data (clubs: Brennock Rovers, Ashdane Albion).

MatchPass is designed for production, built by Owais, and deployed on demand for demonstration. This plan covers one live demo of the **demo** deployment profile (D-18): how it is created, checked, presented and destroyed. The demo uses the same Terraform modules and the same security controls as production, at smaller sizes (SR-29). Nothing in this plan is run without Owais's go-ahead for that run.

## 1. Timeline for one demo

| When | Step | Section | Owner |
| --- | --- | --- | --- |
| Day before | Pre-flight checks, part A | 3 | Owais |
| T-90 min | Create the demo profile (`make demo-up`) | 4 | Owais |
| T-45 min | Seed fake data; pre-flight checks, part B | 3, 4 | Owais |
| T-30 min | Smoke test (`make demo-smoke`); go or fall back | 5 | Owais |
| T-0 | Live script, about 15 minutes | 2 | Owais |
| T+15 min | Questions; open the showcase site for follow-up | 6 | Owais |
| Same day | Teardown (`make demo-down`) and leftovers check | 7 | Owais |
| Next day | Cost check against the budget | 7 | Owais |

Creating the demo profile takes about 30 to 45 minutes, mostly the Kubernetes cluster and the database. T-90 minutes leaves time for one retry before falling back.

## 2. Live script

About 15 minutes. Each step shows one requirement working and names the decision behind it. The presenter uses two browser profiles (fan and staff) and a phone with the authenticator app.

| # | Time | Show | What the audience sees | Proves |
| --- | --- | --- | --- | --- |
| 1 | 1 min | Opening line | "Designed for production, built by me, deployed on demand for demonstration." The production deployment diagram, then the deployment profiles table | D-18 |
| 2 | 2 min | Staff sign-in with MFA | Platform admin signs in to the admin portal on its own address; the authenticator code is required | FR-03, FR-23, SR-06, D-17 |
| 3 | 2 min | J-05 Onboard a club | Admin onboards Ashdane Albion and its first club manager | FR-28, FR-05 |
| 4 | 3 min | J-01 Buy tickets | Fan buys two tickets for Brennock Rovers with a test card on the hosted checkout; the ticket appears | FR-11, SR-09, SR-14, D-14 |
| 5 | 2 min | J-02 Resale price cap | Fan lists a ticket at face value + 1p: rejected. At face value: accepted | FR-18, SR-10, NFR-08 |
| 6 | 2 min | Cross-club isolation | Brennock Rovers staff open an Ashdane Albion order by changing the ID in the address: "not found". The security alert and audit record appear | SR-01, SR-02, D-16, NFR-01 |
| 7 | 2 min | J-03 Chatbot refund | Fan asks the chatbot for a refund; it raises a request that the club manager sees as pending. A prompt asking it to approve the refund fails | FR-35, SR-20, D-03 |
| 8 | 1 min | J-04 Turnstile check | Partner API confirms the new ticket is valid and the resold ticket's old code is invalid | FR-19, FR-30, D-15 |
| 9 | 1 min | Close | Cost of this run, and that the profile is destroyed after the session | NFR-18, NFR-20 |

If a step fails live, say so, move to the same step in the recorded walkthrough (section 6), and carry on.

## 3. Pre-flight checks

### Part A: the day before

- [ ] AWS budget alerts are active in the demo account and the alert email arrives (NFR-18).
- [ ] No resources tagged `Profile=demo` remain from an earlier run (NFR-25).
- [ ] Service quotas in the region cover the cluster nodes, NAT gateway and load balancer.
- [ ] Bedrock model access and the guardrail are enabled in the demo region.
- [ ] The demo domain resolves from the zone inside the demo account and the certificates are valid for at least 7 days; the last leftovers check found no dangling DNS records (SR-90).
- [ ] Payment provider keys are in test mode (D-14) and stored in Secrets Manager, not in files.
- [ ] Test accounts exist in the seed data: one fan, one Brennock Rovers agent and manager, one platform admin; club staff have TOTP enrolled on the presenter's phone and the platform admin a passkey on the presenter's device (D-43). Staff accounts are created at deploy with random passwords and destroyed at teardown; no credentials are kept in the repository or this plan (CH-28).
- [ ] The recorded walkthrough is downloaded to the presenting laptop and plays offline.
- [ ] The showcase site is up.

### Part B: after creation, before the smoke test

- [ ] `terraform plan` with the demo tfvars shows no changes.
- [ ] Only allow-listed tfvars keys differ from production (SR-29 check passes).
- [ ] Fake data seeded; no real names, emails or card numbers (D-10, NFR-19).
- [ ] Two browser profiles signed out, phone charged, notifications off.

## 4. Create the demo profile

| Command | What it does |
| --- | --- |
| `make demo-up` | `terraform apply` of the same root module with `envs/demo.tfvars` and the demo state backend (D-19). Every resource gets the tags Project, Profile, Owner, ManagedBy, DataClass and ExpiresAt (NFR-25) |
| `make demo-seed` | Loads the fake clubs, fixtures, accounts and policy documents |

Both commands need Owais's go-ahead for that run. These targets are written when D-12 allows code.

## 5. Smoke test

`make demo-smoke` runs these checks against the demo profile. All must pass before going live (NFR-26). Any failure means the live demo uses the recorded walkthrough instead.

| # | Check | Pass when | Requirement |
| --- | --- | --- | --- |
| 1 | Health | Fan site, admin portal and API health endpoints answer over HTTPS | NFR-02 |
| 2 | Fan sign-in | Test fan signs in and receives a token | FR-01 |
| 3 | Staff MFA | Staff sign-in without a TOTP code is refused | SR-06 |
| 4 | Order | Test order completes through the test-mode checkout and webhook | FR-11, SR-14 |
| 5 | Price cap | Listing at face value + 1p is rejected and logged | SR-10 |
| 6 | Club isolation | A cross-club request returns not-found, writes an audit record and raises an alert | SR-02, D-16 |
| 7 | Chatbot | Refund request through the chatbot ends as pending, never approved | SR-20 |
| 8 | Audit log | The audit bucket in the log-archive account refuses a delete of a record written in this run, and the demo account has no permission to try | FR-38, D-21, D-24 |

## 6. Fallback

- **Recorded walkthrough:** the same nine steps as section 2, recorded on the demo profile. It is the same video the showcase site hosts, so it is always available.
- **When to use it:** the smoke test fails, creation takes longer than 60 minutes, or a live step fails and cannot be recovered in 30 seconds.
- **What to say:** "The live environment is destroyed between demos to keep cost at zero. This recording is the same build."
- **Showcase site:** the always-on static front end with recorded fake data, for follow-up questions after the demo (D-18).

## 7. Teardown and cost check

| Step | Command or check | Pass when |
| --- | --- | --- |
| 1 | `make demo-down` | `terraform destroy` with the demo tfvars completes |
| 2 | Leftovers check | No resource tagged `Profile=demo` remains in the demo account. The audit bucket is not in the demo account: it lives in the log-archive account (D-24) |
| 3 | Audit bucket | In the log-archive account, removed by a cleanup run against that account the next day, after the 1-day retention ends (D-21, D-24) |
| 4 | Cost check, next day | Cost of the run is under the per-run ceiling in AS-08; result noted in the demo log |

Teardown needs Owais's go-ahead for that run, like creation.

## 8. Demo log

| Date | Audience | Live or fallback | Smoke test | Run cost | Notes |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## Change history

| Version | Date | Change |
| --- | --- | --- |
| 1.3 | 2026-12-07 | Threat model v1 hand-back HB-16: demo staff accounts and passkey; demo DNS zone and dangling-record check. |
| 1.2 | 2026-12-07 | Audit log location brought in line with D-24: the audit bucket lives in the log-archive account, not the demo account (smoke test 8, teardown 2 and 3). |
| 1.1 | 2026-12-07 | Presentation only: unified header table and fictional note; link to the v2 deployment profiles added. |
| 1.0 | 2026-12-06 | First version: timeline, live script, pre-flight checks, smoke test, fallback, teardown and cost check (gap G-16; D-18, NFR-26). |
