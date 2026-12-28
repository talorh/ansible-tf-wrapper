# Cloudflare

Building and running projects on Cloudflare, from public product guidance.

**Load when:** the project uses Workers, D1, R2, KV, Queues, Durable Objects, Workflows, Access, WAF or DNS on Cloudflare.

## Tooling and configuration

### CF-001 Use one command-line tool per project

**Must:** Use `cf` for new projects, and stay with Wrangler where a project already uses it until a planned migration.

- Why: Two config files for one Worker drift apart.
- Check: Only `cloudflare.config.ts` or a Wrangler config exists, not both.
- Source: CFWBP, CFCLI

### CF-002 Preview changes before making them

**Must:** Run changing `cf` commands with `--dry-run` first and read the request.

- Why: It shows the target and content without sending anything.
- Check: Does the change record include the dry run?
- Source: CFCLI, CCF

### CF-003 Check commands instead of guessing

**Should:** Look up commands and flags with `--help` or the CLI's search.

- Why: Commands and flags change between releases.
- Check: Was each documented command run against the installed version?
- Source: CFCLI, CCF

### CF-004 Keep the compatibility date current on purpose

**Must:** Start with today's date, then move it in its own tested change.

- Why: The date controls runtime behaviour, so leaving it or moving it blindly both cause surprises.
- Check: Is the date recent, with tests run at that date?
- Source: CFWBP

### CF-005 Generate binding types

**Must:** Generate the environment types from config and never write them by hand.

- Why: Hand-written types can disagree with what is deployed.
- Check: Regenerate types in CI and fail on a difference.
- Source: CFWBP

### CF-006 Check plan limits before designing

**Must:** Confirm limits, prices and plan availability in current docs before relying on a feature.

- Why: They change, and some features need a higher plan.
- Check: Does the design link the limits page and give the date checked?
- Source: CCF

### CF-007 Separate environments fully

**Must:** Give staging its own Worker, data stores and secrets, and declare bindings for each environment.

- Why: Shared data makes staging a risk to production.
- Check: Compare binding ids across environments; none should match.
- Source: CFWBP, CCF

### CF-008 Name one deployer per Cloudflare resource

**Must:** Deploy a Worker through Workers Builds and assign every other resource to one named tool.

- Why: Two tools overwrite each other's settings.
- Check: Is the owner of each resource type written down?
- Source: CFBUILD, CFTF, CCF

## Workers

### CF-009 Keep request data out of module scope

**Must:** Pass request state through arguments and build dependencies per request.

- Why: Isolates serve many requests, so module variables can leak data between people.
- Check: Search for mutable top-level variables.
- Source: CFWBP

### CF-010 Finish every promise

**Must:** Await it, return it or pass it to `ctx.waitUntil()`.

- Why: The runtime may stop before an unattached promise finishes.
- Check: Enable a no-floating-promises lint rule.
- Source: CFWBP

### CF-011 Limit waitUntil to small follow-up work

**Should:** Use it for short, non-critical work and send longer or must-finish work to Queues or Workflows.

- Why: Background time is limited and has no delivery guarantee.
- Check: Can each `waitUntil` task be lost without harm?
- Source: CFWBP, CCF

### CF-012 Stream large bodies

**Must:** Stream large responses and uploads, and check size before buffering.

- Why: A Worker has a 128 MB memory limit.
- Check: Search for `text()`, `json()` and `arrayBuffer()` on unlimited data.
- Source: CFWBP

### CF-013 Use bindings instead of the REST API

**Should:** Reach Cloudflare products from a Worker through bindings where they exist.

- Why: Bindings avoid a network call and a stored API token.
- Check: Search Worker code for `api.cloudflare.com`.
- Source: CFSK

### CF-014 Handle errors explicitly

**Must:** Catch expected failures and return a structured error; don't use `passThroughOnException()` as error handling.

- Why: Failing open to an origin hides bugs.
- Check: Search for the call and test the error route.
- Source: CFWBP

### CF-015 Start new sites on Workers static assets

**Should:** Choose Workers static assets over Pages for new projects.

- Why: New platform features are focused on Workers.
- Check: Is any new Pages project justified in the design?
- Source: CFWBP

### CF-016 Close unused addresses

**Must:** Turn off the production `workers.dev` address and version URLs unless they are needed and protected.

- Why: An extra address can bypass rules set on your own hostname.
- Check: Request each alternative address and expect refusal.
- Source: CCF, CFPREV

### CF-017 Test in the Workers runtime

**Should:** Use `@cloudflare/vitest-plugin` for code that relies on bindings or runtime behaviour.

