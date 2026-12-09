PYTHON ?= python3

.PHONY: test run

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

run:
	$(PYTHON) src/assembler.py examples/spec_tests.csv out.bin --test
