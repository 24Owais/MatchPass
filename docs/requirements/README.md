# Requirements

> Fictional company, fake data only.

| File | What it holds | Source |
| --- | --- | --- |
| [backlog.md](backlog.md) | All epics and tickets KAN-1 to KAN-49, each with its security requirement | Jira project KAN |
| [roles-and-access.md](roles-and-access.md) | Roles, login front doors and the permissions matrix | Confluence: Roles and access |
| [risk-appetite.md](risk-appetite.md) | Risk appetite per area and the success metric | Confluence: Risk appetite and success metric |

Jira and Confluence on matchpass.atlassian.net stay the source of truth. Update these files when they change.

## Non-negotiables for the build

- Club ID always comes from the authenticated session, never from the request (KAN-19, KAN-20).
- Deny by default; every route declares the roles it allows (KAN-17).
- Resale price cap is enforced server-side (KAN-28).
- The chatbot acts only as the logged-in fan and can only *request* refunds (KAN-39, KAN-40).
- Every action goes to an append-only audit log (KAN-48).