- Why: Node-based tests can miss unsupported APIs. The plugin adds `nodejs_compat`, so confirm the flag is also in your config.
- Check: Does the suite cover each binding in the runtime?
- Source: CFWBP

### CF-018 Write cron days as names

**Should:** Use `MON` or `SUN` in cron triggers and remember that they run in UTC.

- Why: Cloudflare numbers Sunday as 1, unlike many cron systems.
- Check: List the next run times in UTC and local time.
- Source: CFCRON

## D1, KV and Hyperdrive

### CF-019 Bind values in D1 queries

**Must:** Use `prepare().bind()` for every value.

- Why: It prevents SQL injection.
- Check: Search for interpolation in `prepare` calls.
- Source: CFD1, CCF

### CF-020 Batch writes that belong together

**Must:** Put related writes in `DB.batch()`, and check and write in one conditional statement.

- Why: D1 has no interactive transactions, so a separate read then write can race.
- Check: Run two competing requests in a test.
- Source: CFD1

### CF-021 Move schemas with numbered migrations

**Must:** Create a new migration for every change and never edit one that has been applied.

- Why: Applied migrations are recorded, so edits won't run again.
- Check: List unapplied migrations before release, and test on a copy.
- Source: CFMIG, CCF

### CF-022 Know the D1 recovery window

**Must:** Record the Time Travel window for the plan and export data that must be kept longer.

- Why: Restores reach back 7 days on Workers Free and 30 on Workers Paid.
- Check: Rehearse a restore on a test database.
- Source: CFTT

### CF-023 Use KV only where stale reads are fine

**Must:** Keep counters, locks and permission changes out of KV.

- Why: Changes can take 60 seconds or more to appear elsewhere, and there are no atomic updates.
- Check: What happens if this read is a minute old?
- Source: CFKV

### CF-043 Turn off Hyperdrive caching for reads that must be fresh

**Must:** Use a second configuration without caching for permission, balance and read-after-write queries.

- Why: Caching is on by default, and results can be over a minute old.
- Check: Write a row, read it straight back and compare.
- Source: CFHYPER

## R2 and media

### CF-024 Keep buckets private

**Must:** Leave public access off unless the content is meant for everyone.

- Why: A public bucket bypasses the app's access checks.
- Check: Request an object without credentials and expect refusal.
- Source: CCF

### CF-025 Keep signed links short

**Must:** Give presigned URLs the shortest useful expiry and never log them.

- Why: Anyone holding the link can use it until it expires; the maximum is 7 days.
- Check: Check expiry values and query-string redaction.
- Source: CFR2, CCF

### CF-026 Set lifecycle rules for retained data

**Should:** Use bucket rules to remove expired objects and unfinished uploads.

- Why: A cleanup job can fail unnoticed.
- Check: Compare bucket rules with the retention policy.
- Source: CCF

### CF-038 Serve public files from your own domain

**Must:** Connect a custom domain to a public bucket and turn off its `r2.dev` address.

- Why: `r2.dev` is rate limited, meant for development, and skips Access and WAF rules.
- Check: Request a file through `r2.dev` and expect refusal.
- Source: CFRPUB

### CF-039 Lock buckets that hold backups

**Should:** Add a bucket lock rule for the retention period.

- Why: It blocks deletion and overwriting, and takes priority over lifecycle rules. Someone who can edit the bucket can still remove the rule.
- Check: Try to delete a locked object.
- Source: CFRLOCK

## Queues, Workflows and Durable Objects

### CF-027 Make queue consumers idempotent

**Must:** Give each message a stable id and make a second delivery harmless.

- Why: Queues delivers at least once, so repeats can happen.
- Check: Deliver the same message twice in a test.
- Source: CFQ

### CF-028 Keep Workflow steps small and repeatable

**Must:** Put side effects inside named steps, one service call where practical, with stable names.

- Why: Steps can be retried, and work outside them may repeat.
- Check: Fail each step after its side effect and retry.
- Source: CFWF

### CF-029 Model one object per unit of coordination

**Must:** Create a Durable Object per room, document or tenant, never one for the whole app.

- Why: Each object is single-threaded and becomes the bottleneck.
- Check: What is the busiest single object's request rate?
- Source: CFDO

### CF-030 Persist state before relying on it

**Must:** Store important Durable Object state in SQLite storage.

- Why: Memory is lost on eviction or a crash.
- Check: Restart the object in a test and read the state.
- Source: CFDO

### CF-031 Avoid blocking across network calls

**Must:** Reserve `blockConcurrencyWhile()` for setup and migrations.

- Why: It stops all other work on that object while it waits.
- Check: Search for `fetch` inside the callback.
- Source: CFDO

