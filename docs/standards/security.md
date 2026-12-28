# Security

Application, dependency and secret-handling rules for every project.

**Load when:** writing or reviewing code that takes input, authenticates people, calls other services, adds dependencies or handles secrets.

## Trust boundaries and input

### SEC-001 Map entry points before reviewing

**Must:** List every place outside data enters (routes, headers, cookies, uploads, webhooks, queues, third-party replies, model output) before a security review.

- Why: A finding only matters if an attacker can reach it, and an unlisted entry point is never checked.
- Check: Does the review name each entry point and where authentication happens?
- Source: OWASPSK

### SEC-033 Keep a written threat model

**Should:** For each app that holds other people's data, answer four questions: what are we building, what can go wrong, what will we do about it, and did it work. Give each threat a response: reduce, remove, transfer or accept.

- Why: A list of threats with no decision beside each one changes nothing.
- Check: The model names its trust boundaries, every threat has a response, and it was updated with the last new entry point.
- Source: OWASPTM

### SEC-002 Validate input against an allowlist

**Must:** Parse outside data with a schema at the boundary and reject what doesn't match.

- Why: Cleaning up bad input leaves gaps; refusing it is simple to test.
- Check: Send a malformed value to each route and expect a 4xx with no side effect.
- Source: OWASPSK, PRACTICE

### SEC-003 Use bound parameters for queries

**Must:** Pass values to SQL as bound parameters, including in sort and filter code.

- Why: Joined strings let input change the query.
- Check: Search for template strings or concatenation inside SQL calls.
- Source: OWASPSK, CSD

### SEC-004 Escape output for where it lands

**Must:** Escape values for HTML, URLs, shell or SQL at the point of output, through one shared helper.

- Why: Data that is safe in one place can be code in another.
- Check: Store `<script>` in each user field and confirm it renders as text.
- Source: OWASPSK, CSD

### SEC-005 Cap the size of what you read

**Must:** Set a maximum size for request bodies, uploads and remote responses before reading them.

- Why: An unlimited read lets one caller exhaust memory.
- Check: Send a body over the limit and expect a refusal before it is buffered.
- Source: CFWBP, PRACTICE

### SEC-006 Turn off entity expansion in parsers

**Must:** Disable external entities in XML and limit alias expansion in YAML.

- Why: Both features can read local files or exhaust memory.
- Check: Parse an entity-expansion fixture and expect an error.
- Source: APISEC

### SEC-034 Limit what an archive can unpack to

**Must:** Before unpacking, cap the total unpacked size and the number of files. Refuse absolute paths, `..` and links that leave the target folder.

- Why: A tiny archive can fill a disk or overwrite files elsewhere.
- Check: Tests refuse an oversized archive, one with too many files and one with a `../` path.
- Source: ASVS, OWASPUP

### SEC-035 Serve uploaded files so they cannot run

**Must:** Store them under generated names. Send a fixed content type, `nosniff` and `Content-Disposition: attachment`, or serve them from a separate host.

- Why: An uploaded page shown from your own address can act as the signed-in user.
- Check: Upload an HTML file, open its link and confirm it downloads or runs without the app's cookies.
- Source: ASVS, OWASPUP

### SEC-036 Verify a webhook before reading it

**Must:** Check the signature over the raw body, message id and timestamp. Refuse old timestamps, and record the id so a repeat does nothing. Accept two secrets during rotation.

- Why: Anyone can post to a public address, and a real message can be sent again.
- Check: Tests refuse a changed body, a wrong secret and an old timestamp, and a repeated id has no second effect.
- Source: STDWH, OWASPWH

## Access control

### SEC-007 Deny by default

**Must:** Require authentication and authorisation on every route unless it is on a short public list.

- Why: A forgotten check should close a route, not open it.
- Check: A test walks all routes signed out and expects refusal except for the public list.
- Source: OWASPSK, APISEC

### SEC-008 Check ownership on the server

**Must:** Check that the signed-in person may act on that exact record on every request.

- Why: A valid session says who someone is, not what they own.
- Check: Request another tenant's id in an isolation test and expect 404 or 403.
- Source: OWASPSK, CSD

### SEC-009 Filter by tenant in the query

**Must:** Include the tenant id in every query on tenant data.

- Why: Filtering after the read is easy to miss and has already loaded the data.
- Check: Review each repository query, and run isolation tests with two tenants.
- Source: CSD

