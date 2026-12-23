---
id: T35
type: theorem
title: Projective Determinant GCD and Binary Discriminant Factor Extraction
depends_on: [T01, T30, T31]
variables: [N, rho, sigma, m, a_i, b_i, D_ij, F, Delta, ell, P, t_i]
---

## Summary

> A collision between two primitive projective factor-pair states modulo exactly one prime divisor of an odd semiprime is detected by the GCD of their determinant with the semiprime. For a batch of states, all pairwise determinant tests combine exactly into the discriminant of one split binary form. The theorem also identifies the stationary distribution of the simple random Berggren walk, without asserting a mixing-time bound.

## Definitions

Let \(N=\rho\sigma\), where \(\rho\ne\sigma\) are odd primes. Let
\(u_i=(a_i,b_i)\in\mathbb Z^2\), for \(1\le i\le m\), be
\(N\)-primitive pairs:

\[
\gcd(a_i,b_i,N)=1.
\]

This is the exact condition needed here: each pair must remain nonzero
modulo both prime factors. Integer-primitive pairs are a special case.

Assume the pairs represent distinct rational projective points, so that

\[
D_{ij}=a_i b_j-b_i a_j\ne0
\qquad (i<j).
\]

For a prime \(\ell\mid N\), the reduction of each pair is nonzero in
\(\mathbb F_\ell^2\), and therefore determines a point
\([a_i:b_i]\in\mathbb P^1(\mathbb F_\ell)\).

Define the split binary form

\[
F(X,Y)=\prod_{i=1}^{m}(b_iX-a_iY)
\]

and its normalized binary discriminant

\[
\Delta(F)=\prod_{1\le i<j\le m}D_{ij}^{\,2}.
\]

For \(m=1\), the empty product is \(1\).

## Statement

**(a) Pairwise projective collision test.** For every prime \(\ell\mid N\),

\[
[a_i:b_i]=[a_j:b_j]\text{ in }\mathbb P^1(\mathbb F_\ell)
\quad\Longleftrightarrow\quad
D_{ij}\equiv0\pmod\ell.
\]

Consequently,

\[
\gcd(D_{ij},N)=
\begin{cases}
\rho,&\text{the pair collides modulo }\rho\text{ but not }\sigma,\\
\sigma,&\text{the pair collides modulo }\sigma\text{ but not }\rho,\\
N,&\text{the pair collides modulo both},\\
1,&\text{the pair collides modulo neither}.
\end{cases}
\]

Thus a single selective projective collision yields a nontrivial factor of \(N\).

**(b) Binary-discriminant batch identity.** The discriminant of the split binary form is exactly the product of all pairwise determinant squares:

\[
\boxed{
\operatorname{Disc}(F)
=
\prod_{i<j}(a_i b_j-b_i a_j)^2
=
\Delta(F).
}
\]

For each prime \(\ell\mid N\),

\[
\ell\mid\operatorname{Disc}(F)
\quad\Longleftrightarrow\quad
\text{at least one pair of sampled projective points collides modulo }\ell.
\]

It follows that

\[
\boxed{
\gcd(\operatorname{Disc}(F),N)
=
\prod_{\substack{\ell\in\{\rho,\sigma\}:\\
\text{the sample contains a collision modulo }\ell}}\ell.
}
\]

In particular, the batch GCD is a proper factor precisely when the sample
contains a collision modulo one prime component and no collision modulo the
other.

**(c) Affine polynomial specialization.** Suppose every \(b_i\) is a unit
modulo \(N\). Define

\[
t_i=a_i b_i^{-1}\pmod N,\qquad
P(T)=\prod_{i=1}^{m}(T-t_i).
\]

Then

\[
\boxed{
\Delta(F)\equiv
\left(\prod_{i=1}^{m}b_i^{\,2(m-1)}\right)
\operatorname{Disc}(P)\pmod N.
}
\]

The prefactor is a unit modulo \(N\), so

\[
\gcd(\Delta(F),N)=\gcd(\operatorname{Disc}(P),N).
\]

Thus the projective batch test can be evaluated through an ordinary monic
polynomial discriminant whenever this affine chart is valid.

**(d) Collision probability for independent uniform samples.** If
\(m\) points are sampled independently and uniformly from
\(\mathbb P^1(\mathbb F_\ell)\), the probability that at least one collision
occurs is

\[
C_\ell(m)=
1-\prod_{j=0}^{m-1}
\left(1-\frac{j}{\ell+1}\right),
\qquad 0\le m\le \ell+1,
\]

and \(C_\ell(m)=1\) for \(m>\ell+1\).

For independent uniform samples from
\(\mathbb P^1(\mathbb F_\rho)\times\mathbb P^1(\mathbb F_\sigma)\),
the probability that the batch GCD is a proper factor is

\[
C_\rho(m)\bigl(1-C_\sigma(m)\bigr)
+
C_\sigma(m)\bigl(1-C_\rho(m)\bigr).
\]

This probability formula assumes independent uniform projective samples;
it is not a claim about successive observations from a random walk.

**(e) Stationary distribution of the random Berggren walk.** Fix an odd
modulus \(M\ge3\). Starting from any primitive residue pair in
\(\mathcal U_M\), choose A, B, or C independently with probability \(1/3\)
at each step. The resulting finite Markov chain has the uniform distribution
on \(\mathcal U_M\) as its unique stationary distribution, and its
distribution converges to uniform as the number of steps tends to infinity.

Its stationary projection to \(\mathbb P^1(\mathbb F_\ell)\), for every
prime \(\ell\mid M\), is uniform.

## Scope and limitations

The theorem establishes exact factor extraction **conditional on a selective
collision**. It does not establish how quickly a Berggren walk produces such
a collision, a quantitative mixing bound, independence of samples taken
along one walk, or a factoring runtime.

A batch GCD equal to \(N\) is ambiguous: collisions may have occurred in both
prime components, possibly for different pairs of samples. It does not mean
that every individual pair collides modulo both primes. The batch must then
be subdivided or its individual determinant GCDs inspected. Repeated
identical rational projective points should be removed before forming the
discriminant, since they make the integer discriminant zero.

If an affine denominator \(b_i\) is not a unit modulo \(N\), first compute
\(\gcd(b_i,N)\). A proper GCD already factors \(N\). If \(N\mid b_i\), the
point is at infinity in both prime components; such points can be omitted
from an affine batch after duplicates are removed. The homogeneous binary
discriminant identity in (b) requires no affine-chart assumption.

The algebraic results apply to primitive integer pairs, including Berggren
tree nodes. They do not claim that the resulting collision method improves
on Pollard rho or any other conventional factoring algorithm.
