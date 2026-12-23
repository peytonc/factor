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
`test_t31_fixed_length_modular_reachability.py`,
`test_t32_logarithmic_maximal_run_bound.py`,
`test_t33_monotone_height_potential_pruning.py`, and
`test_t34_four_run_modular_reachability_saturation.py`, and
`test_t35_projective_determinant_discriminant.py`. The T36 validator checks the exact Gram-support identities, distinct unipotent fixed lines, all local projective transition formulas including infinity, small coupled state graphs, and exact lag-return/dependence examples. These finite checks do not validate the external expansion or birthday theorems.
T25 checks exact scalar identities over generated common suffixes. T27 compares closed forms
and recurrence evaluations with direct transition stepping and checks inverse recovery.
T28 exhaustively checks the exact A/C pair periods on small rings and verifies CRT synchronization
of local run offsets. T29 compares B-period divisor reduction with exhaustive cycle walks,
then tests generalized CRT compatibility and synchronization of local B-run phases.
T30 compares the modular pair orbit with all primitive residue pairs, checks state fibers,
cardinality and CRT product formulas, and tests unrestricted modular continuation for odd and even moduli.
T31 checks exact-depth saturation, the self-loop diameter bound, and short-horizon product pruning.
T32 exhaustively checks maximal inverse-run decomposition, two-run contraction, logarithmic run-count bounds, and forward reconstruction.
T33 checks monotonicity of the integer height potential, the odd-leg growth lower bound, and the combined height-aware modular pruning example.
T34 exhaustively checks all primitive source/target pairs on small odd rings, verifies the CRT-synchronized four-run construction on larger composites, and checks identity-run padding for exact run counts beyond four.
T35 checks projective determinant collisions, binary quadratic/cubic discriminants, resultant-based polynomial discriminants, batch-GCD saturation cases, and permutation stationarity of the random Berggren walk. The separate `test_t35_projective_algorithms.py` checks the exact product/remainder-tree implementation over composite rings, tree-guided selective-collision isolation when a batch GCD equals N, target-only search routines, and exact finite-field lag-correlation diagnostics. These are computational experiments and algorithm regressions, not an additional theorem or a mixing-time proof.

The T09 and T10 tests retain finite-modulus regression checks for the full-product and
prime-power-fiber claims. Their arbitrary-modulus proofs are supplied by T30; the finite
tests provide regression coverage rather than the general proof.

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
pytest tests/test_t33_monotone_height_potential_pruning.py
pytest tests/test_t34_four_run_modular_reachability_saturation.py
pytest tests/test_t35_projective_determinant_discriminant.py
pytest tests/test_t35_projective_algorithms.py
pytest tests/test_t36_dependent_selective_collisions.py
pytest -k "t05 or t09"                    # a subset
pytest -k "t25 or t27 or t28 or t29"
```


The T35 projective algorithm tests also cover modularly primitive residue
representatives, batched numerator/denominator GCD checks, batched denominator
inversion, exact stationary initialization, incremental composite-ring
discriminants, deferred cumulative polynomial merges, per-root derivative and
cross-point GCD recovery, tree-guided GCD-N isolation, adaptive affine and
full-projective IID sampling, and the independent full-projective
sampler. The target-only T35
factoring benchmark and exact finite-state dependence diagnostics are separate
from theorem assertions. See
[../benchmarks/README.md](../benchmarks/README.md) for reproducible commands
and interpretation limits.
