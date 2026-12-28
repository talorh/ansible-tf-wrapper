# Testing

What to test, at which level, and how to keep tests trustworthy.

**Load when:** Adding or changing behaviour, fixing a bug or reviewing tests.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## Approach

### TEST-001 Ship tests with the behaviour

**Must:** Code and its tests go in the same change.

- Why: Tests promised for later rarely arrive.
- Check: Does the diff change behaviour without changing a test?
- Source: courtside, google-review, microsoft

### TEST-002 Start a bug fix with a failing test

**Must:** Reproduce the fault, watch the test fail for the right reason, then fix it.

- Why: It proves the cause and stops the fault returning.
- Check: The test fails with the fix reverted.
- Source: courtside, decisions

### TEST-003 Test what a user would notice and an attacker would try

**Must:** Choose cases by risk, not by function count.

- Why: These are the failures that matter.
- Check: Each feature has at least one misuse case.
- Source: decisions, node-testing

### TEST-004 Put most effort into component tests

**Should:** Drive the real router and database with outside services faked. Add unit tests for dense logic and a few end-to-end tests.

- Why: This level covers real wiring and still runs in seconds.
- Check: Do route tests go through the real router?
- Source: node-testing, courtside

### TEST-005 Test behaviour through the public surface

**Must:** Do not assert on private functions or call order.

- Why: Tests tied to internals fail on every tidy-up.
- Check: Would a pure refactor break this test?
- Source: js-testing, node-testing, archive

### TEST-006 Never weaken a test to make it pass

**Must:** Do not delete, skip or loosen it unless the requirement changed, and then say so.

- Why: The failure is information.
- Check: Review every removed assertion, skip and widened match.
- Source: coast

## Writing tests

### TEST-007 Name the behaviour in plain English

**Must:** State the situation and the expected result as a sentence.

- Why: A failure report should make sense without opening the file.
- Check: Read only the names. Do they describe the feature?
- Source: courtside, js-testing

### TEST-008 Arrange, act, assert

**Should:** Keep the three parts visible, with one action per test.

- Why: The reader finds the point at once.
- Check: Can you point to the single action?
- Source: js-testing, nodebp

### TEST-009 Give each test its own data

**Must:** Create what it needs inside the test or a small helper. Share only reference data.

- Why: Shared records make tests depend on order.
- Check: Tests pass alone, in any order and in parallel.
- Source: js-testing, nodebp

### TEST-030 Run tests in random order

**Should:** Shuffle them in CI and print the seed.

- Why: A fixed order hides tests that depend on each other.
- Check: Repeat a failing run with its seed and see the same failure.
- Source: pytest-docs

### TEST-010 Use realistic, invented data

**Should:** Use plausible names, lengths and characters, with no real people.

- Why: "foo" misses the faults that real input finds.
- Check: Fixtures include long, accented and awkward values.
- Source: js-testing, courtside

### TEST-011 Freeze time and randomness

**Must:** Inject the clock and any random source.

- Why: Otherwise tests fail on particular days.
- Check: Run the suite with a different system date.
- Source: courtside, node-testing

### TEST-012 Never sleep to wait

**Must:** Wait for the condition or drive a fake clock.

- Why: Sleeps are both slow and unreliable.
- Check: Search tests for sleeps and fixed delays.
- Source: js-testing, node-testing

### TEST-013 Keep snapshots small and inline

**Should:** Assert the fields that matter.

- Why: Large snapshots are approved without reading.
- Check: Can a reviewer read the whole snapshot?
- Source: js-testing

### TEST-014 Table-test rules and boundaries

**Should:** Cover empty, one, many, the limit and just past it. Use property tests for parsers and round trips.

- Why: Faults gather at the edges.
- Check: Each limit has a test on both sides.
- Source: js-testing, earlier-work

## Dependencies

### TEST-015 Block the network in tests

**Must:** Refuse all outbound calls by default and allow only what a test fakes.

- Why: Live calls are slow, flaky and sometimes harmful.
- Check: The suite passes offline.
- Source: node-testing, earlier-work

### TEST-016 Fake at the port, do not patch modules

**Must:** Keep one fake per outside service and pass it in.

- Why: Module mocks bind tests to file layout.
- Check: Search for `vi.mock` and `jest.mock`.
- Source: courtside, decisions, archive

### TEST-017 Use the real schema and a real database engine

**Must:** Apply every migration to the test database. Note any production limits the stand-in does not model.

- Why: Hand-made schemas drift from the real one.
- Check: The test helper reads the migrations folder.
- Source: courtside, node-testing

### TEST-018 Test the ways a dependency fails

**Must:** Cover timeout, error status, malformed reply, empty reply and already gone.

- Why: The unhappy path is the one nobody sees by hand.
- Check: Each client has a test for each case.
- Source: earlier-work, node-testing

### TEST-019 Record fixtures from real replies and refresh them on purpose

**Should:** Store a cleaned copy, and update it in its own change.

- Why: Invented replies match the code, not the service.
- Check: Fixtures note their source and date.
- Source: earlier-work

### TEST-031 Check contracts between services you own

