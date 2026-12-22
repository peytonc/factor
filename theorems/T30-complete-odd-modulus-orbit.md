---
id: T30
type: theorem
title: Complete Odd-Modulus Orbit and Unrestricted Residue-Pruning Obstruction
depends_on: [T01, T06]
variables: [M, R_M, U_M, Phi, omega, ell, e, m_i, L]
---

## Summary

> For every odd modulus, the Berggren factor-pair orbit is exactly the set of primitive residue pairs. This gives exact orbit cardinalities, prime-power fibers, and full CRT product structure. Separately, for every modulus, unrestricted modular reachability cannot eliminate a valid candidate prefix: any prefix can be continued to match the target state modulo any finite collection of moduli.

## Definitions

Let \(M\ge 2\), let \(R_M=\mathbb Z/M\mathbb Z\), and let the factor-pair generators be

\`\`\`
A = [[1, 0], [2, 1]],
B = [[0, 1], [1, 2]],
C = [[0, 1], [-1, 2]].
\`\`\`

The root factor pair is \(r=(1,3)^T\). For odd \(M\), define the primitive-pair set

\`\`\`
U_M = { (p,q) in R_M^2 : gcd(p,q,M) = 1 }.
\`\`\`

Here the gcd condition is independent of the chosen integer representatives of the residue classes.

Define the state projection

\`\`\`
Phi(p,q) = (p^2, q^2, pq) in R_M^3,
\`\`\`

and let \(O_M\) denote the orbit of the root state under the three factor-state generators from T01. Let \(\omega(M)\) be the number of distinct prime divisors of \(M\).

## Statement

**(a) Complete primitive-pair orbit.** For every odd \(M\ge 3\), the factor-pair orbit of \((1,3)^T\) under finite words in \(A,B,C\) is exactly \(U_M\).

Equivalently,

\`\`\`
{ G_w r : w in {A,B,C}* } = U_M.
\`\`\`

**(b) Complete state orbit and exact fibers.** For every odd \(M\ge 3\),

\`\`\`
O_M = Phi(U_M).
\`\`\`

For each state in \(O_M\), its preimage under \(\Phi\), restricted to \(U_M\), has exactly \(2^{\omega(M)}\) elements. More precisely, two primitive pairs have the same image under \(\Phi\) if and only if, modulo each prime-power component \(\ell^e\parallel M\), they differ by a simultaneous sign change of both coordinates.

Consequently,

\`\`\`
|O_M| = (1 / 2^omega(M))
        * product_(ell^e || M) (ell^(2e) - ell^(2e-2)).
\`\`\`

In particular, for a prime power,

\`\`\`
|O_(ell^e)| = ell^(2(e-1)) * (ell^2 - 1) / 2.
\`\`\`

**(c) Full CRT product and unit-product fibers.** If \(M=\prod_i \ell_i^{e_i}\), the CRT map identifies the global state orbit with the entire Cartesian product of the local state orbits:

\`\`\`
O_M  ~=  product_i O_(ell_i^e_i).
\`\`\`

Thus the synchronized subset described in T09 and T10 is the full product; the full-product and uniform prime-power fiber claims left open there follow.

For every unit residue \(a\in R_M^\times\), the number of states in \(O_M\) whose third coordinate is \(a\) is exactly

\`\`\`
phi(M) / 2^omega(M).
\`\`\`

**(d) No-go theorem for unrestricted modular residue pruning.** This statement applies to every modulus \(M\ge2\), including even moduli.

Let \(m_1,\ldots,m_s\ge2\) be any finite collection of moduli, let \(L=\operatorname{lcm}(m_1,\ldots,m_s)\), and let \(u\) and \(v\) be any two actual nodes of the Berggren tree, represented by their three-coordinate states. There exists a finite continuation word \(W\in\{A,B,C\}^*\) such that

\`\`\`
W(u) = v (mod L).
\`\`\`

Therefore the continuation matches the target state simultaneously modulo every \(m_i\), including its odd-leg residue.

**Factoring consequence.** No finite collection of modular residue tests, with the number of remaining moves unrestricted, can eliminate a valid candidate prefix solely because that prefix cannot eventually reach the target residue. Every such prefix can be continued to match the actual target state modulo the common modulus.

This is a reachability impossibility result, not a claim that modular arithmetic is useless. It does not apply when the continuation length is fixed or bounded, when additional path constraints are imposed, or when non-modular information such as exact integer-height bounds is used. Fixed-length modular reachability may still eliminate prefixes.

## Scope and limitations

Part (a)--(c) characterizes the complete orbit and its CRT structure for odd moduli. Part (d) is stronger in a different direction: it holds for all moduli by the strong-connectivity result of T06. The theorem rules out only pruning based on eventual modular reachability with unrestricted continuation length; it does not rule out depth-constrained, height-constrained, or otherwise enriched tests.
