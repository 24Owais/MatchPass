# MatchPass backlog (from Jira)

> Fictional company, fake data only. Exported from Jira project KAN (matchpass.atlassian.net) on 2026-12-06. Jira is the source of truth; put the ticket key on every commit, e.g. `KAN-19: add club_id to orders`.

| Epic | Theme | Status |
| --- | --- | --- |
| KAN-1 | Planning and design | In Progress |
| KAN-2 | Identity and access | To Do |
| KAN-3 | Club isolation | To Do |
| KAN-4 | Fan website and app | To Do |
| KAN-5 | Fair-price resale | To Do |
| KAN-6 | Admin portal | To Do |
| KAN-7 | Partner API | To Do |
| KAN-8 | AI chatbot | To Do |
| KAN-9 | Data and files | To Do |
| KAN-10 | Cloud, pipeline and monitoring | To Do |

## KAN-1: Planning and design

_Company, design and threat model agreed before any code._

### KAN-11: Publish the MatchPass company story in Confluence

**Status:** Done

Company story, business model, competitors, roles and access, risk appetite, success metric, team and org chart, systems and threats.

**Security requirement:** Pages contain fictional data only; no real club, fan or employer data.

### KAN-12: Draw the AWS high-level design in draw.io

**Status:** In Progress

Show both front doors, the partner API, back-end API, chatbot, database, file store and trust boundaries. Attach to Confluence.

**Security requirement:** Every trust boundary is marked, and every data flow crossing one is labelled with how it is authenticated.

## Instructor feedback checklist

- [ ] **Mark every point where club data is checked:** back-end API (club taken from the login, never the request), database (row-level security), file store (per-club folders), partner API (key scoped to contracted clubs).
- [ ] **Chatbot can only ever see the fan's own orders:** no direct line from the chatbot to the database or file store; its only route is through the back-end API, acting as the logged-in fan.
- [ ] Fictional clubs (Brennock Rovers, Ashdane Albion) and fake data only.

### KAN-13: Threat model the whole system

**Status:** To Do

Assets, entry points and top risks for each component, recorded in Confluence and linked to the risk register.

**Security requirement:** Each high or critical threat has at least one Jira ticket that mitigates it.

### KAN-14: Security review of designs and tickets before coding

**Status:** To Do

Review the HLD, roles matrix and this backlog against the risk appetite. Raise tickets for any gaps.

**Security requirement:** Checklist covers club isolation, role checks, chatbot limits, audit coverage, admin MFA and partner key handling.

## KAN-2: Identity and access

_Who you are and what you're allowed to do._

### KAN-15: Set up fan sign-up and login

**Status:** To Do

Email sign-up with verification, login, password reset, optional MFA for fans.

**Security requirement:** Rate-limit login and reset; check passwords against known breached lists; generic error messages that don't reveal whether an account exists.

### KAN-16: Set up staff login for the admin portal

**Status:** To Do

Separate identity pool for staff accounts. Accounts created by admins only; no self sign-up.

**Security requirement:** MFA mandatory for every staff login; short session lifetime; one person per account.

### KAN-17: Build role-based access control in the back-end API

**Status:** To Do

Implement the roles and permissions matrix from Confluence as server-side checks.

**Security requirement:** Deny by default; every route declares the roles it allows; automated test for every role against every route.

### KAN-18: Role assignment by admins only

**Status:** To Do

Platform admins assign roles; club managers can manage staff for their own club only.

**Security requirement:** Nobody can assign a role to themselves; every role change is audit logged.

## KAN-3: Club isolation

_Brennock Rovers and Ashdane Albion never see each other's data._

### KAN-19: Attach a club to every staff account and every club-owned record

**Status:** To Do

Data model: every order, listing, refund, fixture, allocation and file belongs to exactly one club.

**Security requirement:** Club ID comes from the authenticated session, never from the request body or URL.

### KAN-20: Enforce club isolation in every API route

**Status:** To Do

Shared middleware that filters every read and write by the caller's club.

**Security requirement:** A request for another club's record returns 404, not 403, so it doesn't reveal that the record exists.

### KAN-21: Enforce club isolation in the database

**Status:** To Do

Row-level security policies in PostgreSQL as a second layer behind the API.

**Security requirement:** Even a bug in the API can't return another club's rows.

### KAN-22: Automated cross-club isolation tests

**Status:** To Do

Test suite logs in as Brennock Rovers staff and tries to read and change every type of Ashdane Albion data, and vice versa.

**Security requirement:** Runs on every pull request; any failure blocks the merge.

### KAN-23: Shared fan, separate club views

**Status:** To Do

A fan who buys from both clubs appears to each club with only that club's orders.

**Security requirement:** Test: Brennock staff can never see the same fan's Ashdane purchases.

## KAN-4: Fan website and app

_Fans buy tickets for every club in one place._

### KAN-24: Fixture search across all clubs

**Status:** To Do

Browse and search fixtures and public prices for every club.

**Security requirement:** Public data only; no unreleased prices or allocations exposed.

### KAN-25: Buy match tickets

**Status:** To Do

Choose seats, check out with test payments only, receive digital tickets.

**Security requirement:** Price and availability are calculated server-side; per-fan purchase limits per match.

### KAN-26: My orders and tickets

**Status:** To Do

Fans view their own orders and tickets.

**Security requirement:** Ownership check on every order lookup; unguessable order IDs; IDOR test.