### CF-032 Use hibernating WebSockets

**Should:** Accept sockets with `ctx.acceptWebSocket()` in a Durable Object.

- Why: Connections can stay open while the object leaves memory.
- Check: Search for `ws.accept()` in Durable Objects.
- Source: CFWBP

### CF-040 Give every queue a dead letter queue

**Must:** Set one with an alert and a way to replay it.

- Why: Without it, a message is deleted after its last retry. Unread messages there last 4 days.
- Check: Send a message that always fails and find it.
- Source: CFDLQ

### CF-041 Acknowledge queue messages one by one

**Should:** Call `ack()` or `retry()` for each message, with a growing delay on retries.

- Why: One failure otherwise sends the whole batch again.
- Check: Fail one message in a batch and count deliveries.
- Source: CFQRETRY

### CF-042 Treat Durable Object class changes as one-way

**Must:** Release a rename, transfer or delete on its own, and copy out any data first.

- Why: Deleting a class destroys its data for good, and you can't roll back to a version from before the change.
- Check: Is the class change in its own reviewed release?
- Source: CFDOMIG

## Edge security and access

### CF-033 Validate the Access token in the app

**Must:** Verify `Cf-Access-Jwt-Assertion` against the team's keys, issuer and application audience.

- Why: A header alone can be forged if the app can be reached another way.
- Check: Send missing, forged and wrong-audience tokens.
- Source: CFJWT

### CF-034 Fetch Access keys from the endpoint

**Must:** Load signing keys from the published certs endpoint and match by `kid`.

- Why: Keys rotate every 6 weeks by default.
- Check: Search for hard-coded public keys.
- Source: CFJWT

### CF-035 Verify Turnstile on the server

**Must:** Call Siteverify for each token and check the expected hostname and action.

- Why: A browser widget alone proves nothing to the server. Tokens last 5 minutes.
- Check: Submit missing, expired and reused tokens.
- Source: CFTURN

### CF-036 Merge rulesets before updating

**Must:** Read the current ruleset and include every rule you want to keep in a `PUT`.

- Why: The update replaces the full list, so a missing rule is deleted.
- Check: Compare rule counts and refs before and after.
- Source: CFRULE

### CF-037 Prefer federated credentials

**Should:** Use credential bindings for supported cloud and AI providers.

- Why: The Worker never holds the provider's key.
- Check: List static provider keys and the reason for each.
- Source: CFWBP

### CF-044 Keep personal responses out of the cache

**Must:** Send `Cache-Control: private` or `no-store`, and exclude signed-in paths from any cache-everything rule.

- Why: An edge cache time set in a rule overrides the origin, so one person's page could reach another.
- Check: Request a page as two users and compare the body and `cf-cache-status`.
- Source: CFCACHE, CFCC

### CF-045 Close direct routes to the origin

**Must:** Use a Tunnel with inbound ports blocked, or authenticated origin pulls. An IP allowlist alone isn't enough.

- Why: Anyone who finds the address can skip the WAF and Access.
- Check: Connect to the origin address from outside and expect refusal.
- Source: CFORIGIN, CFTUNFW

### CF-046 Run more than one tunnel replica

**Should:** Run `cloudflared` on at least two hosts where availability matters.

- Why: One host is a single point of failure. Replicas give failover, not load balancing.
- Check: Stop one replica and keep requesting the app.
- Source: CFTUNHA

### CF-047 Proxy records that serve web traffic

**Must:** Turn the proxy on for web `A`, `AAAA` and `CNAME` records, and give a reason for each exception.

- Why: A DNS-only record publishes the origin address and skips protection.
- Check: List unproxied records and their reasons.
- Source: CFDNS, CFINSIGHT

### CF-048 Remove the DNS record before the service

**Must:** Delete the record first when retiring anything it points to.

- Why: Someone else can claim the old target and serve content on your name.
- Check: Check Security Insights for dangling records.
- Source: MSDNS, CFINSIGHT

### CF-049 Watch a rule before it blocks

**Should:** Start new WAF rules on Log, or Managed Challenge if the plan has no Log action, then read Security Events before choosing Block.

- Why: A wide match can lock out real users.
- Check: Is there a review of matches before the change to Block?
- Source: CFWAF

### CF-050 Limit what an AI gateway can spend and share

**Must:** Require gateway authentication, set rate limits, and include the user in any custom cache key.

- Why: Requests with the same custom key share one answer, and an open gateway lets others spend your budget.
- Check: Send a request without a token, then the same prompt as two users.
- Source: CFAIGF, CFAIGC

## Sources

