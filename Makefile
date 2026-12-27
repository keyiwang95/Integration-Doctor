.PHONY: install test lint eval ablation report demo

install:
	pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check .

eval:
	python -m evals.run_evals --variant full --judge

ablation:
	python -m evals.run_evals --variant full
	python -m evals.run_evals --variant no-skill
	python -m evals.run_evals --variant no-tools

report:
	python -m evals.report

demo:
	doctor diagnose evals/fixtures/08-truncated-json --symptom "Claude returns invalid JSON on large invoices."