### KAN-27: Upload accessibility evidence

**Status:** To Do

Fans upload evidence once for disabled-supporter seating.

**Security requirement:** File type and size checks, malware scan, encrypted private storage, access limited to the relevant club's staff.

## KAN-5: Fair-price resale

_Resale and transfers, always at face value or less._

### KAN-28: List a ticket for resale at face value

**Status:** To Do

Fans list spare tickets; buyers pay no more than face value including fees.

**Security requirement:** Maximum price enforced by the back-end API; any request above face value is rejected and logged.

### KAN-29: Transfer a ticket to a friend

**Status:** To Do

Send a ticket to another verified MatchPass fan.

**Security requirement:** Only the ticket owner can transfer; old ticket is invalidated; transfers rate-limited.

### KAN-30: Bot and tout protection for ticket sales

**Status:** To Do

Queue for high-demand fixtures, bot detection and per-account limits.

**Security requirement:** WAF bot control and rate limits; alerts on bulk-buying patterns; abuse tests in QA.

## KAN-6: Admin portal

_Club staff and MatchPass staff back office._

### KAN-31: Admin portal on its own address

**Status:** To Do

Separate front end from the fan website.

**Security requirement:** Not linked from the fan site; MFA required; strict security headers.

### KAN-32: Club fixtures, prices and allocations

**Status:** To Do

Club managers set up their own club's matches.

**Security requirement:** Club managers can only see and change their own club; changes audit logged.

### KAN-33: Refund approval queue

**Status:** To Do

Club staff approve or reject refund requests, including ones raised by the chatbot.

**Security requirement:** Only the owning club's manager can approve; chatbot-raised requests are clearly flagged.

### KAN-34: Club sales reporting

**Status:** To Do

Sales and revenue dashboards for each club.

**Security requirement:** Reports filtered by club at the query level; covered by isolation tests.

## KAN-7: Partner API

_Official partners check availability and validate tickets._

### KAN-35: Read-only availability endpoint

**Status:** To Do

Partners check ticket availability for fixtures of clubs they're contracted with.

**Security requirement:** Read-only; returns no personal data; scoped to the partner's contracted clubs.

### KAN-36: Ticket validation endpoint for turnstiles

**Status:** To Do

Turnstile partners confirm a ticket is valid.

**Security requirement:** Returns valid or invalid only, never the fan's details.

### KAN-37: Partner API keys and rate limits

**Status:** To Do

One key per partner, issued by platform admins, with usage plans.

**Security requirement:** Keys stored hashed, rotatable and revocable; rate limited; never logged in full.

## KAN-8: AI chatbot

_Bedrock chatbot that helps fans and can request a refund._

### KAN-38: Chatbot answers policy and fixture questions

**Status:** To Do

Bedrock knowledge base built from MatchPass policies and fixture info.

**Security requirement:** Knowledge base contains public policy only; no club private data.

### KAN-39: Chatbot reads the fan's own orders

**Status:** To Do

The chatbot calls the back-end API as the logged-in fan.

**Security requirement:** Uses the fan's own permissions, never a service account; can't see other fans or club data.

### KAN-40: Chatbot can request a refund

**Status:** To Do

Allow-listed action that creates a refund request for the club to approve.

**Security requirement:** Human approval required; one request per order; chatbot can never approve a refund.

### KAN-41: Bedrock Guardrails and prompt-injection tests

**Status:** To Do

Configure guardrails and build a test set of injection and poisoned-document attempts.

**Security requirement:** Tests run before every release; any data leak or unrequested action fails the build.

### KAN-42: Chatbot logging and retention

**Status:** To Do

Log conversations for safety review.

**Security requirement:** No secrets or payment data in logs; short retention; access limited to security staff.

## KAN-9: Data and files

_Database and file store, secured._

### KAN-43: Database schema and encryption

**Status:** To Do

PostgreSQL on RDS with the data model from Confluence.

**Security requirement:** Encrypted at rest and in transit; no public access; credentials in Secrets Manager.

### KAN-44: File store for uploads and documents

**Status:** To Do

S3 bucket with per-club folders.

**Security requirement:** Block public access; encrypted; access via short-lived signed links only; per-club paths enforced.

### KAN-45: Data retention and deletion

**Status:** To Do

Delete ID documents after travel and accessibility evidence when no longer needed.

**Security requirement:** Retention rules automated; deletions logged.

## KAN-10: Cloud, pipeline and monitoring

_Terraform, CI/CD with security scanning, logging and audit._

### KAN-46: Terraform for dev, staging and production

**Status:** To Do

All infrastructure as code; destroy after each session to keep costs down.

**Security requirement:** Remote state encrypted and never committed; least-privilege IAM; budget alert set before first deploy.

### KAN-47: CI/CD pipeline with security scanners

**Status:** To Do

GitHub Actions running tests plus secret, code, dependency, container and infrastructure-as-code scans.

**Security requirement:** High or critical findings block the merge; branches and pull requests only, no pushes to main.

### KAN-48: Tamper-resistant audit log

**Status:** To Do

Every action recorded: who, what, which club, when, result.

**Security requirement:** Append-only storage; nobody, including admins, can edit or delete entries.

### KAN-49: Security monitoring and alerts

**Status:** To Do

CloudTrail, CloudWatch alarms and alerts for suspicious activity.

**Security requirement:** Alerts on cross-club access attempts, failed admin logins, bulk purchases and unusual chatbot behaviour.
