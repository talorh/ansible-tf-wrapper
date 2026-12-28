# Python

Rules for Python scripts, tools and services.

**Load when:** Writing or reviewing `.py` files or a `pyproject.toml`. Read coding.md as well.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## Project setup

### PY-001 Use a supported Python and pin it

**Must:** Record the version in `.python-version` and `requires-python`. Check its support date when planning.

- Why: Unpinned versions differ between machines, and old ones stop getting fixes.
- Check: Both files exist and agree with CI.
- Source: rmorison, archive

### PY-002 Manage dependencies with uv and a lock file

**Must:** Declare them in `pyproject.toml`, commit `uv.lock` and install with `uv sync --locked`.

- Why: The same inputs then give the same environment everywhere.
- Check: `uv lock --check` passes in CI.
- Source: rmorison, archive, tob-python

### PY-003 Keep tool settings in pyproject.toml

**Must:** Configure ruff, the type checker and pytest there.

- Why: One file is easier to find and copy.
- Check: No stray `setup.cfg`, `.flake8` or `mypy.ini`.
- Source: rmorison

### PY-004 Use the src layout for anything installed

**Should:** Put the package in `src/<name>/`. A repository of scripts can keep one top-level package.

- Why: Tests then run against the installed package, not whatever is in the folder.
- Check: Tests import the package without path tricks.
- Source: rmorison

### PY-005 Declare dependencies inside one-file scripts

**Should:** Use inline script metadata and run it with `uv run`.

- Why: The script carries what it needs.
- Check: It runs on a clean machine with only uv present.
- Source: tob-python

## Checks

### PY-006 Format and lint with ruff

**Must:** Run `ruff format --check` and `ruff check`. Start with a wide rule set and record why any rule is off.

- Why: One quick tool replaces several.
- Check: Both commands run in the check command and CI.
- Source: rmorison, archive, tob-python

### PY-007 Type every public function and check it

**Must:** Annotate parameters and returns, and run one type checker in CI.

- Why: Annotations nobody checks become wrong.
- Check: The type checker passes with no blanket ignores.
- Source: archive, rmorison, google-py

### PY-008 Use modern type syntax

**Should:** Write `X | None` and `list[str]`.

- Why: It is shorter and needs no imports.
- Check: Ruff's `UP` rules.
- Source: archive, google-py

### PY-009 Test with pytest

**Must:** Use plain asserts, fixtures for setup and parametrised cases.

- Why: Failures read clearly, and setup stays reusable.
- Check: `uv run pytest` passes from a clean checkout.
- Source: archive, rmorison

### PY-027 Make pytest strict

**Should:** On pytest 9 or later set `strict = true`, and turn warnings into errors with named exceptions. Pin pytest, as strict mode can gain checks.

- Why: Misspelt markers and ignored warnings hide tests that no longer check anything.
- Check: A misspelt marker and a new deprecation warning each fail the run.
- Source: pytest-docs

## Code

### PY-010 Do nothing on import

**Must:** Put script work in `main()` behind `if __name__ == "__main__":`.

- Why: Importing for a test should not run the program.
- Check: Import the module in a shell and nothing happens.
- Source: google-py

### PY-011 Never use a mutable default argument

**Must:** Default to `None` and create the value inside.

- Why: The same list or dict is shared by every call.
- Check: Ruff rule `B006`.
- Source: google-py

### PY-012 Catch specific exceptions

**Must:** No bare `except:`. A broad catch belongs only at the program's edge, where it logs and exits or rethrows.

- Why: Broad catches hide typing errors and interrupts.
- Check: Ruff rules `E722` and `BLE001`.
- Source: google-py

### PY-013 Chain exceptions when translating

**Must:** Use `raise NewError(...) from err`.

- Why: It keeps the original traceback.
- Check: Ruff rule `B904`.
- Source: google-py

### PY-014 Do not use assert for runtime checks

**Must:** Raise a proper exception. Keep `assert` for tests.

- Why: Asserts disappear when Python runs with `-O`.
- Check: Ruff rule `S101`, with tests exempt.
- Source: google-py

### PY-015 Use context managers for resources

**Must:** Open files, connections and locks with `with`.

- Why: They close on every path, including errors.
- Check: Ruff rule `SIM115` covers files, and review covers the rest.
- Source: google-py

### PY-025 Run async tasks in a group

**Must:** Use `asyncio.TaskGroup`. If a task must outlive its caller, keep a reference and handle its error.

- Why: The event loop holds only weak references, so a loose task can vanish midway.
- Check: Ruff rule RUF006 is on, and a test shows one failed task cancels the rest.
- Source: py-asyncio, ruff-rules

