MARKDOWNLINT := npx --yes markdownlint-cli2@0.24.0

.PHONY: test lint check sections

test:
	python3 -I -m unittest discover -s tests -v

check:
	python3 -I scripts/check_repo.py

lint: check
	$(MARKDOWNLINT) "**/*.md" "#node_modules"

sections:
	python3 -I scripts/gen_sections.py