### SEC-037 Name the fields you accept and return

**Must:** List the fields each action may write and each reply may contain. Never save a whole request body or return a whole record.

- Why: Extra fields let people set their own role or read data the page never showed.
- Check: Post an extra `role` or `tenant_id` field and confirm it is ignored or refused. Compare each reply with its list.
- Source: ASVS

### SEC-010 Limit repeated attempts

**Must:** Rate limit sign-in, code entry, password reset and costly endpoints by account and by address.

- Why: One limit alone is easy to avoid by changing the other value.
- Check: Exceed each limit in a test and confirm the hold applies.
- Source: APISEC, CCF

### SEC-040 Trust forwarded headers only from your own proxy

**Must:** Take the client address or identity from a header your edge sets and overwrites. Block direct access to the origin.

- Why: Callers can invent `X-Forwarded-For` and similar headers to dodge limits or pose as others.
- Check: Send a forged header from outside and confirm the app does not use it.
- Source: ASVS

### SEC-011 Protect state-changing requests

**Must:** Use the right method for changes and guard cookie-authenticated forms against cross-site requests.

- Why: A browser sends cookies with requests that another site started.
- Check: Post from a foreign origin and expect refusal.
- Source: OWASPSK, APISEC

### SEC-038 Allow other origins by name only

**Must:** Send CORS headers only where another site needs them, with a fixed list of origins. Never echo back the request's origin or use `*` for private data.

- Why: A loose CORS rule lets any site read a signed-in person's data.
- Check: Send an unknown `Origin` and confirm the reply does not allow it.
- Source: ASVS

### SEC-012 Verify signed tokens fully

**Must:** Check signature, issuer, audience and expiry against the provider's published keys.

- Why: A valid signature alone does not show the token was meant for this app.
- Check: Test tokens with a wrong audience, wrong issuer and past expiry.
- Source: CFJWT

### SEC-039 Use the full sign-in protections of OAuth

**Must:** Use the authorisation code flow with PKCE, check `state` and `nonce`, and match redirect addresses exactly. Identify a person by issuer and subject, not by email.

- Why: Missing checks let an attacker swap sign-ins, and email addresses can change hands.
- Check: Tests refuse a wrong `state`, a wrong `nonce` and an unlisted redirect address.
- Source: ASVS, OWASPOA

## Outbound calls

### SEC-013 Guard fetches of user-supplied URLs

**Must:** Allow only http and https, refuse private, loopback, link-local and metadata addresses, and recheck after each redirect.

- Why: Server-side requests can reach networks the caller can't.
- Check: Test an internal address, a redirect to one, and a hostname that resolves to one.
- Source: OWASPSK, PRACTICE

### SEC-014 Set a timeout on every outbound call

**Must:** Give each network call a timeout and a limited number of retries with backoff.

- Why: A slow dependency can otherwise hold every request open.
- Check: Fake a service that never answers and confirm the caller recovers.
- Source: CSD, PRACTICE

### SEC-015 Handle redirects by hand when sending credentials

**Should:** Use manual redirects on calls that carry a secret.

- Why: An automatic redirect can send credentials to a different host.
- Check: Is `redirect: "manual"` or its equivalent set on those calls?
- Source: PRACTICE

## Secrets

### SEC-016 Keep secrets out of git

**Must:** Store secrets in a secret manager or platform secret store, never in source, config or docs.

- Why: History keeps a committed secret after the file is fixed.
- Check: Run a secret scanner in pre-commit and CI.
- Source: UKSEC, MSSEC

### SEC-017 Keep secrets out of arguments, URLs and logs

**Must:** Pass secrets through files, standard input or bindings where the tool allows it.

- Why: Process lists, access logs and error reports copy arguments and URLs.
- Check: Search logs and process output for a known test secret.
- Source: UKSEC, CDA

### SEC-018 Prefer short-lived identity over stored keys

**Should:** Use OIDC federation or workload identity where the provider supports it.

- Why: A credential that expires by itself limits the damage of a leak.
- Check: For each static key, is there a recorded reason federation can't be used?
- Source: CFWBP, GHSEC

### SEC-019 Scope each credential to one job

**Must:** Give every token only the permissions and resources its job needs, with an expiry where possible.

