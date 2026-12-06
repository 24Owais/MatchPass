# Roles and access

> Fictional company, fake data only. Source: Confluence page "Roles and access". Implemented by KAN-16, KAN-17 and KAN-18.

## Rules that apply to everyone

- **One person per account.** No shared logins, ever.
- **MFA** is required for every admin portal login, and offered to fans (strongly encouraged).
- **Roles are assigned only by a MatchPass platform admin** (or, for their own club only, a club ticket office manager). Nobody can give themselves a role.
- **Every staff account belongs to exactly one club** (or to MatchPass itself). A club staff account can never act on another club.
- **Deny by default.** If a role isn't listed as allowed, the answer is no.
- **Every action is logged** in the audit log: who, what, which club, when, and the result.

## Where each role logs in

| Front door | Roles |
| --- | --- |
| **Public website and app** | Fan |
| **Admin portal** (separate address, MFA) | Club ticket office agent, Club ticket office manager, MatchPass support agent, MatchPass platform admin, Auditor |
| **Public API** (API key, no human login) | Partner |

## Permissions matrix

✅ = allowed · 🔒 = own data / own club only · ❌ = never

| Action | Fan | Club agent | Club manager | Partner | Support agent | Platform admin | Auditor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| View fixtures and public prices | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Buy tickets | 🔒 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| View orders | 🔒 own | 🔒 own club | 🔒 own club | ❌ | 🔒 fan account details only, no club sales | ❌ | read-only, via audit log |
| List a ticket for resale (face value) | 🔒 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Transfer a ticket | 🔒 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Request a refund (incl. via chatbot) | 🔒 | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Approve or reject a refund | ❌ | ❌ | 🔒 own club | ❌ | ❌ | ❌ | ❌ |
| Set fixtures, prices, allocations | ❌ | ❌ | 🔒 own club | ❌ | ❌ | ❌ | ❌ |
| View club sales and revenue | ❌ | 🔒 own club | 🔒 own club | ❌ | ❌ | ❌ | ❌ |
| View accessibility evidence | 🔒 own | 🔒 own club, only when handling that fan's request | 🔒 own club | ❌ | ❌ | ❌ | ❌ |
| Check availability, validate tickets (API) | ❌ | ❌ | ❌ | 🔒 contracted clubs only | ❌ | ❌ | ❌ |
| Manage club staff accounts | ❌ | ❌ | 🔒 own club | ❌ | ❌ | ✅ | ❌ |
| Onboard a club, issue partner API keys | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| Read audit logs | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| Change or delete audit logs | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

## Notes

- **Platform admins cannot read club sales or fans' orders.** They run the platform, not the clubs' business. This limits the damage if an admin account is ever compromised.
- **Nobody can change or delete the audit log**, not even platform admins.
- **The chatbot has no role of its own.** It acts **as the logged-in fan**, with exactly that fan's permissions, never more.
