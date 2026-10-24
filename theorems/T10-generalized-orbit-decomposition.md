---
id: T10
type: theorem
title: Generalized Modular Orbit Decomposition
depends_on: [T09]
variables: [M, omega_comp_i, O_M, O_omega_comp_i, Phi]
---

## Summary

> Generalizes the decomposition to prime-power (Hensel-lifted) atomic moduli for any odd M.

## Definitions

- Let `M` be any odd integer with the prime factorization `M = pi_1^k_1 * ... * pi_n^k_n`, where pi_i are distinct primes and k_i >= 1.
- Let `omega_comp_i = pi_i^k_i` be the maximal prime power component of the modulus.
- Let `O_(omega_comp_i) = Orbit(omega_comp_i)` be the set of reachable states modulo the prime power omega_comp_i.
- Let `Phi : O_M -> O_(omega_comp_1) x ... x O_(omega_comp_n)` be the canonical projection map `v |-> (v mod omega_comp_1, ..., v mod omega_comp_n)`.

## Statement

`Phi` is a bijection, so `O_M ≅ prod O_(omega_comp_i)` and `|O_M| = prod |O_(omega_comp_i)|` for `i = 1..n`, where `|O_(omega_comp_i)| = pi_i^(2(k_i - 1)) * |O_(pi_i)|` (Hensel lifting of non-singular points). A prime-power orbit does not split further; it is a lift of its base prime orbit.
