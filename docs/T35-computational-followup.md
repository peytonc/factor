# T35 computational follow-up: implementation and evidence

## Purpose

This follow-up records computational work that complements T35 without
silently extending its theorem claims. T35 proves exact factor extraction
conditional on a selective projective collision. It does not prove a
quantitative collision time for a single Berggren trajectory.

## Exact algorithmic implementation

The benchmark module implements the binary-discriminant identity through a
monic split polynomial. A balanced product tree constructs

    P(T) = product_i (T - t_i)  in (Z/NZ)[T].

A remainder tree evaluates P' at all roots. The signed product of those
values is the discriminant modulo N. Polynomial reduction is by monic
divisors, so the implementation does not invert arbitrary coefficients in
the composite ring Z/NZ.

Adaptive FLINT updates use Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2. The batch
product and cross-resultant are prepared first, then the updated discriminant
GCD is checked before multiplying the cumulative polynomial by the batch
polynomial. When the checkpoint finds a factor, that final polynomial merge
is skipped. The benchmark counters distinguish completed merges from merges
avoided at successful checkpoints.

The standard-library backend is an exact reference implementation with
schoolbook coefficient multiplication. The optional FLINT backend uses
optimized polynomial multiplication and monic remainder operations over
Z/NZ. Both backends avoid arbitrary coefficient inversion in the composite
ring; the FLINT path is the performance-oriented implementation, while the
standard-library path remains the correctness oracle.

## Full-batch GCD equal to N

A batch GCD equal to N is ambiguous. It says that the batch has a collision
in both prime components, potentially through different pairs. The FLINT
implementation removes repeated affine residues modulo N and builds one
balanced product tree. It computes the per-root derivative products, which
are the products of all differences from each root to the other roots.

If any derivative has a proper GCD with N, that is already a factor witness.
Otherwise, an ambiguous derivative with GCD N is resolved through the
existing tree. The sibling nodes on that leaf's path to the root partition
all other observations. Their polynomial evaluations either expose a proper
GCD or identify a GCD-N block, which is descended in place until a single
pairwise difference is isolated. Cross-block recovery similarly builds the
right-hand product tree once, evaluates it at all left roots, and descends
that retained tree for an ambiguous point.

This avoids recursively rebuilding sub-batch product trees and repeatedly
recomputing cross-resultants. The added regression constructs four distinct
units modulo 35 whose individual derivative GCDs are all 35, forcing this
tree-guided fallback. For distinct residues modulo a squarefree semiprime
N=pq, no pair can be congruent in both prime components: that would make the
two residues equal modulo N and they would have been deduplicated.

If no selective pair remains, the routine returns no factor and the caller
must collect another batch. A GCD equal to N is never reported as a factor.

## Target-only experimental boundary

The IID affine sampler, Berggren sampler, and Brent rho baseline take N and a
per-method pseudorandom generator only. The benchmark harness generates
reproducible semiprimes, retains p and q outside the search functions, and
uses them only to verify a returned divisor. CSV output omits p, q, and tree
paths.

The harness records elapsed time, Python-traced peak allocation, success,
sample and walk counts, product-tree multiplication counts, an estimate of
coefficient products in the product tree, remainder-tree call estimates,
and Brent rho iterations, modular multiplications, GCD calls, and batches.
Product-tree coefficient work and rho modular work are different operation
types and should not be compared as if they were identical instructions.
Python tracemalloc is not process RSS.

## Dependence diagnostic

Let P_p be the transition matrix of the original A/B/C walk projected to
P^1(F_p). Under the uniform stationary distribution,

    Pr[X_0 = X_k] = trace(P_p^k)/(p+1).

This follows by averaging the diagonal entries of P_p^k. The IID comparison
is 1/(p+1), which need not agree with the Markov-chain return probability.
The diagnostic computes this quantity exactly as a rational number for
small primes, along with exact root-start total-variation distances.

These finite calculations demonstrate dependence; they do not prove a
uniform mixing-time bound. In particular, the joint walk modulo pq uses the
same random A/B/C letter in both prime components. Its transition operator
is a coupled operator, not the product of two independent local chains.

## Evidence and conclusion

The exact arithmetic tests exercise the discriminant identity, composite-ring
polynomial operations, cross-resultants, the mixed-batch GCD=N example, and
target-only factoring entry points. They are regression checks, not a proof
of an asymptotic runtime.

The benchmark runner is intentionally separate from pytest assertions.
Timing and memory are platform-dependent and should be established with
multiple seeds and saved CSV output. This contribution makes those tests
reproducible; it does not assert that the Berggren method is competitive.

The current evidence supports a conservative conclusion:

- T35's projective determinant and discriminant identities are sound.
- Tree-guided subdivision resolves a GCD of N while reusing the existing
  product tree instead of rebuilding nested sub-batch trees.
- Successive observations from one walk are dependent.
- No quantitative mixing theorem for the original forward walk is added.
- No advantage over optimized Pollard rho is established.

The next mathematical question is the dependent selective-collision time
for the coupled walk modulo pq. That is the subject of the proposed T36
research prompt.
