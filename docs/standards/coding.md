# Coding

Language-neutral rules for structure, errors, data and calls to other systems.

**Load when:** Writing or reviewing application code. Add the language file as well.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## Structure

### CODE-001 Organise by feature, then by layer

**Must:** Keep a feature's routes, logic, data access and views together. Add only the layers it needs.

- Why: Changes follow features, so related code should sit together.
- Check: Does a typical change stay inside one feature folder?
- Source: courtside, nodebp

### CODE-002 Keep each layer to its job

**Must:** Routes parse and respond, services decide, repositories hold queries, and platform clients talk to outside systems.

- Why: Mixed layers cannot be tested or replaced separately.
- Check: No query outside a repository and no request object inside a service.
- Source: courtside, nodebp, coast

### CODE-003 Keep files small and split by responsibility

**Must:** Aim for 140 lines of source and stop at 160. Never split by line range. Tests, docs, migrations and generated files are exempt.

- Why: Small files are easy to review and fit in a reader's head, or an agent's context.
- Check: A line-count script in the check command.
- Source: courtside, decisions

### CODE-004 Import from the file that owns the symbol

**Must:** No barrel files that only re-export.

- Why: Barrels hide ownership, invite cycles and pull in unused code.
- Check: A rule in the check command refuses re-export files.
- Source: courtside, decisions

### CODE-005 Keep decision logic pure

**Should:** Put calculations and rules in functions that take data and return data, with no network, clock or randomness.

- Why: Pure functions are quick to test and safe to reuse.
- Check: Can the rule be tested without a fake?
- Source: earlier-work, archive

### CODE-006 Name things for what they do, one name each

**Must:** Use the product's own words and never a second name for the same thing.

- Why: Synonyms make readers look for a difference that is not there.
- Check: Search for near-synonyms of new names.
- Source: google-review, coast

### CODE-007 Comment on why, in the present tense

**Must:** Explain a constraint, a quirk or a decision. Leave out names, dates, requests and history.

- Why: Git keeps the history, and stale stories mislead.
- Check: A rule refuses common history patterns, and review covers the rest.
- Source: courtside, decisions, google-review

## Dependencies and configuration

### CODE-008 Pass dependencies in explicitly

**Must:** Give functions their database, clients, configuration and clock. Build the real ones in one place.

- Why: Hidden dependencies force tests to patch modules.
- Check: Only the composition file constructs real clients.
- Source: courtside, archive, coast

### CODE-009 Take the time from an injected clock

**Must:** Never read the system clock inside business logic.

- Why: Tests of deadlines and seasons otherwise depend on the day they run.
- Check: Search for direct clock calls outside the composition file.
- Source: courtside, decisions

### CODE-010 Read configuration once and fail at startup

**Must:** Validate every required value in one module. Refuse to start if one is missing.

- Why: A missing value found mid-request is an outage found late.
- Check: Environment access appears only in the configuration files.
- Source: courtside, nodebp, coast

### CODE-011 Put every outside service behind a port

**Must:** Define the small interface the app needs, implement it once and fake it in tests.

- Why: It keeps vendor detail in one file and lets tests run offline.
- Check: No vendor SDK or URL is used outside the platform folder.
- Source: courtside, decisions, the-standard

### CODE-012 Justify each new runtime dependency

**Should:** Prefer the platform or a few lines of your own. Record what it does, its licence and its upkeep.

- Why: Each package adds supply-chain risk and upgrade work.
- Check: The change explains the dependency, and the owner has agreed.
- Source: courtside

### CODE-013 Keep no request state in shared memory

**Must:** Module-level state is limited to commented caches of answers that are the same for everyone allowed to ask.

- Why: One person's data can leak into another person's request.
- Check: Every module-level variable is a constant or a commented cache.
- Source: courtside, nodebp

## Errors and logs

### CODE-014 Never swallow an error

**Must:** A catch must rethrow, translate, or log and carry on with a comment saying why that is safe.

- Why: Silent failure is found by users, much later.
- Check: A rule refuses empty catch blocks, and review checks each non-fatal case.
- Source: courtside, decisions, earlier-work

### CODE-015 Separate expected failures from faults

**Must:** Expected ones carry a stable code and safe words. Everything else becomes a generic error to the user and a full log entry.

- Why: Users need the next step, and attackers do not need your internals.
- Check: A test asserts that an unexpected error returns no internal detail.
- Source: courtside, nodebp, earlier-work

### CODE-016 Keep the original cause

**Must:** Attach the underlying error when translating it.