- Why: A shared broad token turns one leak into a full compromise.
- Check: List tokens with owner, scope and expiry, and compare against use.
- Source: CFTOK, UKSEC

### SEC-020 Rotate leaked secrets first

**Must:** Revoke and replace an exposed secret before cleaning up history.

- Why: Removing the text doesn't stop someone who already copied it.
- Check: Does the runbook start with revoke, and has it been rehearsed?
- Source: UKSEC

### SEC-021 Compare secrets in constant time

**Should:** Hash both values to a fixed size and use a timing-safe comparison.

- Why: Ordinary comparison can reveal how much of a value matched.
- Check: Search for `===` on tokens, signatures and codes.
- Source: CFWBP

### SEC-041 Ship no default credentials

**Must:** Generate a unique first password or key for each install, or make setup refuse to finish without one.

- Why: Shared defaults are published and tried by every scanner.
- Check: A fresh install has no known sign-in, and example config contains only placeholders.
- Source: CISABP

## Cryptography and transport

### SEC-022 Use platform cryptography

**Must:** Use standard libraries for randomness, hashing, signing and encryption.

- Why: Home-made schemes fail in ways tests don't show.
- Check: Search for `Math.random` and custom crypto in security code.
- Source: CFWBP, OWASPSK

### SEC-023 Hash passwords with a password hash

**Must:** Store passwords only as Argon2 or bcrypt hashes, or avoid passwords altogether.

- Why: Fast hashes are cheap to guess once a database leaks.
- Check: Inspect a stored value and the library settings.
- Source: OWASPSK

### SEC-024 Require HTTPS with TLS 1.2 or later

**Must:** Redirect HTTP to HTTPS, set HSTS and refuse older TLS versions.

- Why: Plain or old transport can be read or changed on the way.
- Check: Request over HTTP and test an older TLS version.
- Source: APISEC, OWASPSK

### SEC-025 Send browser security headers

**Must:** Set a content security policy without inline script, plus `nosniff` and frame limits.

- Why: They limit the harm when an escaping bug gets through.
- Check: Assert the headers in a response test.
- Source: APISEC, CSD

## Dependencies

### SEC-026 Assess a dependency before adding it

**Must:** Check who maintains it, its release history, licence and install scripts, and whether a few lines of code would do.

- Why: Each package can run code with your access.
- Check: Does the change explain why the dependency is needed?
- Source: UKDEP

### SEC-027 Commit the lock file and install from it

**Must:** Commit lock files and use the frozen install command in CI.

- Why: Otherwise two builds of the same commit can contain different code.
- Check: CI uses `npm ci`, a frozen pnpm install or the equivalent.
- Source: OWASPSK

### SEC-042 Block dependency install scripts by default

**Should:** Turn off lifecycle scripts, then allow the few packages that need them by name.

- Why: An install script runs on your machine before any of your code or tests do.
- Check: The package manager config blocks scripts, and each allowed package has a reason.
- Source: OWASPNPM

### SEC-028 Wait before taking new releases

**Should:** Set a minimum release age and make exceptions by name for urgent fixes. Units differ: npm's `min-release-age` is in days, pnpm's `minimumReleaseAge` in minutes.

- Why: Many malicious releases are found and removed soon after publication.
- Check: Read the setting back with the package manager's config command.
- Source: NPMCFG, PNPMAGE

### SEC-029 Scan dependencies continuously

**Must:** Scan on each change and on a schedule, and give each finding an owner.

- Why: New flaws appear in code that hasn't changed.
- Check: Is a scheduled scan running, with no unowned high findings?
- Source: UKDEP

### SEC-043 Set fix times and a way to report faults

**Should:** State how soon each severity must be fixed. Fix actively exploited faults first, and within 30 days at most. For public services, publish a contact in `/.well-known/security.txt` and keep its expiry date current.

- Why: Without a deadline, known faults stay open. Without a contact, finders give up or go public.
- Check: The security policy lists times by severity, and the file loads with an `Expires` date in the future.
- Source: ASVS, CISABP, RFC9116

## Failure and review

### SEC-030 Fail closed

**Must:** Refuse access when an authorisation or validation step errors, and record any deliberate exception.

- Why: An outage in a check shouldn't open the door.
- Check: Make each check throw and confirm access is refused.
- Source: OWASPSK

### SEC-031 Hide internal details from callers

**Must:** Return a plain message and an id, and keep stack traces and hostnames in logs.

