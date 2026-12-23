# T35 computational follow-up

This directory contains reproducible experiments supporting T35. They are
not additional theorem statements and do not establish a quantitative mixing
bound for the original Berggren walk.

## Components

- t35_projective.py retains a standard-library reference implementation of
  polynomial multiplication, monic remainders, product/remainder trees, split
  discriminants, cross-resultants, and recursive recovery when a batch GCD
  equals N. The optional FLINT backend uses optimized polynomial products and
  monic remainder trees; it does not call field-only discriminant routines.
- run_t35_benchmarks.py compares IID samples from the full projective product
  space, IID samples restricted to the affine chart, root/stationary Berggren
  walks with fixed/adaptive sample schedules, adaptive IID projective sampling,
  and an instrumented Brent rho baseline.
  Semiprimes are generated reproducibly; each search routine receives only
  N and its own pseudorandom generator. The known factors are retained only
  by the outer harness for checking whether the returned value is a factor.
- t35_mixing_diagnostics.py computes exact finite-field lag-return
  probabilities and root-start total-variation distances for the projective
  chain. These are finite computations, not a proof of a uniform mixing rate.

## Reproduce

From the repository root, run:

    python benchmarks/run_t35_benchmarks.py --scenarios 12x12,16x16,12x20 --trials 3 --seed 20261222 --csv benchmarks/t35_results.csv

For the optional FLINT backend, install it and compare both implementations:

    python -m pip install -e ".[test,fast]"
    python benchmarks/run_t35_benchmarks.py --backends python,flint --scenarios 12x12,16x16,12x20 --trials 3 --seed 20261222 --csv benchmarks/t35_backends.csv

    python benchmarks/t35_mixing_diagnostics.py --primes 5,11,31,101 --max-lag 8 --max-steps 12 --csv benchmarks/t35_lag_diagnostics.csv

    pytest tests/test_t35_projective_algorithms.py

The scenario 12x20 is unbalanced; 12x12 and 16x16 are balanced.
The seed and trial order determine both the generated semiprimes and the
independent per-algorithm random streams. The CSV intentionally does not
contain the hidden factors or target paths.

## Arithmetic and interpretation

Polynomial coefficients are represented low-degree first. The discriminant
is evaluated as the signed product of P'(x_i) at the roots of the monic
split polynomial P(T)=product(T-x_i). The product/remainder tree is valid
over composite residue rings because every divisor used in reduction is
monic; no inverse of an arbitrary coefficient is required.

The standard-library reference backend uses schoolbook polynomial
multiplication. The optional FLINT backend accelerates polynomial products and
monic remainder operations over the composite ring Z/NZ. Direct FLINT
discriminant and resultant routines are not used because they reject composite
moduli. Neither backend is currently claimed to beat Pollard rho.

### When a batch GCD is N

A batch GCD equal to N means that collisions occurred in both prime
components; it does not mean that any one pair collided in both. The
implementation removes duplicate residues modulo N and then recursively
checks (i) discriminants within the two sub-batches and (ii) cross-resultants
between them. A proper GCD from any subproblem is a factor. With distinct
affine residues modulo N, a pair cannot collide modulo both distinct prime
factors, so any existing selective pair can be isolated by subdivision.

If all remaining pairs collide in both components only because the samples
were identical modulo N, removing duplicates correctly removes that
non-informative evidence; another batch is needed.

### What is counted

The benchmark records wall time, Python-traced peak allocation, successes,
sample count, Berggren walk steps, product-tree multiplication count,
an estimate of coefficient products in the product tree, remainder-tree
call count, and Brent rho iterations, modular multiplications, GCD calls,
and batches. Product-tree operation estimates and rho modular-operation
counts are different kinds of work; do not compare them as if they were
identical machine instructions.

tracemalloc measures Python-traced allocations, not process RSS. Timings
are sensitive to Python version, CPU, interpreter warm-up, and tracing
overhead. Use repeated runs and retain raw CSV before drawing performance
conclusions.

## Mathematical limitations

T35 proves factor extraction conditional on a selective projective
collision. It does not prove that successive observations of one Berggren
walk are independent or give a quantitative mixing rate. Under a stationary
uniform start on P^1(F_p), the exact lag-k return probability is

    trace(P_p^k)/(p+1),

where P_p is the transition matrix. It need not equal the IID value
1/(p+1). The diagnostics compute these quantities for small finite fields.

The coupled walk modulo pq uses the same A/B/C choices in both components.
Its joint transition is not the product of two independent local chains.
Consequently, local collision probabilities alone do not determine the
selective-collision probability.

T36 now supplies a theoretical expected selective-collision upper bound
(O(\sqrt p+\log N)) for the original coupled walk, under its stated
large-prime hypotheses. That theorem does not change the interpretation of
these measurements: the benchmark remains a correctness and measurement
baseline, not evidence of a competitive factoring algorithm. ECM and GNFS
are not included as baselines.


