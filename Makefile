# PyTorch (the separation extra) has no wheels for every new Python release yet;
# 3.12 is the tested one.
PYTHON_VERSION := 3.12
VENV           := .venv
PYTHON         := $(VENV)/bin/python

.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*?## "} \
		/^##@ / {printf "  \033[1m%s\033[0m\n", substr($$0, 5); next} \
		/^[a-zA-Z0-9_\/.-]+:.*?## / {printf "  \033[1m%-16s\033[0m %s\n", $$1, $$2}' \
		$(MAKEFILE_LIST)

##@ Build

.PHONY: build/venv
build/venv: ## Create .venv and install the package with all extras in editable mode
	uv venv --allow-existing --python $(PYTHON_VERSION) $(VENV)
	uv pip install --python $(PYTHON) -e '.[separation]'

.PHONY: build/venv-core
build/venv-core: ## Create .venv without the separation extra (bpm-lock, beat-split)
	uv venv --allow-existing --python $(PYTHON_VERSION) $(VENV)
	uv pip install --python $(PYTHON) -e .

.PHONY: build/install
build/install: ## Install awb and its short forms (bpm-lock, …) for this user, on PATH from any directory
	uv tool install --force --python $(PYTHON_VERSION) 'audio-workbench[separation] @ file://$(CURDIR)'

.PHONY: build/uninstall
build/uninstall: ## Remove the installed commands
	uv tool uninstall audio-workbench

.PHONY: build/clean
build/clean: ## Remove build artefacts
	rm -rf build dist src/*.egg-info

##@ Test

.PHONY: test/all
test/all: build/venv ## Run the test suite (no model needed)
	cd tests && ../$(PYTHON) -m unittest -v

.PHONY: test/core
test/core: build/venv-core ## Run the test suite without the separation extra
	cd tests && ../$(PYTHON) -m unittest -v

.PHONY: test/model
test/model: build/venv ## Also run the tests against the real models
	cd tests && AUDIO_WORKBENCH_MODEL_TESTS=1 ../$(PYTHON) -m unittest -v
