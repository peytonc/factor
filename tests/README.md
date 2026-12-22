# Per-theorem test suite

Standard pytest suite that has one test file per theorem, each exposing a single dedicated test function. 
A regression now isolates to exactly one failing test instead of a whole cluster.

Helpers used by more than one test live in `core.py` (for example `fork_congruence` for
T12/T13, `swap_data` for T14/T17, and the factor-pair moves `PQ_STEP` and `walk_pq`), so
the only cross-test imports are the kernel and the `Checker`. Helpers used by a single test
(`_t15_case`, `_t17_predictions`, `SWAP_PAIRS`) live beside that test. A test's docstring
says how its theorem is checked; the theorem itself is stated only in `theorems/`.

New validators: `test_t22_common_suffix_determinant_lattice_fingerprint.py`,
`test_t23_synthetic_tail_reconstruction.py`, `test_t24_common_suffix_quadratic_form.py`,
`test_t25_scalar_shadow_interpolation.py`, `test_t27_pure_generator_run_algebra.py`,
`test_t28_ac_modular_run_periods_crt.py`,
`test_t29_b_run_modular_periods_generalized_crt.py`,
`test_t30_complete_odd_modulus_orbit.py`,
`test_t31_fixed_length_modular_reachability.py`, and
`test_t32_logarithmic_maximal_run_bound.py`.
T25 checks exact scalar identities over generated common suffixes. T27 compares closed forms
and recurrence evaluations with direct transition stepping and checks inverse recovery.
T28 exhaustively checks the exact A/C pair periods on small rings and verifies CRT synchronization
of local run offsets. T29 compares B-period divisor reduction with exhaustive cycle walks,
then tests generalized CRT compatibility and synchronization of local B-run phases.
T30 compares the modular pair orbit with all primitive residue pairs, checks state fibers,
cardinality and CRT product formulas, and tests unrestricted modular continuation for odd and even moduli.
T31 checks exact-depth saturation, the self-loop diameter bound, and short-horizon product pruning.
T32 exhaustively checks maximal inverse-run decomposition, two-run contraction, logarithmic run-count bounds, and forward reconstruction.

The T09 and T10 tests are finite computational checks of stronger full-product and
prime-power-fiber claims for the configured moduli. Passing them is evidence for those
examples only; it does not establish the corresponding statements for arbitrary moduli.

## Running

From the repository root:

```bash
pytest                                   # defaults: depth 6, 400 trials
pytest -v                                # one line per theorem
pytest --depth 7 --trials 2000           # strengthen the evidence
pytest --seed 12345                       # different reproducible RNG stream
pytest tests/test_t17_multiswap_differential.py   # a single theorem in isolation
pytest tests/test_t25_scalar_shadow_interpolation.py
pytest tests/test_t28_ac_modular_run_periods_crt.py
pytest tests/test_t29_b_run_modular_periods_generalized_crt.py
pytest tests/test_t30_complete_odd_modulus_orbit.py
pytest tests/test_t31_fixed_length_modular_reachability.py
pytest tests/test_t32_logarithmic_maximal_run_bound.py
pytest -k "t05 or t09"                    # a subset
pytest -k "t25 or t27 or t28 or t29"
```
