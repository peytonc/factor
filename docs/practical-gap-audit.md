# Practical gap audit: T30–T36

**Status:** engineering and benchmark review; no new theorem proposed.  
**Scope:** target-only randomized factorization path based on T35/T36.

## Executive decision

T35 and T36 form a mathematically meaningful factorization route, but the current experiments do **not** show a practical advantage over Pollard rho. The strongest next step is not another collision theorem. It is to decide whether the original target-tree navigation program (T27–T34) can be turned into a genuinely target-directed implementation.

The current randomized Berggren walk is best retained as a rigorously motivated experimental algorithm and a useful research result, not presented as a competitive factorizer.

## Theorem-to-algorithm map

| Result | What it gives a practical implementation | Remaining gap |
|---|---|---|
| T30 | Complete primitive-pair orbit modulo odd N, including the full CRT product. Enables exact stationary initialization using N only. | Full orbit coverage is not a short path or an efficient collision detector. |
| T31–T34 | Fixed-depth reachability, height-aware pruning, run-count control, and four-run saturation. | No end-to-end target-directed search implementation or performance evidence yet. |
| T35 | Exact determinant GCD factor certificates; binary discriminant batches; recursive isolation when a batch GCD is N. | Efficient collision detection and factor recovery are still the dominant arithmetic work. |
| T36 | Expected O(sqrt(p) + log(N)) selective-collision trajectory steps, under its stated sufficiently-large-prime conditions. | This is a step bound, not bit complexity; constants are non-explicit and there is no practical advantage over rho established. |

There are two distinct strategies in this repository. T30–T34 concern constrained navigation toward the known target odd leg. T35–T36 concern a randomized projective collision factorizer. The experiments in this audit test the second strategy. They do not test whether the original target-tree navigation objective is competitive.

## Changes made

1. Added GitHub Actions validation for the complete pytest suite and a reproducible benchmark workflow. Packaging configuration was corrected so editable installation works.
2. Tightened T35's input condition to the exact modular hypothesis gcd(a,b,N)=1. Integer-primitive pairs remain a special case. This permits residue-pair representatives drawn from the stationary distribution.
3. Added exact stationary initialization: sample (a,b) uniformly modulo N, return any proper gcd immediately, reject the zero vector, and accept gcd(a,b,N)=1. CRT projects the accepted pair to independent uniform projective points modulo the unknown prime factors.
4. Kept states homogeneous during the walk. Numerator and denominator coordinates are batch-GCD checked; units are batch-inverted using one modular inverse. Infinity is handled explicitly.
5. Added optional FLINT acceleration using polynomial products and monic remainder trees over Z/NZ. FLINT's native discriminant and resultant routines reject composite coefficient moduli, so they are deliberately not used.
6. Added incremental discriminant updates using Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2. The cross-resultant is evaluated using monic remainder trees. The independent Python implementation remains the reference.
7. Added recovery shortcuts: scan individual derivative values and cross-point products for proper GCDs before recursively subdividing a batch whose aggregate GCD is N. Also check both homogeneous coordinates and root values for direct factor certificates.
8. Added fixed and adaptive Berggren samplers, full-projective and affine IID controls, and an adaptive full-projective IID control using the same geometric schedule and incremental batch machinery.

These are implementation changes and exact algebraic optimizations, not additional theorem claims.

## What the measurements say

