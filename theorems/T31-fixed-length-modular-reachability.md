---
id: T31
type: theorem
title: Fixed-Length Modular Reachability and Saturation Horizon
depends_on: [T30]
variables: [M, U_M, G_M, Delta_M, e, R_M, d, r, eta_M, N]
---

## Summary

> For every odd modulus, the exact-length Berggren reachability graph has a self-loop and is strongly connected. Consequently, after at most twice its directed diameter, every starting residue pair can reach every target residue pair in every exact continuation length. Fixed-length modular pruning is therefore limited to shorter remaining horizons, where it can genuinely eliminate prefixes.

## Definitions

Let \(M\ge3\) be odd, and let \(U_M\) be the primitive residue-pair set from T30. Regard \(U_M\) as a directed graph whose edges are

\`\`\`
(p,q) -> A(p,q), B(p,q), C(p,q) (mod M).
\`\`\`

For \(u\in U_M\) and \(d\ge0\), define the exact-length reachable set

\`\`\`
R_(M,d)(u) = { G_w u : w in {A,B,C}*, |w|=d }.
\`\`\`

Let \(\Delta_M\) be the directed diameter of this graph, namely the maximum, over all ordered pairs \(u,v\in U_M\), of the length of a shortest directed path from \(u\) to \(v\). Define

\`\`\`
eta_M = 2 Delta_M.
\`\`\`

The root pair is \(r=(1,3)\), and let \(e=(0,1)\) denote the axis pair.

## Statement

**(a) Aperiodicity by an explicit self-loop.** The pair \(e=(0,1)\) belongs to \(U_M\), and

\`\`\`
A(e) = e.
\`\`\`

Thus the directed graph is strongly connected by T30 and contains a self-loop.

**(b) Exact-length saturation.** For every \(u,v\in U_M\) and every integer \(d\ge\eta_M\), there exists a word \(W\in\{A,B,C\}^*\) of exactly \(d\) letters such that

\`\`\`
W(u) = v (mod M).
\`\`\`

Equivalently,

\`\`\`
R_(M,d)(u) = U_M    for every u in U_M and d >= eta_M.
\`\`\`

In particular, the root exact-depth orbit is the entire modular orbit at every depth \(d\ge\eta_M\), not merely at some sufficiently large depths.

**(c) Explicit finite upper bound.** A shortest directed path in a graph with \(|U_M|\) vertices has length at most \(|U_M|-1\). By T30,

\`\`\`
|U_M| = J_2(M)
      = product_(ell^e || M) (ell^(2e) - ell^(2e-2)),
\`\`\`

where \(J_2\) is the second Jordan totient function. Hence

\`\`\`
eta_M <= 2 (J_2(M) - 1).
\`\`\`

This is a general finite bound, not a claim that it is sharp. The actual saturation depth can be much smaller.

**(d) Factoring consequence: a finite-depth no-go horizon.** Suppose a candidate prefix has modular factor-pair state \(u\), the target lies at a known total tree depth, and exactly \(d\) moves remain. If \(d\ge\eta_M\), every possible target pair residue \(v\in U_M\) is reachable in exactly \(d\) moves.

Therefore no exact-length modular test modulo \(M\), using only the terminal factor-pair state or its odd-leg product, can reject that prefix for failure to reach the target residue once \(d\ge\eta_M\).

For a finite collection of odd moduli \(m_1,\ldots,m_s\), combine them into \(M=\operatorname{lcm}(m_1,\ldots,m_s)\). The same obstruction applies whenever the remaining length is at least \(\eta_M\).

**(e) Useful short-horizon test.** For \(d<\eta_M\), define the set of odd-leg residues reachable from prefix \(u\) in exactly \(d\) moves:

\`\`\`
P_(M,d)(u) = { p*q mod M : (p,q) in R_(M,d)(u) }.
\`\`\`

If the known target odd leg \(N\) satisfies

\`\`\`
N mod M not in P_(M,d)(u),
\`\`\`

then the prefix cannot reach the target in the specified number of remaining moves and may be safely pruned.

For example, the target pair \((11,13)\) is reached by the path \(C^5\) and has \(N=143\). Modulo \(35\), the target odd-leg residue is \(3\). At prefix depths \(2,3,4\), the exact-length product test has respectively:

| Prefix depth | Remaining moves | Distinct prefix residues | Prefixes passing the product test |
| :-- | --: | --: | --: |
| 2 | 3 | 9 | 4 |
| 3 | 2 | 27 | 5 |
| 4 | 1 | 81 | 6 |

Thus this short-horizon test rejects \(5/9\), \(22/27\), and \(75/81\) of the distinct modular prefix states, respectively, while retaining the actual target path.

## Scope and limitations

The test in (e) is a necessary modular condition, not a sufficient integer factorization condition. It is useful only when the total target depth or a sufficiently narrow remaining-depth interval is known. T31 does not determine the target depth from \(N\).

The saturation horizon is controlled by the directed diameter. The bound in (c) is quadratic in the modulus scale and is deliberately conservative; no logarithmic diameter bound is asserted here.