All checked 2026-12-26.

| Key | Title | Location |
| --- | --- | --- |
| CFWBP | Cloudflare: Workers best practices | https://developers.cloudflare.com/workers/best-practices/ |
| CFCLI | Cloudflare skills: cf CLI | https://github.com/cloudflare/skills (commit 632f781) |
| CCF | Courtside Cloudflare standards | oss-courtside/docs/cloudflare-standards.md |
| CFBUILD | Cloudflare: Workers Builds | https://developers.cloudflare.com/workers/ci-cd/builds/ |
| CFTF | Cloudflare: Terraform best practices | https://developers.cloudflare.com/terraform/best-practices/ |
| CFSK | Cloudflare skills: Workers best practices | https://github.com/cloudflare/skills (commit 632f781) |
| CFPREV | Cloudflare: version URLs | https://developers.cloudflare.com/workers/versions-and-deployments/preview-urls/ |
| CFCRON | Cloudflare: cron triggers | https://developers.cloudflare.com/workers/configuration/cron-triggers/ |
| CFD1 | Cloudflare: query a D1 database | https://developers.cloudflare.com/d1/best-practices/query-d1/ |
| CFMIG | Cloudflare: D1 migrations | https://developers.cloudflare.com/d1/reference/migrations/ |
| CFTT | Cloudflare: D1 Time Travel | https://developers.cloudflare.com/d1/reference/time-travel/ |
| CFKV | Cloudflare: how KV works | https://developers.cloudflare.com/kv/concepts/how-kv-works/ |
| CFR2 | Cloudflare: R2 presigned URLs | https://developers.cloudflare.com/r2/api/s3/presigned-urls/ |
| CFQ | Cloudflare: Queues delivery guarantees | https://developers.cloudflare.com/queues/reference/delivery-guarantees/ |
| CFWF | Cloudflare: rules of Workflows | https://developers.cloudflare.com/workflows/build/rules-of-workflows/ |
| CFDO | Cloudflare: rules of Durable Objects | https://developers.cloudflare.com/durable-objects/best-practices/rules-of-durable-objects/ |
| CFJWT | Cloudflare: validate Access JWTs | https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/ |
| CFTURN | Cloudflare: Turnstile server-side validation | https://developers.cloudflare.com/turnstile/get-started/server-side-validation/ |
| CFRULE | Cloudflare: update a ruleset | https://developers.cloudflare.com/ruleset-engine/rulesets-api/update/ |
| CFRPUB | Cloudflare: R2 public buckets | https://developers.cloudflare.com/r2/buckets/public-buckets/ |
| CFRLOCK | Cloudflare: R2 bucket locks | https://developers.cloudflare.com/r2/buckets/bucket-locks/ |
| CFDLQ | Cloudflare: Queues dead letter queues | https://developers.cloudflare.com/queues/configuration/dead-letter-queues/ |
| CFQRETRY | Cloudflare: Queues batching and retries | https://developers.cloudflare.com/queues/configuration/batching-retries/ |
| CFDOMIG | Cloudflare: Durable Object class changes | https://developers.cloudflare.com/durable-objects/reference/durable-objects-migrations/ |
| CFHYPER | Cloudflare: Hyperdrive query caching | https://developers.cloudflare.com/hyperdrive/concepts/query-caching/ |
| CFCACHE | Cloudflare: default cache behaviour | https://developers.cloudflare.com/cache/concepts/default-cache-behavior/ |
| CFCC | Cloudflare: origin cache control | https://developers.cloudflare.com/cache/concepts/cache-control/ |
| CFORIGIN | Cloudflare: protect your origin server | https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/ |
| CFTUNFW | Cloudflare: Tunnel with firewall | https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-with-firewall/ |
| CFTUNHA | Cloudflare: Tunnel availability | https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-availability/ |
| CFDNS | Cloudflare: proxied DNS records | https://developers.cloudflare.com/dns/manage-dns-records/reference/proxied-dns-records/ |
| CFINSIGHT | Cloudflare: Security Insights | https://developers.cloudflare.com/security/security-insights/ |
| MSDNS | Microsoft: prevent dangling DNS entries | https://learn.microsoft.com/en-us/azure/security/fundamentals/subdomain-takeover |
| CFWAF | Cloudflare: create a custom rule | https://developers.cloudflare.com/waf/custom-rules/create-dashboard/ |
| CFAIGF | Cloudflare: AI Gateway features | https://developers.cloudflare.com/ai-gateway/features/ |
| CFAIGC | Cloudflare: AI Gateway caching | https://developers.cloudflare.com/ai-gateway/features/caching/ |
