PYTHON := python3
PIP := $(PYTHON) -m pip

.PHONY: install scaffold validate-rules test replay report

install:
	@echo "Installing minimal dev dependencies..."
	@$(PIP) install --user --upgrade pyyaml pytest || (echo "pip install failed" && exit 1)

scaffold:
	@echo "Scaffolding diad-sandbox/ using scaffold.py"
	@$(PYTHON) scaffold.py || (echo "scaffold failed" && exit 1)

validate-rules:
	@echo "Validating rules under diad-sandbox/"
	@$(PYTHON) validate_rules.py diad-sandbox || (echo "validate_rules failed" && exit 1)

test:
	@echo "Running pytest"
	@$(PYTHON) -m pytest || (echo "pytest failed" && exit 1)

replay:
	@echo "No local replay implemented yet. See docs/ARCHITECTURE_DECISIONS.md for replay plan."
	@exit 1

report:
	@echo "Report generation not implemented in MVP. Use evaluation/ reports when available."
	@exit 1
