# Per-theorem test suite

Standard pytest suite that has one test file per theorem, each exposing a single dedicated test function. 
A regression now isolates to exactly one failing test instead of a whole cluster.

Helpers used by more than one test live in `core.py` (for example `fork_congruence` for
T12/T13, `swap_data` for T14/T17, and the factor-pair moves `PQ_STEP` and `walk_pq`), so
the only cross-test imports are the kernel and the `Checker`. Helpers used by a single test
(`_t15_case`, `_t17_predictions`, `SWAP_PAIRS`) live beside that test. A test's docstring
says how its theorem is checked; the theorem itself is stated only in `theorems/`.

New validators: `test_t22_common_suffix_determinant_lattice_fingerprint.py`, `test_t23_synthetic_tail_reconstruction.py`, and `test_t24_common_suffix_quadratic_form.py`.

## Running

From the repository root:

```bash
pytest                                   # defaults: depth 6, 400 trials
pytest -v                                # one line per theorem
pytest --depth 7 --trials 2000           # strengthen the evidence
pytest --seed 12345                       # different reproducible RNG stream
pytest tests/test_t17_multiswap_differential.py   # a single theorem in isolation
pytest -k "t05 or t09"                    # a subset
```
