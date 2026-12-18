MARKDOWNLINT := npx --yes markdownlint-cli2@0.24.0

.PHONY: build test coverage lint lint-md lint-py check sections evals clean

# Nothing compiles: build regenerates the rule indexes and checks the
# repository, which is what a release ships.
build: sections check

test:
	python3 -I -m unittest discover -s tests -v

coverage:
	coverage run -m unittest discover -s tests
	coverage report

check:
	python3 -I scripts/check_repo.py

lint: lint-md lint-py

lint-md: check
	$(MARKDOWNLINT) "**/*.md" "#node_modules"

lint-py:
	ruff check .
	ruff format --check .
	pyright
	interrogate .

sections:
	python3 -I scripts/gen_sections.py

evals:
	python3 -I scripts/eval_cases.py

clean:
	rm -rf .coverage htmlcov .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
