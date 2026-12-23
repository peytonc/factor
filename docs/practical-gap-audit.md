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

The latest completed medium run tested four scenarios (20x20, 20x28,
24x24, and 24x32-bit prime factors), with five trials each and the FLINT
backend. The run includes the native FLINT multipoint evaluator. Raw data:
[medium benchmark run and CSV artifact](https://github.com/peytonc/factor/actions/runs/51246316139).

Aggregate median wall times:

| Method | Success | Median |
|---|---:|---:|
| Adaptive IID full-projective | 20/20 | 29.89 ms |
| Adaptive IID affine | 20/20 | 35.59 ms |
| Adaptive Berggren, stationary start | 20/20 | 40.75 ms |
| Adaptive Berggren, root start | 20/20 | 48.82 ms |
| Brent Pollard rho (Python baseline) | 20/20 | 1.62 ms |

The best T35 variant was about 18.5 times slower than the Python Brent
baseline on this matrix. The native FLINT multipoint kernel itself was
1.60 times faster at the median than the Python-managed remainder-tree
evaluator on 24 exact same-input comparisons, with no mismatches. That kernel
speedup does not translate into an overall T35 win.

### Adaptive starting-batch comparison

A separate paired experiment compared initial batches 16, 32, 64, and
N^(1/4)/2 on 12 semiprimes across 16x48, 20x40, 20x20, and 24x24-bit
factor sizes. The same RNG seed was used for all T35 schedules on each N,
and all variants succeeded in 12/12 trials. Raw CSV:
[adaptive-start workflow and artifact](https://github.com/peytonc/factor/actions/runs/51248240630).

| Scenario | Start 64 | N^(1/4)/2 start | Sample reduction |
|---|---:|---:|---:|
| 16x48 | 37.10 ms | 57.54 ms | 31.3x fewer |
| 20x40 | 41.18 ms | 219.72 ms | 7.1x fewer |
| 20x20 | 29.94 ms | 27.98 ms | 1.0x (slightly more) |
| 24x24 | 64.41 ms | 55.18 ms | 0.9x (slightly more) |

Across all 12 cases, start 64 reduced median time from 56.36 ms to 39.25 ms
(1.44x) and median observations from 8,526 to 2,048. The benefit is concentrated
in unbalanced inputs; there is a modest penalty on balanced inputs. Start 64
also required fewer checkpoints than starts 16 and 32 while achieving nearly
identical wall times, making it the best of the tested small starts.

This change fixes a batch-sizing weakness, not the core complexity gap.
Brent rho was still much faster in the same 12-case experiment (0.464 ms
median). The rho implementation is Python, not a best-in-class native
baseline, and ECM is not included. These measurements therefore do not
establish a best-in-class comparison or a practical factoring breakthrough.

Timing remains exploratory: one CI machine, three or five trials, and
factor sizes below 48 bits. The current prime generator uses deterministic
64-bit Miller–Rabin bases, and the scenarios do not establish behavior at
cryptographic sizes or validate T36's asymptotic hypotheses.

## Latest validation after the small-start default

The latest full medium workflow ran on commit
[faf836d](https://github.com/peytonc/factor/commit/faf836d688808879b8c2f45653bd64c8104d00d4)
and completed successfully. It includes the native FLINT multipoint evaluator,
the 64-observation default, and the old N-scaled schedule as an explicit
control. Raw CSV and stage-profile artifacts are preserved in
[workflow run 51248836639](https://github.com/peytonc/factor/actions/runs/51248836639).

| Method | Success | Median | 90th percentile |
|---|---:|---:|---:|
| Adaptive IID projective, start 64 | 20/20 | 24.73 ms | 139.87 ms |
| Adaptive IID projective, N-quarter start | 20/20 | 29.63 ms | 258.53 ms |
| Adaptive IID affine | 20/20 | 36.64 ms | 95.22 ms |
| Adaptive Berggren, stationary start | 20/20 | 42.40 ms | 122.56 ms |
| Adaptive Berggren, root start | 20/20 | 46.89 ms | 108.62 ms |
| Brent Pollard rho | 20/20 | 1.53 ms | 5.62 ms |

The 64-start policy improved adaptive full-projective T35's median by about
16.6% against the N-quarter control on this matrix. It remains about 16.2
times slower than the Python Brent implementation by median time. Across
the separate mixed balanced/unbalanced schedule experiment, the 64-start
policy reduced work sharply on the 16x48 and 20x40 cases, while introducing
a modest penalty on the balanced cases.

**Algorithm decision:** for the tested small-factor regime, use Brent Pollard
rho rather than T35 as the practical factor finder. Both methods exploit
birthday-scale collisions, but rho detects a cycle with constant memory and
batched GCDs; T35 pays for polynomial construction, discriminant updates,
multipoint evaluation, and recovery. The measured T35 optimizations improve
its constants, not its algorithmic position. Retain T35/T36 for their exact
algebraic and dependent-walk results, not as the default factoring engine.

For larger unknown factors, the natural next method to benchmark is GMP-ECM,
with stage-1/stage-2 bounds and curve counts chosen for the target factor size.
GMP-ECM's documentation gives factor-size-dependent parameter and expected
curve tables; it describes ECM as useful when one factor is relatively small.
See the [GMP-ECM manual](https://manpages.debian.org/testing/gmp-ecm/gmp-ecm.1.en.html)
and [Sage's ECM interface notes](https://doc.sagemath.org/html/en/reference/interfaces/sage/interfaces/ecm.html).
No GMP-ECM timing is claimed in this audit yet. For balanced large semiprimes,
a general-purpose number field sieve implementation is the appropriate class
of algorithm; this repository has not benchmarked it.

The latest tests and benchmark workflows both passed:
[tests 51248836655](https://github.com/peytonc/factor/actions/runs/51248836655),
[benchmarks 51248836639](https://github.com/peytonc/factor/actions/runs/51248836639).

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