- Why: The useful detail is nearly always in the first failure.
- Check: Wrapped errors set a cause.
- Source: courtside, nodebp

### CODE-017 Log one structured event per fact

**Must:** Use JSON with an event name, record ids and an outcome. Log a failure once, where it is handled.

- Why: Prose logs cannot be searched, and duplicates look like more failures.
- Check: Log lines parse as JSON and share the project's field names.
- Source: courtside, nodebp, earlier-work

### CODE-018 Keep secrets and personal content out of logs

**Must:** Leave out tokens, signed links, cookies, request bodies and what people typed.

- Why: Logs are copied widely and kept for a long time.
- Check: A redaction helper is used wherever an error may quote a URL, with a test.
- Source: courtside, decisions, earlier-work

### CODE-031 Page every list from the start

**Must:** Give each list a default and maximum size, a stable sort with a unique tie-breaker and an opaque cursor. A cursor never grants access.

- Why: Adding pages later breaks callers, and offsets skip or repeat rows as data changes.
- Check: Tests cover the size cap, equal sort values and a cursor used by someone else.
- Source: aip-158

### CODE-032 Change a public interface without breaking callers

**Must:** Add optional fields. Do not remove, rename, retype or tighten anything callers use. Clients ignore fields they do not know. Use a new version only when a compatible change is impossible.

- Why: Callers update on their own schedule.
- Check: Compare the old and new schema in CI, and run the previous client's tests against the new version.
- Source: zalando

### CODE-033 Announce when an interface will go away

**Should:** Tell known callers, name the replacement, and send `Deprecation` and `Sunset` headers. Remove it only once use has stopped or the date has passed.

- Why: A silent removal is an outage for someone.
- Check: The reply carries both headers, the sunset is not before the deprecation, and use is measured.
- Source: rfc9745, rfc8594

## Calls to other systems

### CODE-019 Give every outside call a timeout

**Must:** Set it at the client and treat it as a normal failure.

- Why: One slow dependency can otherwise stop everything.
- Check: Search for outbound calls without a timeout.
- Source: courtside, archive

### CODE-020 Retry only what is safe and temporary

**Must:** Use limited attempts, backoff and jitter. Do not retry refusals or invalid input.

- Why: Blind retries multiply load and repeat side effects.
- Check: A test shows that a 4xx refusal is not retried.
- Source: courtside, archive

### CODE-021 Make repeatable steps idempotent

**Must:** Running a job, webhook or retried request twice gives the same result as once.

- Why: Networks and schedulers repeat things.
- Check: A test runs the step twice and compares the state.
- Source: courtside, earlier-work

### CODE-034 Take an idempotency key for costly creates

**Should:** Let the caller send a unique key with payments, orders and messages. Store it with the result, replay that result, and refuse the same key with a different body.

- Why: After a timeout the caller cannot tell whether the first try worked.
- Check: Send the same request twice, at once and later, and see one record and one result.
- Source: idem-key

### CODE-022 Limit sizes and concurrency

**Must:** Cap body size, response size, batch size and parallel calls.

- Why: Unlimited input is an outage waiting for a large file.
- Check: Each entry point has a stated limit and a test just past it.
- Source: courtside, archive

### CODE-023 Treat "already gone" as success when removing

**Should:** Deleting something that no longer exists is finished work.

- Why: Outside systems expire and clean up on their own.
- Check: The client maps not-found to done on delete.
- Source: courtside

### CODE-024 Degrade a part, not the whole

**Should:** If an optional dependency fails, show the page without it and say so.

- Why: Partial service beats an error page.
- Check: A test renders the page with the optional client failing.
- Source: courtside, archive

## Data

### CODE-025 Bind every value in a query

**Must:** Never build SQL from strings. Map sort keys and column names through an allowlist.

- Why: String building is how injection happens.
- Check: A rule or review finds no interpolated values in SQL.
- Source: courtside, decisions, nodebp

### CODE-026 Parse input once, at the edge

**Must:** Validate requests, messages, files and API replies against a schema, then pass typed values inward. Refuse bad input instead of guessing.

- Why: Inner code can then trust its arguments.
- Check: Each entry point names its schema, and a bad field gives a 400 that names it.
- Source: courtside, earlier-work, nodebp

### CODE-027 Group writes that must succeed together

**Must:** Use one transaction or batch.

- Why: Half a change is the hardest state to repair.
- Check: Is there any point between two writes where a crash leaves wrong data?
- Source: courtside

