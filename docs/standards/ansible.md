# Ansible

Roles, playbooks and inventories for configuring hosts.

**Load when:** a task touches Ansible roles, playbooks, inventories, collections or Molecule tests.

## Project layout

### ANS-032 Use the standard project layout

**Must:** Lay out every project like this, with `group_vars/` and `host_vars/` at the root beside `site.yml`, never under `inventory/`.

```text
/
├── site.yml
├── group_vars/<group>.yml
├── host_vars/<host>.yml
├── inventory/hosts.yml
├── roles/<role>/
└── collections/requirements.yml
```

- Why: One layout for every project means people and tools know where a value lives. Ansible reads variables beside the playbook as well as beside the inventory, and the playbook's copy wins, so having both hides values.
- Check: `site.yml`, `inventory/hosts.yml` and `collections/requirements.yml` exist, and `inventory/group_vars` and `inventory/host_vars` don't.
- Source: USER, ANSLAYOUT, ANSINV

### ANS-033 Keep every playbook at the root

**Must:** Put any playbook besides `site.yml` next to it, and don't use a `playbooks/` folder.

- Why: Ansible looks for `group_vars`, `host_vars` and `roles` beside the playbook. One in a subfolder silently misses the root variables, even when a root playbook imports it.
- Check: Search subfolders for files with a `hosts:` play. Only Molecule scenarios should have one.
- Source: ANSLAYOUT, ANSINV, TESTED

### ANS-034 Point commands without a playbook at the root

**Must:** Commit an `ansible.cfg` that sets `inventory`, `roles_path`, `collections_path` and `playbook_dir = .`, and run from the root.

- Why: `ansible` and `ansible-inventory` have no playbook, so from another folder they miss the root variables without a warning. `--playbook-dir` does the same job for one command.
- Check: `ansible-inventory --host <host>` shows a value from `group_vars/`.
- Source: ANSINV, ANSCFG, TESTED

### ANS-035 Give each environment its own inventory file

**Must:** Add `inventory/<environment>.yml` beside `hosts.yml`, wrap its groups in a group named after the environment, and put the differences in `group_vars/<environment>.yml`. Pass one file with `-i`, never the whole folder.

- Why: This keeps one set of variables at the root. Loading the folder merges the environments, and a production host can then take staging values.
- Check: `ansible-inventory -i inventory/<environment>.yml --graph` lists only that environment's hosts.
- Source: ANSTIPS, TESTED

### ANS-036 Use the standard role layout

**Must:** Use these folders in a role and leave out the ones it doesn't need.

```text
roles/<role>/
├── README.md
├── defaults/main.yml          inputs people may change
├── vars/main.yml              constants, with __<role>_ names
├── meta/main.yml              supported platforms
├── meta/argument_specs.yml    type and description of each input
├── tasks/main.yml             imports only
├── handlers/main.yml
├── templates/<name>.j2
├── files/
└── molecule/default/          converge.yml, verify.yml, molecule.yml
```

- Why: Ansible loads `main.yml` from these folders by name, and readers know where to look.
- Check: Compare the role with the tree.
- Source: ANSROLE, RHGPA, CDA

## Structure

### ANS-001 Give each role one outcome

**Must:** Design a role around one result and keep the playbook to a mapping of hosts to roles.

- Why: Small roles are easier to test and reuse.
- Check: Can the role be described in one sentence?
- Source: RHGPA

### ANS-002 Keep tasks/main.yml as an index

**Should:** Make it a short list of imports, with files named after what they do.

- Why: A reader can find a step without scrolling through everything.
- Check: Does `main.yml` hold more than imports and checks?
- Source: CDA

### ANS-003 Name every task with a verb

**Must:** Start names with a capital and a verb, and put any variable at the end.

- Why: Names are what people see when a run fails.
- Check: `ansible-lint` name rules pass.
- Source: CDA, ANSLINT

### ANS-004 Use full module names

**Must:** Write `ansible.builtin.copy`, not `copy`.

- Why: A short name can resolve to a different collection.
- Check: `ansible-lint` FQCN rule passes.
- Source: CDA, ANSLINT

### ANS-005 Keep long configuration in templates

**Should:** Put config files in `templates/` with a managed-by note.

- Why: Inline blocks are hard to read and compare.
- Check: Search tasks for long multi-line `content:` values.
- Source: CDA

### ANS-006 Keep platform differences together

**Should:** Load platform variables and task files by OS family in one place.

- Why: Scattered conditions are easy to miss when adding a platform.
- Check: Search for `ansible_facts['distribution']` outside that place.
- Source: CDA, RHGPA

