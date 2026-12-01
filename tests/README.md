# tests

`test_stkr.py`: 7 unit tests for the methods in src/stkr.py. Run from the package folder: `environment/.venv/bin/python -m pytest -q tests`.

In the public copy, 2 of the 7 tests import the sealed scripts/run_eval.py, which is left out of that copy (AMENDMENT-1.md); they fail there with an import error and the other 5 run.