A reproducible GitHub Actions benchmark on 20–32-bit prime factors (four scenarios, two trials each, eight total trials per algorithm) completed successfully. Raw data: [medium benchmark artifact](https://github.com/peytonc/factor/actions/runs/51220514605/artifacts/17615622119). All tested methods returned factors in 8/8 trials.

Aggregate medians from that run:

| Method | Median elapsed time |
|---|---:|
| Adaptive Berggren, root start, FLINT | 0.197 s |
| Adaptive Berggren, stationary start, FLINT | 0.323 s |
| Adaptive IID full-projective, FLINT | 0.191 s |
| Fixed IID full-projective, FLINT | 0.352 s |
| Brent Pollard rho (Python baseline) | 0.072 s |

These aggregate medians hide substantial scenario variation. In the 20x28-bit and 24x24-bit cases, adaptive IID was faster than adaptive Berggren. In the 24x32-bit case, adaptive Berggren was faster. There is no robust walk advantage in this small sample.

The fixed N^(1/4) observation budget is particularly wasteful on unbalanced inputs. Adaptive windows reduced the number of observations dramatically in the 24x32-bit scenario compared with fixed Berggren runs. However, adaptive IID can also reduce its budget, and it is therefore the appropriate control; the current data do not establish that the Berggren dependencies help.

Even the Python Brent baseline is faster overall on this matrix. This is not a fair best-in-class comparison: the baseline is Python, not optimized native Pollard rho, and ECM is not yet included. That makes the present evidence more cautionary, not less. We should not claim the Berggren method beats established factoring algorithms.

Timing is exploratory: only two trials per scenario, CI runner variability, and Python tracemalloc overhead. tracemalloc does not measure FLINT's full native allocation footprint or process RSS. The factor generator uses deterministic 64-bit Miller–Rabin bases; current medium scenarios keep each factor at most 32 bits. These measurements are not evidence at cryptographic sizes or of T36's asymptotic hypotheses.

## Gaps that remain

### 1. Factoring cost is not trajectory cost

T36 bounds the number of observations. The implementation must still convert projective states, detect collisions, build/update discriminants, perform GCDs, and recover a proper factor if a combined batch GCD is N. Those costs must be reported separately. Current instrumentation is improving but is not yet a complete bit-operation or process-RSS accounting.

### 2. Batch recovery remains a major cost

The discriminant is a product of pairwise determinant squares. When collisions occur in both prime components, the batch GCD is N even if different pairs expose the two factors. Derivative-GCD scanning helps, but some batches still require fallback subdivision and cross-resultants. The raw CSV should be examined for recovery counts, not just elapsed time.

### 3. Independent projective sampling is a strong control

T30 gives the exact CRT state-space structure needed to sample independent uniform projective points without knowing p or q. T35 then turns selective collisions into factors. This route has the same birthday scale without the dependence of a walk. Adaptive IID sampling now uses the same geometric windows and incremental discriminant backend as adaptive Berggren. It is the essential control for deciding whether the walk has any practical value.

### 4. The original target-tree objective is not yet tested

The repository's stated goal is to factor a known target odd leg by navigating its unique non-trivial Berggren path. The random projective collision experiments do not solve that target-directed search problem. T32's logarithmic run bound, T33's height potential, and T34's four-run saturation may be more directly relevant to that original objective, but an actual target-only search and full cost model are still needed.

## Recommended next work

1. **Finish a fair adaptive IID versus adaptive Berggren study.** Increase trials, retain per-scenario raw CSV, and record observation counts, direct-coordinate factor hits, derivative scans, fallback subdivisions, and process RSS.
2. **Use credible baselines.** Add an optimized native Brent/Pollard-rho implementation and an ECM implementation. Search routines must receive N only; factors remain outside the search for verification.
3. **Make the arithmetic cost explicit.** Measure FLINT operations and process RSS, not only Python-level estimates. Keep the pure-Python implementation as an exact oracle.
4. **Return to the core target-directed objective.** Build a target-only implementation around the run algebra and height-aware constraints in T27–T34. Compare against the randomized factorizer rather than assuming the collision walk is the right practical route.
5. **Do not add T37 yet.** A sharper trajectory-step theorem is not valuable unless it changes total factoring cost or enables a new algorithmic capability.

## Decision gate

If optimized batch arithmetic and a fair native baseline still show no advantage, preserve T35–T36 as strong mathematical contributions and stop spending effort trying to beat rho with the random walk. Redirect engineering toward the original target-tree navigation problem or a different use of the modular orbit structure.
