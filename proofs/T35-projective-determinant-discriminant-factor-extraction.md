---
id: T35
type: proof
title: Projective Determinant GCD and Binary Discriminant Factor Extraction
---

## Proof

**(a) Pairwise projective collision test.**

Since \(\gcd(a_i,b_i,N)=1\), no prime \(\ell\mid N\) divides both
coordinates. Thus \((a_i,b_i)\) is nonzero modulo each prime factor of
\(N\). Two nonzero vectors in the two-dimensional vector space
\(\mathbb F_\ell^2\) determine the same point of the projective line exactly
when they are linearly dependent. In dimension two, linear dependence is
equivalent to the vanishing of their determinant:

\[
a_i b_j-b_i a_j=0\quad\text{in }\mathbb F_\ell.
\]

This proves the equivalence. Since \(N=\rho\sigma\) is squarefree, the GCD
of \(D_{ij}\) with \(N\) is determined by divisibility by \(\rho\) and
\(\sigma\), giving the four cases in the statement.

**(b) Binary-discriminant batch identity.**

For a split binary form
\(F(X,Y)=\prod_i(\alpha_iX+\beta_iY)\), the normalized discriminant is

\[
\operatorname{Disc}(F)
=
\prod_{i<j}(\alpha_i\beta_j-\alpha_j\beta_i)^2.
\]

Here \(\alpha_i=b_i\) and \(\beta_i=-a_i\). Therefore

\[
\alpha_i\beta_j-\alpha_j\beta_i
=b_i(-a_j)-b_j(-a_i)
=a_i b_j-b_i a_j
=D_{ij}.
\]

Substitution gives the displayed product identity.

A prime \(\ell\) divides a finite product if and only if it divides at
least one factor. Because every factor in the discriminant is a square,
\(\ell\mid\operatorname{Disc}(F)\) if and only if some \(D_{ij}\) vanishes
modulo \(\ell\). Part (a) identifies this with a projective collision.
Applying this separately to \(\rho\) and \(\sigma\), and using that \(N\)
is squarefree, gives the batch GCD formula.

The batch statement deliberately records whether *some* collision occurs
in each prime component. The colliding pair can be different in the two
components. Therefore a batch GCD of \(N\) is possible even when individual
pairwise GCDs include proper factors.

**(c) Affine polynomial specialization.**

Because every \(b_i\) is a unit modulo \(N\), the residue
\(t_i=a_i b_i^{-1}\) is defined. For each pair,

\[
D_{ij}
=a_i b_j-b_i a_j
\equiv b_i b_j(t_i-t_j)\pmod N.
\]

Multiplying the squares over all \(i<j\), each \(b_i\) occurs in exactly
\(m-1\) pair factors. Thus

\[
\prod_{i<j}D_{ij}^2
\equiv
\left(\prod_i b_i^{2(m-1)}\right)
\left(\prod_{i<j}(t_i-t_j)^2\right)
\pmod N.
\]

The second product is the discriminant of the monic polynomial
\(P(T)=\prod_i(T-t_i)\). This proves the congruence. The first factor is
a unit modulo \(N\), so multiplying by it does not change the GCD with
\(N\).

**(d) Collision probability for independent uniform samples.**

The projective line over \(\mathbb F_\ell\) has \(\ell+1\) points. For
independent uniform draws with replacement, the first point is unrestricted.
Conditional on the first \(j\) draws being distinct, the next draw avoids
them with probability \(1-j/(\ell+1)\). Multiplication over
\(j=0,\ldots,m-1\) gives the probability of no collision. Its complement
is \(C_\ell(m)\). For independent samples in the product of the two
projective lines, the two component sample lists are independent. A proper
batch GCD occurs exactly when one component has a collision and the other
does not, giving the stated expression.

**(e) Stationary distribution of the random Berggren walk.**

By T01, the factor-pair generators are represented by invertible
\(2\times2\) integer matrices with determinants \(+1,-1,+1\). Hence each
generator induces a permutation of the finite primitive-pair set
\(\mathcal U_M\). The transition matrix of the random walk is the average
of the three corresponding permutation matrices. It is therefore
doubly stochastic, so the uniform distribution is stationary.

T30 establishes that the forward orbit of the root is all of
\(\mathcal U_M\). Since the generators are permutations of a finite set,
their inverses are positive powers of themselves. The directed transition
graph is consequently strongly connected, so the chain is irreducible.
T31 supplies the self-loop \(A(0,1)=(0,1)\). An irreducible finite chain
with a self-loop is aperiodic. The standard finite-state Markov-chain
convergence theorem now implies convergence to its unique stationary
distribution, which is uniform.

For a prime \(\ell\mid M\), T30's CRT product structure makes the projection
of the uniform distribution on \(\mathcal U_M\) uniform on
\(\mathcal U_\ell=\mathbb F_\ell^2\setminus\{(0,0)\}\). Every point of
\(\mathbb P^1(\mathbb F_\ell)\) has exactly \(\ell-1\) nonzero vector
representatives. The induced projective distribution is therefore uniform.
This proves (e).

No part of this proof supplies a rate of convergence or an independence
claim for successive samples from one walk.
