---
id: T36
type: theorem
title: Dependent Selective Collisions in the Coupled Berggren Walk
depends_on: [T30, T35]
variables: [N, p, q, P_l, K_pq, mu, nu, eta, Lambda, tau_sel, theta, T, L]
---

## Definitions

Let \(p<q\) be distinct odd primes and \(N=pq\). Write a projective state as
\([a:b]\in\mathbb P^1(\mathbb F_\ell)\). The original Berggren factor-pair
matrices, acting on column vectors, are

\[
A=\begin{pmatrix}1&0\\2&1\end{pmatrix},\quad
B=\begin{pmatrix}0&1\\1&2\end{pmatrix},\quad
C=\begin{pmatrix}0&1\\-1&2\end{pmatrix}.
\]

At each step choose \(A,B,C\) independently and uniformly. Let
\(X_n\in\mathbb P^1(\mathbb F_p)\) and
\(Y_n\in\mathbb P^1(\mathbb F_q)\) be the two reductions of the *same*
trajectory.

A selective collision is a pair \(0\le i<j\) for which exactly one of
\(X_i=X_j\) and \(Y_i=Y_j\) holds. Let \(\tau_{\rm sel}\) be the least
\(j\) for which such a pair occurs among \(X_0,\ldots,X_j\) and
\(Y_0,\ldots,Y_j\).

## Statement

**(a) Exact original projective chain.** For every odd prime \(\ell\), the
transition matrix on \(\mathbb P^1(\mathbb F_\ell)\) is

\[
P_\ell(x,y)=\frac13\sum_{g\in\{A,B,C\}}{\bf1}_{\{y=gx\}}.
\]

For finite \(x\),

\[
A(x)=\frac{x}{2x+1},\qquad
B(x)=\frac1{x+2},\qquad
C(x)=\frac1{2-x},
\]

where a zero denominator means \(\infty\). At infinity,

\[
A(\infty)=\frac12,\qquad B(\infty)=C(\infty)=0.
\]

Every generator is a permutation. The chain is irreducible, aperiodic, and
has the unique stationary distribution uniform on its \(\ell+1\) states.
For a stationary trajectory,

\[
\boxed{\Pr[X_0=X_k]=\frac{\operatorname{trace}(P_\ell^k)}{\ell+1}.}
\]

For the coupled trajectory, the exact operator is

\[
\boxed{
K_{p,q}=\frac13\left(
 A_p\otimes A_q+B_p\otimes B_q+C_p\otimes C_q
\right),
}
\]

not \(P_p\otimes P_q\). It is irreducible and aperiodic on the full product
\(\mathbb P^1(\mathbb F_p)\times\mathbb P^1(\mathbb F_q)\), with uniform
stationary law. Its stationary return probability is
\(\operatorname{trace}(K_{p,q}^k)/((p+1)(q+1))\). The two coordinate
trajectories are not independent.

**(b) Singular-value obstruction and two-step contraction.** The second
singular value of \(P_\ell\) is \(1\); the same is true of \(K_{p,q}\).
Thus no one-step singular-value mixing argument is available.

There are a finite set of exceptional primes and a constant
\(\theta\in(0,1)\) such that, whenever all prime factors of the squarefree
modulus \(M\) are outside that set, the original walk's averaging operator
satisfies

\[
\left\|P_M^2-\Pi_M\right\|_{2\to2}\le\theta.
\]

Here \(P_M\) is the action on any transitive projective state space obtained
from \(\mathbb P^1(\mathbb F_\ell)\) or a squarefree CRT product, and
\(\Pi_M\) is projection onto constants. In particular,

\[
\left\|P_M^k-\Pi_M\right\|_{2\to2}
\le\theta^{\lfloor k/2\rfloor}.
\]

This is a singular-value bound; it does not infer mixing from numerical
eigenvalues. The constants are non-explicit.

**(c) Selective-collision bound.** There are constants \(P_0,C>0\) such
that for all distinct primes \(P_0\le p<q\), from every initial projective
state,

\[
\boxed{
\mathbb E[\tau_{\rm sel}]
\le C\bigl(\sqrt p+\log(pq)\bigr).
}
\]

The search itself requires only \(N=pq\) and its random seed/state. The
factors appear only in the theorem's analysis. In the balanced regime, and
more generally when \(\log N=O(\sqrt p)\), this is \(O(\sqrt p)\).
No matching lower bound is asserted.

**(d) Factor extraction.** If the trajectory observations are represented
by primitive integer pairs \(u_i=(a_i,b_i)\), then a selective collision at
\(i,j\) is detected by

\[
\gcd(a_i b_j-b_i a_j,N)\in\{p,q\}.
\]

This is the determinant criterion of T35. The bound in (c) concerns
trajectory steps only; it does not assert that determinant scanning or
batch-polynomial processing is free.

## Scope

The upper bound uses the squarefree expansion theorem for groups with
perfect connected Zariski closure and the Markov-chain birthday theorem.
It is established only when both prime factors exceed a fixed finite
threshold. It is not a Poisson approximation, a lower bound, or a
practical runtime comparison with Pollard rho. It does not claim an
asymptotic \(O(\sqrt p)\) bound uniformly over arbitrarily unbalanced
semiprimes, because the proof retains the additive \(\log N\) term.
