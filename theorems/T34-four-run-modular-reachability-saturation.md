---
id: T34
type: theorem
title: Four-Run Modular Reachability Saturation
depends_on: [T28, T30]
variables: [M, m_i, p, q, r, s, d, e, x, y, z, w, x_i, y_i, z_i, w_i, P_i, D_i, U_M]
---

## Summary

> For every odd modulus, any primitive factor-pair residue can be taken to any other in exactly four maximal generator runs, with the fixed traversal pattern C-A-C-A. Consequently, exact run-length modular reachability is fully saturated from four runs onward.

## Definitions

Let \(M\ge3\) be odd, and let

\[
\mathcal U_M=\{(p,q)\in(\mathbb Z/M\mathbb Z)^2:
\gcd(p,q,M)=1\}
\]

be the primitive-pair set from T30. Write the source and target as
\(u=(p,q)\) and \(v=(r,s)\), and set

\[
d=q-p,\qquad e=s-r.
\]

A run word is written in traversal order: \(C^xA^yC^zA^w\) means apply
\(C^x\), then \(A^y\), then \(C^z\), then \(A^w\). All four exponents are
required to be positive, so the word has exactly four maximal runs.

## Statement

**(a) Four-run reachability.** For every odd \(M\ge3\) and every
\(u,v\in\mathcal U_M\), there exist positive integers \(x,y,z,w\) such that

\[
C^xA^yC^zA^w(u)=v\pmod M.
\]

The four-run pattern is independent of the source, target, and modulus.

**(b) Exact-length saturation.** For every integer \(R\ge4\), there is a
continuation from \(u\) to \(v\) modulo \(M\) consisting of exactly \(R\)
maximal generator runs. The additional \(R-4\) runs can be chosen as
alternating positive powers of C and A that fix the target residue pair.

Equivalently, the directed graph whose edges are positive pure-generator runs
has diameter at most four on \(\mathcal U_M\), and its exact-\(R\)-run
reachability relation is the full relation for every \(R\ge4\).

**(c) Consequence for modular pruning.** Let an integer Berggren-tree prefix
and its target be represented by coprime factor pairs. Their reductions modulo
any odd \(M\) lie in \(\mathcal U_M\). If at least four maximal runs remain,
then the actual target pair residue is reachable from the prefix residue in
exactly four runs modulo \(M\), and in every larger exact run count.

Therefore, a modular test based only on unrestricted run reachability cannot
reject the prefix when four or more runs remain. The same conclusion holds
for any finite collection of odd moduli by replacing them with their odd
least common multiple. If a run-count upper bound is used, such a modular
test can only possibly reject when that upper bound is at most three.

## Scope and limitations

This is a reachability obstruction, not a factoring algorithm. It does not
show that an integer continuation with the required exact product exists.
It does not rule out pruning that also uses integer growth, restricted run
exponents, prescribed generator letters, or other non-modular information.
The theorem is stated for odd moduli; it makes no claim for even moduli.

The CRT construction uses the prime-power decomposition of the modulus as a
proof device. No claim is made that factoring an arbitrary auxiliary modulus
is computationally free.