### ANS-037 Import by default, include when it must be dynamic

**Should:** Use `import_tasks` and `import_role` for fixed content. Use `include_*` for loops or file names known only at run time, with an absolute `{{ role_path }}` path.

- Why: Imported tasks show up in `--list-tasks` and take tags. A tag on an include doesn't reach the tasks inside it.
- Check: Each `include_*` has a loop, a condition on an earlier result or a variable file name.
- Source: ANSREUSE, RHGPA, TESTED

### ANS-038 Make each tag safe on its own

**Should:** Tag whole roles or a complete purpose, prefix role tags with the role name, and document them. Add `apply` when tagging an include.

- Why: A tag that only works with others can leave a host half configured.
- Check: Run each documented tag alone on a test host.
- Source: RHGPA, ANSTAGS

### ANS-056 List roles in the playbook

**Should:** Put the roles a host needs in the playbook, in order, and keep `dependencies` in `meta/main.yml` empty.

- Why: A dependency runs before the role that names it, so the playbook no longer shows what will change.
- Check: Search `roles/*/meta/main.yml` for `dependencies` with entries.
- Source: ANSROLE, PRACTICE

## Variables and inventory

### ANS-007 Prefix role variables

**Must:** Start public variables with the role name and internal ones with two underscores.

- Why: Ansible variables share one namespace.
- Check: `ansible-lint` variable naming passes.
- Source: RHGPA, CDA

### ANS-008 Declare inputs in argument_specs

**Must:** List every public input in `meta/argument_specs.yml` with type, description and choices.

- Why: Ansible then checks inputs before the role starts (ansible-core 2.11 or later).
- Check: Pass a wrong type and expect an early failure.
- Source: ANSARG, CDA

### ANS-009 Give optional inputs a default

**Must:** Set defaults in `defaults/main.yml` and leave required inputs undefined but declared.

- Why: People can see what may be changed in one file.
- Check: Compare defaults, argument specs and README.
- Source: RHGPA, CDA

### ANS-010 Assert only what the spec can't say

**Should:** Use `assert` for cross-field and format rules, with a helpful message.

- Why: Repeating type checks creates two sources of truth.
- Check: Does each assert cover something the spec can't?
- Source: CDA

### ANS-011 Keep the inventory for data

**Must:** Put hosts and groups in `inventory/`, their values in `group_vars/` and `host_vars/`, and no logic in either.

- Why: One clear source of truth avoids surprise overrides.
- Check: `ansible-inventory --list` shows the expected value.
- Source: RHGPA

### ANS-012 Avoid extra vars for desired state

**Should:** Keep lasting settings in `group_vars/` or `host_vars/`, not in `-e` on the command line.

- Why: Extra vars override everything and leave no record.
- Check: Search runbooks for `-e`.
- Source: RHGPA

### ANS-039 Set each variable at one level

**Must:** Use role defaults for the fallback, then one of `group_vars/all.yml`, a group file or a host file. Keep `vars/main.yml` for constants, and don't use `set_fact` to change an input.

- Why: Ansible has 22 levels of precedence. A child group beats its parent, role vars beat the inventory, and `set_fact` lasts for the rest of the run.
- Check: Search for each variable name. It is set once outside `defaults/`, apart from real host or environment differences.
- Source: ANSVARS, RHGPA

### ANS-040 Stop when the inventory doesn't load

**Must:** Set `any_unparsed_is_failed = true` under `[inventory]` in `ansible.cfg`.

- Why: By default a mistyped `-i` path only warns, matches no hosts and exits 0, so CI reports success.
- Check: Run with a missing inventory file and expect a non-zero exit.
- Source: ANSCFG, TESTED

### ANS-041 Use inventory plugins for cloud hosts

**Should:** Put the plugin's config file in `inventory/`, build groups from tags, and pin the collection it comes from. Don't write inventory scripts.

- Why: A hand-kept list goes out of date. Ansible recommends plugins over scripts.
- Check: `ansible-inventory --graph` shows the expected groups, and their names match files in `group_vars/`.
- Source: ANSTIPS, ANSDYN

### ANS-042 Keep group names out of roles

**Should:** Pass host lists or a group name in as a role variable.

- Why: A fixed group name ties the role to one inventory and allows only one cluster in it.
- Check: Search roles for `groups['` with a literal name.
- Source: RHGPA

### ANS-043 Write conditions that return true or false

**Must:** Use an explicit test such as `x | length > 0`, and cast numbers and booleans from outside with `int` or `bool`.

