---
id: T09
type: theorem
title: Square-Free Modular Orbit Decomposition
depends_on: [T06, T08]
variables: [M, O_M, O_pi, Phi]
---

## Summary

> For square-free M, the orbit is isomorphic to the Cartesian product of its prime orbits (CRT).

## Definitions

- Let `M` be any odd square-free integer with the prime factorization `M = pi_1 * pi_2 * ... * pi_n`, where pi_i are distinct primes.
- Let `O_(pi_i) = Orbit(pi_i)` be the set of reachable states modulo the prime factor pi_i.
- Let `Phi : O_M -> O_(pi_1) x ... x O_(pi_n)` be the canonical projection map `v |-> (v mod pi_1, ..., v mod pi_n)`.

## Statement

`Phi` is a bijection, so `O_M ≅ prod O_(pi_i)` and `|O_M| = prod |O_(pi_i)| = prod (pi_i^2 - 1)/2` for `i = 1..n`.

**Corollary.** Since the generators {A, B, C} are elements of GL(3, Z), their inverses {A^-1, B^-1, C^-1} are also integer matrices. Therefore the isomorphism Phi preserves both forward transitions (`v_child = G . v_parent`) and inverse transitions (`v_parent = G^-1 . v_child`). The predecessors of a state modulo M are uniquely determined by the predecessors of its prime projections.