### CODE-035 Claim limited things in one step

**Must:** Use a conditional update or a unique index and check how many rows changed. Never read, decide and then write as separate steps.

- Why: Two requests can both see the last seat as free.
- Check: A test sends competing requests and exactly one succeeds.
- Source: asvs

### CODE-028 Let the database enforce its own rules

**Must:** Use foreign keys, checks and unique indexes for "only one" rules.

- Why: Application checks race each other.
- Check: Each uniqueness or enum rule has a constraint.
- Source: courtside

### CODE-029 Avoid a query per row

**Must:** Fetch related records in one query, within the database's bound-value limit.

- Why: It works in testing and collapses with real volumes.
- Check: A test counts database round trips for list pages and large writes.
- Source: courtside, earlier-work

### CODE-036 Index for the queries you run

**Must:** Index foreign keys and the columns used to filter and sort. Read the query plan for each new query on a table that grows.

- Why: A full scan looks fine with test data and fails with real volume.
- Check: The plan for each hot query uses an index. In SQLite, look for `SEARCH` and not `SCAN`.
- Source: sqlite-eqp, sqlite-fk

### CODE-037 Make SQLite check column types

**Should:** Declare new tables `STRICT` where the engine supports it.

- Why: By default SQLite will store text in a number column.
- Check: Insert text into an integer column and expect an error.
- Source: sqlite-strict

### CODE-030 Store times in UTC and convert at the edge

**Should:** Keep one module for zone conversion. Label any value kept as local wall time.

- Why: Mixed conventions cause errors that show up twice a year.
- Check: Conversion calls appear in one module.
- Source: courtside

### CODE-038 Keep money exact

**Must:** Store whole minor units or a decimal type, with the currency beside it. Round in one named place and never use floating point.

- Why: Binary fractions cannot hold most cents, so totals drift.
- Check: Tests cover splitting an amount, tax rounding and a currency with no cents.
- Source: py-decimal, practice

### CODE-039 Give every cache a key, a lifetime and a way to clear it

**Must:** Put the tenant, the permissions and every input that changes the answer in the key. Say how stale the answer may be.

- Why: A missing part of the key shows people the wrong data.
- Check: Tests change each input and see a new answer, and the app still works with an empty cache.
- Source: practice

## Where sources disagreed

- Shared code: some guides extract early. CORE-007 waits for a second real use.
- File size: no outside guide sets the same cap. CODE-003 uses the owner's 140 and 160 lines.

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| nodebp | Node.js best practices | https://github.com/goldbergyoni/nodebestpractices | 2026-12-26 |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| decisions | Decisions development standards and agent rules | private repository | 2026-12-26 |
| earlier-work | Notes from the owner's earlier projects (general principles only) | private repository | 2026-12-26 |
| archive | Owner's skills archive: TypeScript, Python, resilience, review and planning notes (general principles only) | private archive | 2026-12-26 |
| google-review | Google engineering practices: code review | https://github.com/google/eng-practices | 2026-12-26 |
| the-standard | The Standard by Hassan Habib | https://github.com/hassanhabib/The-Standard | 2026-12-26 |
| aip-158 | Google AIP-158: pagination | https://google.aip.dev/158 | 2026-12-26 |
| zalando | Zalando RESTful API guidelines | https://github.com/zalando/restful-api-guidelines | 2026-12-26 |
| rfc9745 | RFC 9745: Deprecation header | https://www.rfc-editor.org/rfc/rfc9745 | 2026-12-26 |
| rfc8594 | RFC 8594: Sunset header | https://www.rfc-editor.org/rfc/rfc8594 | 2026-12-26 |
| idem-key | IETF draft 07: Idempotency-Key header (not a final standard) | https://www.ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-07.txt | 2026-12-26 |
| asvs | OWASP Application Security Verification Standard 5.0 | https://github.com/OWASP/ASVS/tree/master/5.0 | 2026-12-26 |
| sqlite-eqp | SQLite: EXPLAIN QUERY PLAN | https://www.sqlite.org/eqp.html | 2026-12-26 |
| sqlite-fk | SQLite: foreign key support | https://www.sqlite.org/foreignkeys.html | 2026-12-26 |
| sqlite-strict | SQLite: STRICT tables | https://www.sqlite.org/stricttables.html | 2026-12-26 |
| py-decimal | Python: decimal | https://docs.python.org/3/library/decimal.html | 2026-12-26 |
| practice | Catalogue author's engineering judgement, not taken from a listed source | no external source | 2026-12-26 |
