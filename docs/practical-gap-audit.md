# Practical gap audit: T30–T36 and the current factorization path

**Status:** implementation review, not a new theorem  
**Reviewed:** 2026-12-22

## Executive finding

T35 and T36 provide a sound mathematical route from a projective collision to a factor, and a trajectory-step upper bound for finding a selective collision. The current implementation does not yet turn that bound into a competitive factoring algorithm.

The limiting gap is factor extraction. The walk needs about \(m=\Theta(\sqrt p)\) observations in the balanced regime, but the current product/remainder-tree implementation uses schoolbook polynomial multiplication and monic long division. The product tree alone performs \(\Theta(m^2)\) coefficient products. With \(m=\Theta(\sqrt p)\), that is \(\Theta(p)\) coefficient products before the remainder tree and recursive recovery are counted. Pollard rho, by contrast, performs a linear number of modular iterations in the collision count and uses constant-sized state.

**Decision:** do not add another theorem yet. First remove or measure this implementation bottleneck and establish fair end-to-end benchmarks.

## What the theorems give the algorithm

| Result | Practical contribution | What it does not provide |
|---|---|---|
| T30 | The generated modular state orbit is the full primitive-pair space, with the full CRT product. | A short target-specific search or low-cost collision detection. |
| T31–T34 | Exact-depth reachability, height-aware pruning, and run saturation. | A demonstrated faster target-path search. |
| T35 | Exact determinant GCD factor extraction; batch collisions are represented by a discriminant; GCD \(N\) can be resolved by subdivision and cross-resultants. | A cheap way to compute the batch discriminant. |
| T36 | Expected \(O(\sqrt p+\log N)\) selective-collision trajectory steps under its stated sufficiently-large-prime hypotheses. | A bit-complexity bound, a lower bound, explicit constants, or a practical speedup over rho. |

There are two different algorithmic tracks in the repository. T30–T34 support constrained navigation of the target tree; T35–T36 support a randomized projective-collision factorizer. The current benchmark exercises the latter and does not establish that the former is competitive.

## Concrete implementation gaps

### 1. Batch arithmetic dominates

In benchmarks/t35_projective.py:

- poly_mul is schoolbook multiplication.
- rem_monic is coefficient-by-coefficient long division.
- discriminant_mod builds a product tree and evaluates the derivative through a remainder tree.
- factor_from_batch may additionally recurse through sub-batch discriminants and cross-resultants when a batch GCD is \(N\).

For a balanced product tree with \(m\) linear factors, the schoolbook product-tree coefficient work is already quadratic in \(m\). The current implementation therefore does not realize the trajectory-step complexity as factoring complexity.

The algebra is still useful: the monic divisors avoid arbitrary coefficient inversions over \(\mathbb Z/N\mathbb Z\). Any fast replacement must preserve that property or rigorously handle nonunits.

### 2. The fixed sample budget is not adapted to imbalance

target_only_batch_size(N) uses approximately \(2N^{1/4}\) samples. Since \(N=pq\),

\[
\frac{N^{1/4}}{\sqrt p} = \left(\frac qp\right)^{1/4}.
\]

This is appropriate in scale for balanced semiprimes but oversamples increasingly as \(q/p\) grows. T36's constants are non-explicit, so a fixed budget also cannot be calibrated directly from the theorem.

A geometric N-only schedule is a sensible practical response. factor_berggren_adaptive now provides such a schedule for bounded experiments or continued search. It reprocesses the accumulated batch at each checkpoint, so it is a sample-budget improvement, not yet an arithmetic-complexity improvement.

### 3. Per-sample affine conversion was doing avoidable work

The original walk computed a GCD and modular inverse for each denominator. The updated implementation retains homogeneous pairs, checks the product of nonzero denominators, recursively isolates a proper factor if that product GCD is \(N\), and then batch-inverts all remaining unit denominators with one modular inverse.