### PY-026 Do not block the event loop

**Must:** In async code use async clients, or move blocking work to `asyncio.to_thread`. Put `asyncio.timeout` around outside waits.

- Why: One blocking call stops every other task.
- Check: Ruff's `ASYNC` rules are on and pass.
- Source: py-asyncio, ruff-rules

### PY-016 Pass structured data as dataclasses or models

**Should:** Use a frozen dataclass inside, and a validating model at the edge.

- Why: Loose dictionaries fail far from the mistake.
- Check: Do functions take or return dictionaries with known keys?
- Source: coast, archive

### PY-017 Use timezone-aware datetimes

**Must:** Call `datetime.now(tz=UTC)` in one place and pass the time in.

- Why: Naive times compare and convert wrongly.
- Check: Ruff's `DTZ` rules.
- Source: courtside

### PY-018 Use pathlib and name the encoding

**Should:** Work with `Path`, and pass `encoding="utf-8"` when opening text.

- Why: String paths and platform defaults break elsewhere.
- Check: Ruff's `PTH` rules, and `PLW1514` with preview rules on.
- Source: tob-python

### PY-019 Log through logging, print only for output

**Should:** Use a module logger, lazy arguments and stderr for diagnostics.

- Why: Callers can then control and capture it.
- Check: Ruff rules `T201` and `G004`.
- Source: google-py

## Safety

### PY-020 Run commands with an argument list

**Must:** Pass a list to `subprocess.run` with `check=True` and a timeout. Never use `shell=True` with outside input.

- Why: A shell turns data into commands.
- Check: Ruff rules `S602` and `PLW1510`.
- Source: coast

### PY-021 Never load untrusted data with code-running parsers

**Must:** Do not use `eval`, `exec`, `pickle` or `yaml.load` on it. Use `json` or `yaml.safe_load`.

- Why: These run whatever the data says.
- Check: Ruff rules `S301`, `S307` and `S506`.
- Source: coast

### PY-028 Unpack archives with the data filter

**Must:** Pass `filter="data"` to `tarfile`, unpack into a new folder and still check size and names.

- Why: Older Python versions trust paths and links in the archive.
- Check: A test archive with a `../` path is refused.
- Source: py-tarfile

### PY-029 Use secrets for tokens

**Must:** Generate tokens and codes with `secrets`, and compare them with `secrets.compare_digest`. Never use `random`.

- Why: `random` can be predicted.
- Check: Ruff rule S311 is on, and any exception has a reason.
- Source: py-secrets

### PY-022 Set a timeout and keep TLS checks on for HTTP

**Must:** Pass a timeout on every request and never set `verify=False`.

- Why: Some clients wait forever by default, and unchecked TLS is no protection.
- Check: Ruff rules `S113` and `S501`.
- Source: coast, archive

### PY-023 Bind SQL parameters

**Must:** Never format values into a query.

- Why: Formatting is injection.
- Check: Ruff rule `S608`.
- Source: coast

### PY-024 Run Python on untrusted files in isolated mode

**Must:** Use `python -I`, keep the script in another folder and pass the path as an argument.

- Why: Python can otherwise import a planted module from the working folder.
- Check: The command uses `-I` and does not run inside the untrusted folder.
- Source: py-cmdline

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| rmorison | Engineering standards by Rod Morison | https://github.com/rmorison/engineering-standards | 2026-12-26 |
| archive | Owner's skills archive: TypeScript, Python, resilience, review and planning notes (general principles only) | private archive | 2026-12-26 |
| tob-python | Trail of Bits modern-python skill | https://github.com/trailofbits/skills/tree/main/plugins/modern-python | 2026-12-26 |
| google-py | Google Python style guide | https://github.com/google/styleguide/blob/gh-pages/pyguide.md | 2026-12-26 |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| py-cmdline | Python command line documentation | https://docs.python.org/3/using/cmdline.html | 2026-12-26 |
| py-asyncio | Python: coroutines and tasks | https://docs.python.org/3/library/asyncio-task.html | 2026-12-26 |
| ruff-rules | Ruff rules | https://docs.astral.sh/ruff/rules/ | 2026-12-26 |
| pytest-docs | pytest documentation | https://docs.pytest.org/en/stable/ | 2026-12-26 |
| py-tarfile | Python: tarfile | https://docs.python.org/3/library/tarfile.html | 2026-12-26 |
| py-secrets | Python: secrets | https://docs.python.org/3/library/secrets.html | 2026-12-26 |