- Why: From ansible-core 2.19 a condition that returns a string or list is an error. Values from `-e key=value` are always strings.
- Check: Run without `ALLOW_BROKEN_CONDITIONALS` and get no conditional errors.
- Source: ANSPORT219, RHGPA

### ANS-044 Read facts through ansible_facts

**Must:** Write `ansible_facts['os_family']`, not `ansible_os_family`. Turn fact gathering off or narrow it where a play doesn't need it.

- Why: The short names are deprecated and turn off by default in ansible-core 2.24. Gathering facts slows every host.
- Check: Run with `ANSIBLE_INJECT_FACT_VARS=false`.
- Source: ANSPORT220, RHGPA

## Safe repeated runs

### ANS-013 Report no changes on a second run

**Must:** Make every role idempotent.

- Why: False changes hide real ones and restart services for nothing.
- Check: Run twice; the second reports `changed=0`.
- Source: RHGPA, CDA

### ANS-014 Prefer modules to commands

**Must:** Use a module where one exists, and `command` before `shell`.

- Why: Modules know the current state and support check mode.
- Check: `ansible-lint` command rules pass.
- Source: CDA, ANSLINT

### ANS-015 Define change and failure for commands

**Must:** Set `changed_when`, plus `creates` or `removes` where they apply, and a precise `failed_when`.

- Why: Ansible can't tell what a command did.
- Check: `ansible-lint` no-changed-when passes.
- Source: CDA, ANSLINT

### ANS-016 Support check mode

**Must:** Make `--check` succeed on a configured host without false changes.

- Why: It is the preview people rely on before a change.
- Check: Run `--check --diff` after a normal run.
- Source: RHGPA, CDA

### ANS-017 Never ignore errors

**Must:** Handle the exact expected failure instead of using `ignore_errors`.

- Why: It hides failures you didn't expect.
- Check: Search for `ignore_errors`.
- Source: CDA

### ANS-018 Restart through handlers

**Should:** Notify a uniquely named handler when configuration changes. Add `meta: flush_handlers` before a task that needs the restarted service.

- Why: Services restart once and only when needed. Handlers share one namespace, and by default they run after the tasks finish.
- Check: Change nothing and confirm no restart.
- Source: ANSLINT, ANSHAND

### ANS-019 Roll out in batches

**Should:** Use `serial` and `max_fail_percentage` on shared services, with a health check between batches.

- Why: A bad change then stops before it reaches every host. The limit must be exceeded, not met: to stop at 2 failures in 4, set 49.
- Check: Does the play set `serial` and test health?
- Source: PRACTICE, ANSERR, ANSSTRAT

### ANS-045 Restart services even when a later task fails

**Should:** Set `force_handlers: true` on plays that change service config, or flush handlers in a `rescue`.

- Why: Otherwise a later failure skips the handler. The next run sees no change, so the service keeps its old config.
- Check: Fail a task after the config change and confirm the handler still ran.
- Source: ANSERR, TESTED

### ANS-046 Fail again after a rescue

**Must:** Use `block` and `rescue` to clean up or roll back, then end the `rescue` with `ansible.builtin.fail` unless the host really recovered.

- Why: A successful rescue counts as success, so it doesn't trigger `max_fail_percentage` and the rollout carries on.
- Check: Force the failure and check the play recap.
- Source: ANSBLOCK

### ANS-047 Run shared steps once, on purpose

**Must:** With `serial`, guard a one-time step with `when: inventory_hostname == ansible_play_hosts_all[0]`, not `run_once` alone. Set `throttle: 1` when many hosts change one delegated file.

- Why: `run_once` runs once per batch, and delegated tasks still run in parallel and overwrite each other.
- Check: Run with `serial: 1` on two hosts and count the runs.
- Source: ANSSTRAT, ANSDEL, TESTED

### ANS-048 Put a limit on every wait

**Should:** Use `until` with `retries` and `delay`, or `async` with a time limit, rather than a fixed pause.

- Why: A pause is either too short or wasted. A task with no limit can hang the whole run.
- Check: Search for `ansible.builtin.pause`, and for `until` without `retries`.
- Source: ANSASYNC

### ANS-049 Pass lists to modules and label loops

**Should:** Give package modules the whole list. In other loops set `loop_control.label`, and set `loop_var` in task files that are included in a loop.

- Why: One call is faster than many, labels keep output short, and nested loops overwrite `item`.
- Check: Search for package tasks with `loop`.
- Source: ANSLOOP, RHGPA

### ANS-050 Set owner, mode and validation on files

