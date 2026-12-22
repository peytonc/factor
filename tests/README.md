# Per-theorem test suite

Standard pytest suite with one test file per theorem. Shared helpers live in `core.py`; helpers used by one validator live beside that test.

New validators include T22-T25 and T27. T25 checks exact scalar identities over generated common suffixes. T27 compares closed forms and recurrence evaluations with direct transition stepping and checks inverse recovery.

## Running

```bash
pytest
pytest -v
pytest --depth 7 --trials 2000
pytest --seed 12345
pytest tests/test_t27_pure_generator_run_algebra.py
pytest -k "t25 or t27"
```
