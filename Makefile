SHELL := /bin/bash

.PHONY: help
.DEFAULT_GOAL := help

help: ## 💬 This help message :)
	@grep -E '[a-zA-Z_-]+:.*?## .*$$' $(firstword $(MAKEFILE_LIST)) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-23s\033[0m %s\n", $$1, $$2}'

setup: ## ⚙️ Setup dev container
	@echo -e "\e[34m$@\e[0m" || true
	$(MAKE) install
	@uv run pre-commit install

install: ## 🔧 Install dependencies
	@echo -e "\e[34m$@\e[0m" || true
	@uv sync --all-groups

test: ## 🧪 Run tests
	@echo -e "\e[34m$@\e[0m" || true
	@uv run pytest

format fmt: ## 🖊️ Format Python code
	@echo -e "\e[34m$@\e[0m" || true
	@uv run ruff format

check-format check-fmt: ## 🖊️ Check Python code formatting
	@echo -e "\e[34m$@\e[0m" || true
	@uv run ruff format --diff

lint: ## 🧹 Lint Python code
	@echo -e "\e[34m$@\e[0m" || true
	@uv run ruff check --fix

check-lint: ## 🧹 Check Python code linting
	@echo -e "\e[34m$@\e[0m" || true
	@uv run ruff check

generate-config-schema: ## 📜 Generate the config schema
	@uv run ./scripts/generate_config_schema.py
	@git add config.schema.json

az-login: ## 🔒 Login to Azure
	@echo -e "\e[34m$@\e[0m" || true
	@az account show > /dev/null 2>&1 || az login

evaluate: az-login ## 🧮 Run Evaluation AML pipeline
	@echo -e "\e[34m$@\e[0m" || true
	@./aml/scripts/evaluation.sh

experiment: ## 🏗️ Create a new experiment
	@echo -e "\e[34m$@\e[0m" || true
	@uv run ./scripts/create_experiment.py
