# Practical gap audit: T30–T36

**Status:** engineering and benchmark review; no new theorem proposed.  
**Scope:** target-only randomized factorization paths based on T35/T36.

## Executive decision

T35 and T36 form a mathematically meaningful route from projective collisions to factors, but the current experiments do **not** show a practical advantage over Pollard rho. The strongest next step is not another collision theorem. It is to determine whether the repository's original target-tree navigation results (T27–T34) can be turned into a genuinely target-directed implementation.

The randomized Berggren walk should be retained as a mathematically interesting experimental algorithm, not presented as a competitive factorizer.

## Theorem-to-algorithm map

| Result | Practical contribution | Remaining gap |
|---|---|---|
| T30 | Complete primitive-pair orbit modulo odd N and full CRT product. Enables exact factor-blind stationary initialization. | Full orbit coverage is not a short target path or a cheap collision detector. |
| T31–T34 | Fixed-depth reachability, height-aware pruning, run-count control, and four-run saturation. | No end-to-end target-directed search implementation or performance evidence yet. |
| T35 | Exact determinant-GCD factor certificates, binary discriminant batching, and recovery when a batch GCD is N. | Efficient collision detection and factor recovery still dominate arithmetic work. |
| T36 | Expected O(sqrt(p) + log(N)) selective-collision trajectory steps under the stated sufficiently-large-prime hypotheses. | Step bound only; no bit-complexity bound, explicit constants, matching lower bound, or practical advantage established. |

There are two different algorithmic strategies in this repository. T30–T34 concern constrained navigation toward a known target odd leg. T35–T36 concern randomized projective collision factorization. The experiments below test the latter, not the original target-directed search objective.

## Engineering work completed

1. Added GitHub Actions validation for the complete pytest suite and a reproducible benchmark workflow. Fixed setuptools package discovery so editable installation works.
2. Tightened T35 to the exact modular input condition gcd(a,b,N)=1. Integer-primitive pairs are a special case. This permits residue-pair representatives drawn from the stationary distribution.
3. Added exact stationary initialization: sample (a,b) uniformly modulo N, return any proper GCD, reject the zero vector, and accept gcd(a,b,N)=1. CRT projects the accepted pair to independent uniform projective points modulo the unknown prime factors.
4. Kept projective states homogeneous through the walk. Numerator and denominator coordinates are batch-GCD checked; unit denominators are batch-inverted with one modular inverse. Infinity is handled explicitly.
5. Added an optional FLINT backend using polynomial products and monic remainder trees over Z/NZ. FLINT's native discriminant and resultant routines reject composite coefficient moduli, so they are deliberately not used.
6. Added incremental discriminant updates using Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2. Per-root derivative and cross-point products are inspected only when the aggregate discriminant GCD equals N; exact subdivision remains the fallback.
7. Added direct-factor checks for homogeneous coordinates and affine root values, plus adaptive sample windows for Berggren, full-projective IID, and the simpler affine IID sampler.
8. Separated wall-clock timing from Python allocation tracing. The benchmark now times an untraced deterministic replay and measures Python-traced allocations in a second replay.

These are implementation improvements and exact algebraic optimizations, not additional theorem claims.

## Medium benchmark evidence

A reproducible GitHub Actions run tested four scenarios with five trials each (20 total trials per algorithm), using 20–32-bit prime factors and the FLINT backend. Raw results: [five-trial medium benchmark CSV](https://github.com/peytonc/factor/actions/runs/51221889784/artifacts/17616592466). Every method succeeded in 20/20 trials.

Aggregate median elapsed times:

| Method | Median time |
|---|---:|
| Adaptive IID full-projective | 0.0509 s |
| Adaptive IID affine | 0.0536 s |
| Adaptive Berggren, root start | 0.0612 s |
| Adaptive Berggren, stationary start | 0.0616 s |
| Brent Pollard rho (Python baseline) | 0.00174 s |

Per-scenario results varied, but there was no consistent Berggren advantage over independent sampling. On this run, adaptive IID projective was fastest overall, closely followed by affine IID. Brent was roughly 29–35 times faster than the adaptive T35/T36 methods in aggregate.

Adaptive sampling did materially reduce observations relative to the fixed N^(1/4) batch on unbalanced inputs. For example, in the 24x32-bit case, the fixed batch used a median of 28,866 observations; adaptive affine and root-start Berggren used 7,216. The same schedule is available to independent IID sampling, so this is a benefit of adaptive batching, not a Berggren-specific advantage.

The benchmark's Brent implementation is Python, not optimized native Pollard rho, and ECM is not included. Therefore this is not a best-in-class comparison. If anything, the comparison is cautionary: even against a Python baseline, the polynomial-batch methods are substantially slower.

Timing is still exploratory, despite five trials: one CI machine, small factors, and varying runner load. Each algorithm's wall time is measured without tracemalloc; the separate memory replay reports Python-traced allocation only. That memory number omits FLINT's native allocations and is not process RSS. The prime generator uses deterministic 64-bit Miller–Rabin bases; current scenarios keep each factor at most 32 bits. These results are not evidence at cryptographic sizes or validation of T36's asymptotic hypotheses.

The latest full validation run passed 57 tests and the small benchmark smoke matrix: [CI run](https://github.com/peytonc/factor/actions/runs/51221917549).

## Gaps that remain

### 1. Factoring cost is not trajectory cost

T36 bounds observations. The implementation must still detect collisions, build/update discriminants, perform GCDs, and recover a proper factor if a combined batch GCD is N. Those costs are not included in the theorem's step bound.

### 2. Batch recovery is mathematically exact but expensive

Derivative and cross-point GCD scans can resolve many mixed batches without subdivision. If the aggregate GCD is N and the local products remain ambiguous, recursive discriminants and cross-resultants are still required. Instrumentation now exposes this path, but the cost is much larger than the walk transition itself.

### 3. The independent affine sampler is the simplest practical control

Independent uniform residues modulo N project by CRT to independent uniform samples in the two finite fields. T35's affine discriminant identity turns their collisions into factor certificates. This route avoids projective coordinate conversion and the Berggren walk. Its adaptive version now uses the same geometric windows and incremental discriminant engine as the walk.

T36 proves the more difficult statement that the dependent Berggren path also finds selective collisions on a birthday scale. The experiments do not show that this dependence produces a practical benefit.

### 4. The original target-tree objective is still untested

The repository's stated goal is to factor a known target odd leg by navigating its unique non-trivial Berggren path. The random projective collision experiments do not solve that target-directed search. T32's logarithmic run bound, T33's height potential, and T34's four-run saturation may be more relevant to that objective, but an actual target-only search and full cost model are still missing.

## Recommended next work

1. **Stop optimizing the random walk unless a new bottleneck-specific result changes the cost.** Current evidence does not justify preferring it to IID affine sampling.
2. **Add credible baselines before making performance claims.** Compare against an optimized native Pollard-rho implementation and ECM. Keep every search target-only.
3. **Build a target-directed implementation around T27–T34.** Measure the cost of run-sequence search, height bounds, and exact-depth modular pruning against the original project goal.
4. **Retain T35/T36 as mathematical results.** They establish exact extraction and control the dependent walk, even if the walk is not the best implementation.
5. **Do not add T37 yet.** A sharper trajectory-step theorem is not valuable unless it changes total factoring cost or enables a new algorithmic capability.

## Decision gate

If a target-directed T27–T34 implementation does not outperform straightforward tree search or conventional factoring baselines, preserve the theorem catalog as a mathematical analysis rather than claiming a practical factoring breakthrough. The next investment should be in the original target-navigation problem, not another randomized-walk theorem.