- Why: Error detail helps an attacker map the system.
- Check: Force a 500 and read the response.
- Source: APISEC, OWASPSK

### SEC-044 Decide how long each kind of personal data lives

**Must:** List what is collected, why, where it goes, who can see it and when it is deleted. Automate the deletion, and cover exports, logs and backups.

- Why: Data you no longer hold cannot leak.
- Check: Each table with personal data has a retention period, and a test shows expired rows are removed.
- Source: ASVS

### SEC-045 Keep private replies out of shared caches

**Must:** Cache only responses that are the same for everyone. Put everything that changes the response in the cache key, and do not cache by file extension alone.

- Why: A shared cache can hand one person's page to the next.
- Check: Request a private page, then request it signed out, and also with `/x.css` added. Neither returns private content.
- Source: ASVS, OWASPWC

### SEC-032 Prove findings before reporting them

**Should:** Show the path from an attacker-controlled entry to the harmful effect, or mark it as unverified.

- Why: Unreachable findings hide the real ones.
- Check: Does each finding name input, path, effect and severity?
- Source: OWASPSK

## Sources

All checked 2026-12-26.

| Key | Title | Location |
| --- | --- | --- |
| OWASPSK | OWASP security skill (Top 10:2025, ASVS 5.0, LLM and agentic lists) | https://github.com/agamm/claude-code-owasp (commit 1ae29cb) |
| PRACTICE | Author's own project practice, restated in general terms | No public source |
| CSD | Courtside development standards | oss-courtside/docs/development-standards.md |
| CFWBP | Cloudflare: Workers best practices | https://developers.cloudflare.com/workers/best-practices/ |
| APISEC | API Security Checklist | https://github.com/shieldfy/API-Security-Checklist (commit e454dbe) |
| CCF | Courtside Cloudflare standards | oss-courtside/docs/cloudflare-standards.md |
| CFJWT | Cloudflare: validate Access JWTs | https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/ |
| UKSEC | UK Home Office: managing secrets | https://github.com/UKHomeOffice/engineering-guidance-and-standards/blob/main/docs/standards/managing-secrets.md |
| MSSEC | Microsoft engineering playbook: secrets management | https://github.com/microsoft/code-with-engineering-playbook/tree/main/docs/CI-CD/dev-sec-ops/secrets-management |
| CDA | cloudflared Ansible role: agent instructions and lint, CI and pre-commit config | cloudflared_ansible/AGENTS.md |
| GHSEC | GitHub Actions: secure use reference | https://docs.github.com/en/actions/reference/security/secure-use |
| CFTOK | Cloudflare: create an API token | https://developers.cloudflare.com/fundamentals/api/get-started/create-token/ |
| UKDEP | UK Home Office: managing the security of software dependencies | https://github.com/UKHomeOffice/engineering-guidance-and-standards/blob/main/docs/standards/managing-security-software-dependencies.md |
| NPMCFG | npm: configuration | https://docs.npmjs.com/cli/v11/using-npm/config |
| PNPMAGE | pnpm: dependency resolution settings | https://pnpm.io/settings/dependency-resolution |
| OWASPTM | OWASP cheat sheet: threat modelling | https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html |
| ASVS | OWASP Application Security Verification Standard 5.0 | https://github.com/OWASP/ASVS/tree/master/5.0 |
| OWASPUP | OWASP cheat sheet: file upload | https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html |
| STDWH | Standard Webhooks specification | https://github.com/standard-webhooks/standard-webhooks |
| OWASPWH | OWASP cheat sheet: webhook security | https://cheatsheetseries.owasp.org/cheatsheets/Webhook_Security_Cheat_Sheet.html |
| OWASPOA | OWASP cheat sheet: OAuth 2.0 | https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html |
| CISABP | CISA: product security bad practices | https://www.cisa.gov/resources-tools/resources/product-security-bad-practices |
| OWASPNPM | OWASP cheat sheet: npm security | https://cheatsheetseries.owasp.org/cheatsheets/NPM_Security_Cheat_Sheet.html |
| RFC9116 | RFC 9116: security.txt | https://www.rfc-editor.org/rfc/rfc9116 |
| OWASPWC | OWASP cheat sheet: web cache security | https://cheatsheetseries.owasp.org/cheatsheets/Web_Cache_Security_Cheat_Sheet.html |