The common point at infinity (denominator zero modulo \(N\)) is omitted. If its numerator is nonunit, its GCD with \(N\) already exposes a factor; the implementation now checks this case explicitly.

This is exact arithmetic, not a probabilistic shortcut. Tests cover unit inversion, mixed-prime denominator products, and infinity handling.

### 4. A stationary start is available without knowing the factors

With stationary_start=True, the implementation samples \((a,b)\) uniformly modulo \(N\), accepts it when \(\gcd(a,b,N)=1\), returns any proper GCD immediately, and resamples the zero vector. By CRT, the accepted pair is uniform in the primitive-pair product; projection to the two projective lines is independent and uniform. The coupled walk therefore starts in its exact stationary distribution.

This removes the need for a burn-in in the experiment. It is an implementation option, not a new theorem, and should be benchmarked against the historical root start.

## Benchmark evidence is not yet decision-grade

The existing benchmark runner's documented example uses three trials and small factor sizes (12–16 bits, with one 12-by-20 unbalanced case). It is a correctness smoke test, not a performance study.

Other limitations:

- factor_iid_projective samples only the affine chart, omitting infinity.
- The walk benchmark has historically used the fixed \(N^{1/4}\) budget and root start; it has not yet compared the new stationary and adaptive modes.
- Product-tree coefficient work is estimated, while remainder-tree work, GCD calls, modular inversions, and actual walk steps are not fully instrumented.
- tracemalloc is Python allocation tracing, not process RSS.
- The Brent baseline is Python code, not a tuned native implementation; ECM is absent.
- The prime generator uses a deterministic 64-bit Miller–Rabin base set. Do not extend scenarios past that proven range without changing the primality test.
- T36's finite-field validators check exact small cases, not the external expansion theorem or its unknown exceptional-prime threshold. The current tiny benchmark sizes are not evidence that the asymptotic hypotheses are active.

Do not quote current timing output as evidence of competitiveness.

## Work performed in this audit

1. Added a GitHub Actions workflow to run the complete pytest suite on pushes to main and pull requests.
2. Fixed setuptools package discovery so pip install -e ".[test]" works; the documentation directories are no longer mistaken for Python packages.
3. Added exact batch denominator-GCD handling and batch inversion to the Berggren sampler.
4. Added optional stationary initialization and geometrically growing, target-only sample batches.
5. Added tests for batch inversion, mixed denominator factors, infinity handling, and adaptive search.
6. The first full CI run exposed a pre-existing incorrect determinant test example: (1,13) and (1,17) have determinant 4, not a value divisible by 7. The test now uses the intended pair (1,3), (1,17), whose determinant is 14.

The workflow has executed and exposed issues as described above. The final state of the latest full-suite run should be checked in the Actions tab before treating the changes as validated.

## Recommended next work, in order

1. **Make operation counts exact.** Instrument polynomial coefficient products, remainder reductions, GCDs, inversions, walk transitions, and peak process RSS. Record per-stage timings, not just total time.
2. **Replace the schoolbook polynomial backend.** Evaluate a vetted fast polynomial library over composite moduli. Retain exact cross-checks against the current schoolbook implementation on small semiprimes. Never use a remainder algorithm that silently inverts a nonunit.
3. **Benchmark the new modes.** Compare root versus stationary initialization and fixed versus adaptive batches on balanced and strongly unbalanced semiprimes.
4. **Use fair baselines.** Compare against optimized native Brent/Pollard rho and ECM. Keep all searches target-only and retain seeds, raw results, and machine details.
5. **Revisit the tree-navigation track only with a concrete target-path implementation.** T32–T34 are mathematically valuable, but their contribution to end-to-end performance remains unmeasured.

## Decision gate

Continue investing in the randomized Berggren factorizer only if the optimized batch stage brings total work and memory into a competitive range. If the required all-pairs discriminant remains substantially more expensive than rho, preserve T35–T36 as mathematical results and redirect practical effort toward the deterministic target-tree navigation track or other uses of the modular orbit structure.

No T37 theorem is recommended at this stage.