## T36 theoretical result

The T36 proof combines a two-step singular-value contraction, obtained by
transferring squarefree expansion to the exact Gram-step support, with the
Markov-chain birthday theorem. It proves an expected
\(O(\sqrt p+\log N)\) selective-collision upper bound for sufficiently large
distinct prime factors \(p<q\). It explicitly does not assume independent
successive observations or replace the coupled operator by a tensor product
of marginal chains.

The proof and exact finite checks are in
[../proofs/T36-dependent-selective-collisions.md](../proofs/T36-dependent-selective-collisions.md)
and [../docs/T36-computational-followup.md](../docs/T36-computational-followup.md).
The result bounds walk steps only. Determinant/GCD scans, batch discriminants,
polynomial operations, subdivision, memory, and wall time still need to be
measured before any factoring-performance comparison.

## Practical implementation updates

The Berggren sampler now has three target-only modes: the historical root
start, an exact stationary random start, and geometrically growing adaptive
batches. The stationary start samples a uniform pair modulo N and accepts it
only when gcd(a,b,N)=1; a proper GCD is returned immediately. The accepted
pair projects to independent uniform projective states modulo the prime
components by CRT. This is an implementation of the T30 state-space result,
not an extra theorem.

Projective states remain homogeneous through the walk. Nonzero denominator
checks are batched, and all unit denominators are inverted with one modular
inverse rather than one inverse per sample. The common point at infinity is
handled separately; a nonunit numerator there directly exposes a factor.

The runner compares IID full-projective and IID affine sampling, adaptive IID
full-projective sampling, root-start and stationary-start Berggren walks,
fixed and adaptive batch schedules, and Brent rho. The full-projective
sampler draws N-primitive residue pairs, which project by CRT to independent
uniform projective points (including infinity). Adaptive IID and adaptive
Berggren use the same geometric checkpoint schedule and the same incremental
discriminant backend, so their collision-search efficiency can be compared
directly.
The affine-only sampler remains as a separate control. The runner records
the selected backend, unique observations, observations converted to affine
coordinates, actual fallback reprocessing, walk steps, denominator-product
GCDs, inversions, incremental discriminant batches, wall time, and
Python-traced peak allocation. The FLINT adaptive path updates the cumulative
discriminant via Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2 and only invokes full
subdivision when a combined GCD is N. Product-tree coefficient estimates remain
estimates, not measured FLINT or Python instruction counts. The Python
reference backend is the default so a standard-library installation remains
usable; request `--backends python,flint` explicitly to include FLINT.

The FLINT implementation is optional and must be installed with
`python-flint`. Its discriminant and cross-difference outputs are checked
against the pure-Python reference over composite moduli, including semiprime
examples. FLINT's native discriminant and resultant methods reject composite
coefficient moduli, so the implementation deliberately computes both through
monic product/remainder trees. Passing these arithmetic checks establishes
exact agreement on tested cases, not a performance advantage. Use repeated
larger runs and retain raw CSV before drawing any timing conclusion.

The separate GitHub Actions workflow
[`.github/workflows/factor-benchmarks.yml`](../.github/workflows/factor-benchmarks.yml)
runs medium-size cases (20x20, 20x28, 24x24, and 24x32 factor bits) and stores
the raw CSV as a workflow artifact. It can also be launched manually from the
repository's Actions tab. These sizes remain exploratory and should be
increased as runtime and memory permit.


## Adaptive affine IID factorization

`factor_iid_affine_adaptive` samples independent residues directly in
`Z/NZ`, instead of generating a Berggren path or sampling and normalizing
full projective vectors. By CRT, each sample is independently uniform in
`F_p x F_q). In a prime component the affine sample space has exactly
`ell` values, so the probability of at least one collision after `m`
independent samples is

```
C_ell(m) = 1 - product_{j=0}^{m-1} (1 - j/ell)
```

for `m <= ell`. A collision in exactly one component is detected by the
GCD of the split-polynomial discriminant with `N`. This is the affine
specialization of T35 with all projective denominators equal to one. The
affine chart omits infinity, so its per-component birthday probability is
slightly higher than uniform sampling from the full projective line.

The sampler uses geometrically growing checkpoints. Its FLINT backend
maintains the cumulative discriminant using
`Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2`, scans individual new-root collision
certificates, and invokes exact T35 subdivision if an aggregate batch GCD is
`N`. It uses only `N` and its random generator. Unlike the Berggren walk,
it needs no trajectory state, projective normalization, denominator
inversion, or mixing assumption.

The medium benchmark now compares this adaptive affine sampler against
fixed affine sampling, full-projective IID sampling, adaptive full-projective
IID sampling, Berggren walks, and Brent rho. The experiment isolates whether
removing walk and normalization overhead makes the T35 collision detector
more competitive, especially on unbalanced semiprimes.