**Must:** Set `owner`, `group` and a quoted `mode` on files you create, and use `validate` where the module and program support it.

- Why: Defaults depend on the host. A broken sudoers or web server file can lock you out or stop the service.
- Check: `ansible-lint` risky-file-permissions passes, and a bad template stops before it replaces the file.
- Source: ANSLINT, ANSRISKY, CDA

### ANS-054 State what you want in every task

**Should:** Set `state` on every module that has it, even when the default is right.

- Why: Defaults differ between modules, so a reader can't tell what the task does.
- Check: Read new tasks for modules with a `state` option and no value.
- Source: ANSTIPS

### ANS-055 Mark files Ansible manages

**Must:** Start each template with `{{ ansible_managed | comment }}` where the format allows comments, and leave out dates and times.

- Why: It warns people that a manual edit will be overwritten. A timestamp changes the file on every run.
- Check: Search `templates/` for files without the line, and run the role twice.
- Source: RHGPA

## Secrets and trust

### ANS-020 Encrypt secrets at rest

**Must:** Use Ansible Vault or an external secret store, and keep the vault password out of the repo. Use a separate vault ID for each environment.

- Why: Variable files are widely read and copied.
- Check: A pre-commit check rejects plain-text secrets.
- Source: ANSVAULT, CDA

### ANS-051 Encrypt values, not whole variable files

**Should:** Put `vault_<name>: !vault` in the same `group_vars/<group>.yml`, made with `ansible-vault encrypt_string`, and point the plain variable at it: `db_password: "{{ vault_db_password }}"`.

- Why: Names stay searchable, the file keeps its place in the layout, and lint can read it. These values can't be changed with `ansible-vault rekey`, so encrypt them again when you rotate.
- Check: `yamllint --strict` passes and searching for a secret's name finds where it is set.
- Source: ANSTIPS, ANSVAULT, TESTED

### ANS-021 Hide secret task output

**Must:** Set `no_log: true` on tasks that read or write secrets, add `diff: false` to templates that hold them, and don't loop over secret data.

- Why: Task results and `--diff` can print them. The masking added in ansible-core 2.22 covers only values Ansible knows are secret, not encoded copies.
- Check: Run with a test secret and search the output.
- Source: ANSLOG, ANSCHECK, ANSPORT222, CDA

### ANS-022 Keep secrets out of commands and environment

**Must:** Pass secrets in root-only files or service credentials.

- Why: Process lists and start-up logs can expose them.
- Check: Inspect the running process and its logs.
- Source: CDA

### ANS-023 Verify what you download

**Must:** Check a pinned checksum or signature for binaries and repository keys.

- Why: A changed download would run with high privileges.
- Check: Alter the checksum and expect the role to stop.
- Source: CDA

### ANS-024 Keep host key checking on

**Must:** Leave `host_key_checking` enabled and manage known hosts.

- Why: Turning it off accepts an impostor host.
- Check: Read `ansible.cfg` and the environment.
- Source: CDA

### ANS-025 Limit privilege to where it is needed

**Should:** Set `become` on the plays or tasks that need it.

- Why: Less runs as root when something goes wrong.
- Check: Can each `become` be explained?
- Source: PRACTICE

### ANS-026 Run services as their own user

**Should:** Create a dedicated account and use systemd hardening options.

- Why: A compromised service then reaches less of the host.
- Check: `systemd-analyze security` score is recorded and doesn't get worse.
- Source: CDA

## Versions and checks

### ANS-027 Pin tools and collections

**Must:** Pin ansible-core and linters exactly in CI, and give collections an upper bound.

- Why: A new release shouldn't break an unchanged repo.
- Check: Read CI and `collections/requirements.yml`.
- Source: CDA

### ANS-052 Stay on a supported ansible-core

**Must:** Use a release that still gets fixes, and check its control and target Python versions. At December 2026, 2.22 is supported to May 2028 and 2.21 to November 2027. 2.19 has ended and 2.20 ends in May 2027.

- Why: Old releases keep known vulnerabilities, and new ones drop old Python on hosts.
- Check: Compare the pin with the support matrix twice a year.
- Source: ANSREL

### ANS-053 Use an execution environment for heavy dependencies

**Should:** Build one with `ansible-builder` when collections need system or Python packages that a virtual environment can't hold, and run it by digest.

- Why: It gives a laptop and CI the same tools. A small project doesn't need the extra image.
- Check: The image is pinned by digest and its definition is in the repo.
- Source: ANSEE

### ANS-028 Lint with the production profile