**Should:** Where two parts deploy separately, record what the caller relies on and check it against the provider before release.

- Why: Both suites can pass while each side believes something different.
- Check: Remove a field the caller uses and see the provider's build fail.
- Source: microsoft

## Security and data

### TEST-020 Test every role from just below

**Must:** For each protected action, prove the next lower role is refused.

- Why: Permission faults are invisible to people who have permission.
- Check: Each route's lowest role has a 403 or 404 test.
- Source: courtside

### TEST-021 Prove tenants cannot reach each other

**Must:** Use two tenants with one of everything, and run every route as each against the other's ids. A new route must fail the suite until it is listed.

- Why: One missing filter exposes everyone.
- Check: The isolation suite compares its table with the router.
- Source: courtside

### TEST-022 Test the refusals

**Must:** Cover forged tokens, expired sessions, cross-site posts, oversized bodies and unsafe URLs.

- Why: A guard is unproven until it refuses something.
- Check: Each guard has at least one test that expects refusal.
- Source: earlier-work, courtside

### TEST-023 Assert side effects as well as replies

**Should:** Check stored state, outbound calls, queued messages and logs, and that nothing else changed.

- Why: A correct reply can hide a wrong write.
- Check: Does the test look beyond the response?
- Source: node-testing, nodebp

### TEST-024 Run repeatable jobs twice

**Must:** Assert that the second run changes nothing.

- Why: Schedulers and queues deliver more than once.
- Check: Each job and webhook handler has such a test.
- Source: courtside, node-testing

## Browser and release

### TEST-025 Keep end-to-end tests few and focused

**Should:** Cover the journeys that would hurt most if broken, on the browsers people use.

- Why: They are the slowest and flakiest tests.
- Check: Each one maps to a named user journey.
- Source: courtside, js-testing

### TEST-032 Scan pages for accessibility, then check by hand

**Must:** Run an automated scan on each main page and state. Add a keyboard and screen reader pass for new journeys.

- Why: A scan finds only some problems.
- Check: The scan runs in CI, and the change records what was checked by hand.
- Source: playwright

### TEST-026 Find elements by role, label or test id

**Should:** Do not select by styling class or position.

- Why: Styling changes should not break behaviour tests.
- Check: Search browser tests for class selectors.
- Source: js-testing

### TEST-033 Wait with the assertion, not before it

**Must:** In browser tests await an assertion that retries, such as `await expect(locator).toBeVisible()`. Fake other companies' pages.

- Why: A one-off check reads the page before it is ready.
- Check: No test asserts on `await locator.isVisible()`, and a failed CI run keeps its trace.
- Source: playwright

### TEST-027 Serve the production security policy in browser tests

**Must:** Run pages with the same Content Security Policy as production.

- Why: A blocked script otherwise first fails for users.
- Check: The test server sends the app's own header.
- Source: courtside

### TEST-028 Treat a flaky test as a fault

**Must:** Find the cause at once. Do not add automatic retries to hide it.

- Why: People stop believing a suite that cries wolf.
- Check: Retries are off or reported, and flakes have an owner.
- Source: practice

### TEST-029 Read coverage for gaps, not for a score

**Should:** Look at what is untested. Use mutation testing on critical logic.

- Why: Covered lines can have no assertions.
- Check: Did the review look at uncovered branches in changed files?
- Source: js-testing

### TEST-034 Load test against a stated target

**Should:** Before a launch or a large change, test expected load, then peak, then a long run. Use a test environment you own, and set the pass mark first.

- Why: Limits in pools, plans and queues show only under load.
- Check: The result gives the load, slowest 5 per cent, error rate and first limit reached.
- Source: microsoft

## Where sources disagreed

- Database: Node.js testing best practices prefers the production database engine in a container. Courtside runs D1's schema on SQLite in memory and tests the limits separately, so TEST-017 allows a stand-in with its gaps noted.

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| google-review | Google engineering practices: code review | https://github.com/google/eng-practices | 2026-12-26 |
| microsoft | Microsoft code-with engineering playbook | https://github.com/microsoft/code-with-engineering-playbook | 2026-12-26 |
| decisions | Decisions development standards and agent rules | private repository | 2026-12-26 |
| node-testing | Node.js testing best practices | https://github.com/goldbergyoni/nodejs-testing-best-practices | 2026-12-26 |
| js-testing | JavaScript testing best practices | https://github.com/goldbergyoni/javascript-testing-best-practices | 2026-12-26 |
| archive | Owner's skills archive: TypeScript, Python, resilience, review and planning notes (general principles only) | private archive | 2026-12-26 |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| nodebp | Node.js best practices | https://github.com/goldbergyoni/nodebestpractices | 2026-12-26 |
| earlier-work | Notes from the owner's earlier projects (general principles only) | private repository | 2026-12-26 |
| practice | Catalogue author's engineering judgement, not taken from a listed source | no external source | 2026-12-26 |
| pytest-docs | pytest documentation | https://docs.pytest.org/en/stable/ | 2026-12-26 |
| playwright | Playwright: best practices and accessibility testing | https://playwright.dev/docs/best-practices | 2026-12-26 |
