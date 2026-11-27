.PHONY: setup account test auth e2e report open-report

PYTHON := .venv/bin/python
PYTEST := .venv/bin/pytest

setup:
	python3 -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt

account:
	$(PYTHON) scripts/provision_account.py

test:
	$(PYTEST) -q --clean-alluredir

auth:
	$(PYTEST) -m auth -q --clean-alluredir

e2e:
	$(PYTEST) -m e2e -q --clean-alluredir

report:
	npx --yes allure-commandline@2.34.1 generate allure-results --clean -o allure-report

open-report:
	npx --yes allure-commandline@2.34.1 open allure-report

