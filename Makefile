# Checks and tests for people who change this project. Run `make help` for the list.
SHELL := bash
.DEFAULT_GOAL := help

# A checkout of https://github.com/talorh/cloudflare-terraform, which the stacks are copied from.
UPSTREAM ?= ../terraform-examples
RUN := uv run --locked
# Release 5.0.0 of cloud.terraform on GitHub, by its commit. Only used when Ansible Galaxy can't be reached.
COLLECTION_SOURCE := git+https://github.com/ansible-collections/cloud.terraform.git,25254bfcad8916f88fe7204d122d133f7dc21d19

export ANSIBLE_COLLECTIONS_PATH := $(CURDIR)/collections
export ANSIBLE_ROLES_PATH := $(CURDIR)/roles
export PYTHONDONTWRITEBYTECODE := 1

# The execution environment image that `make ee` builds and tests.
EE_IMAGE ?= ansible-tf-wrapper-ee:latest

.PHONY: help setup quick lint stacks units role site check ee sync

help: ## List the targets
	@grep -hE '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "%-8s %s\n", $$1, $$2}'

setup: ## Install the tools and the cloud.terraform collection
	uv sync --locked
	$(RUN) ansible-galaxy collection install -r collections/requirements.yml -p collections \
		|| $(RUN) ansible-galaxy collection install "$(COLLECTION_SOURCE)" -p collections

quick: ## Run the checks that take seconds. The pre-commit hook runs these
	$(RUN) yamllint --strict .
	$(RUN) ruff format --check .
	$(RUN) ruff check .
	$(RUN) python tools/check.py layout links private

lint: quick ## Run every linter, the type checker and the checks in tools/check.py
	$(RUN) ansible-lint
	$(RUN) ansible-playbook --syntax-check site.yml
	$(RUN) ansible-inventory --graph > /dev/null
	$(RUN) mypy
	$(RUN) python tools/check.py terraform
	uvx zizmor@1.33.1 --quiet .github/workflows
	uvx --from actionlint-py==1.7.12.25 actionlint

stacks: ## Check that the stacks are the same as upstream's. Needs a checkout at $(UPSTREAM)
	$(RUN) python tools/sync_stacks.py $(UPSTREAM) --check

units: ## Run the unit tests
	$(RUN) pytest tests/test_filters.py tests/test_sync.py tests/test_hook.py

role: ## Run the role's Molecule scenario. It needs no provider and no network
	cd roles/terraform_oneshot && $(RUN) molecule test

site: ## Run site.yml end to end against a stand-in for Cloudflare, and plan every example
	$(RUN) pytest tests/test_site.py tests/test_examples.py

check: lint stacks units role site ## Run everything. No Cloudflare account is needed

ee: ## Build the image for AAP, then run site.yml in it as an AAP job. Needs podman, and isn't part of check
	$(RUN) ansible-builder build --file execution-environment.yml --context .cache/ee --tag $(EE_IMAGE) \
		--container-runtime podman
	TERRAFORM_ONESHOT_EE=$(EE_IMAGE) $(RUN) pytest tests/test_ee.py

sync: ## Copy the stacks in again from the checkout at $(UPSTREAM)
	$(RUN) python tools/sync_stacks.py $(UPSTREAM)