**Must:** Set `profile: production` and strict mode in `.ansible-lint`.

- Why: One strict level avoids debate over each project.
- Check: `ansible-lint` exits 0 without a skip list, or each skip has a reason.
- Source: ANSLINT, CDA

### ANS-029 Test roles with Molecule

**Must:** Converge, check idempotence and verify on every supported platform, with scenarios in `roles/<role>/molecule/`.

- Why: Syntax checks don't show whether a host ends up right. Scenarios don't read the root `group_vars`, so set test values in the scenario.
- Check: `molecule test` passes for each platform.
- Source: CDA, MOLEC

### ANS-030 Verify behaviour, not files

**Should:** Test that the service answers and the port or user is right.

- Why: A correct file can still produce a broken service.
- Check: Do the verify tasks test the running result?
- Source: CDA

### ANS-031 State which platforms were tested

**Must:** Report untested platforms and scenarios.

- Why: A Linux pass says nothing about Windows.
- Check: Does the change list platforms and results?
- Source: CDA

## Sources

All checked 2026-12-26.

| Key | Title | Location |
| --- | --- | --- |
| RHGPA | Red Hat community: automation good practices | https://redhat-cop.github.io/automation-good-practices/ |
| CDA | cloudflared Ansible role: agent instructions and lint, CI and pre-commit config | cloudflared_ansible/AGENTS.md |
| ANSLINT | Ansible Lint profiles | https://docs.ansible.com/projects/lint/profiles/ |
| ANSARG | Ansible: validate_argument_spec module | https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/validate_argument_spec_module.html |
| PRACTICE | Author's own project practice, restated in general terms | No public source |
| ANSVAULT | Ansible: encrypting content with Vault | https://docs.ansible.com/projects/ansible/latest/vault_guide/vault_encrypting_content.html |
| ANSLOG | Ansible: logging output | https://docs.ansible.com/projects/ansible/latest/reference_appendices/logging.html |
| USER | Layout set by the catalogue's owner | No public source |
| TESTED | Local runs on ansible-core 2.22.1, against localhost | No public source |
| ANSLAYOUT | Ansible: sample setup | https://docs.ansible.com/projects/ansible/latest/tips_tricks/sample_setup.html |
| ANSTIPS | Ansible: general tips | https://docs.ansible.com/projects/ansible/latest/tips_tricks/ansible_tips_tricks.html |
| ANSINV | Ansible: building an inventory | https://docs.ansible.com/projects/ansible/latest/inventory_guide/intro_inventory.html |
| ANSDYN | Ansible: dynamic inventory | https://docs.ansible.com/projects/ansible/latest/inventory_guide/intro_dynamic_inventory.html |
| ANSCFG | Ansible: configuration settings | https://docs.ansible.com/projects/ansible/latest/reference_appendices/config.html |
| ANSROLE | Ansible: roles | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse_roles.html |
| ANSREUSE | Ansible: reusing files and roles | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_reuse.html |
| ANSTAGS | Ansible: tags | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_tags.html |
| ANSVARS | Ansible: using variables | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_variables.html |
| ANSPORT219 | Ansible: porting guide for ansible-core 2.19 | https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.19.html |
| ANSPORT220 | Ansible: porting guide for ansible-core 2.20 | https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.20.html |
| ANSPORT222 | Ansible: porting guide for ansible-core 2.22 | https://docs.ansible.com/projects/ansible/latest/porting_guides/porting_guide_core_2.22.html |
| ANSHAND | Ansible: handlers | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_handlers.html |
| ANSERR | Ansible: error handling | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_error_handling.html |
| ANSBLOCK | Ansible: blocks | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_blocks.html |
| ANSSTRAT | Ansible: strategies, serial and run_once | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_strategies.html |
| ANSDEL | Ansible: delegation | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_delegation.html |
| ANSASYNC | Ansible: asynchronous actions | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_async.html |
| ANSLOOP | Ansible: loops | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_loops.html |
| ANSCHECK | Ansible: check mode and diff mode | https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html |
| ANSRISKY | Ansible Lint: risky-file-permissions | https://docs.ansible.com/projects/lint/rules/risky-file-permissions/ |
| ANSREL | Ansible: releases and maintenance | https://docs.ansible.com/projects/ansible/latest/reference_appendices/release_and_maintenance.html |
| ANSEE | Ansible: introduction to execution environments | https://docs.ansible.com/projects/ansible/latest/getting_started_ee/introduction.html |
| MOLEC | Molecule: configuration | https://docs.ansible.com/projects/molecule/configuration/ |
