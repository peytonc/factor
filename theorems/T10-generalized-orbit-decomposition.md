---
id: T10
type: theorem
title: Generalized Modular Orbit Decomposition
depends_on: [T09]
variables: [M, v_0, w, G_w, omega_comp_i, O_M, O_omega_comp_i, Phi]
---

## Summary

> For any odd modulus, CRT identifies the global reachable orbit with the synchronized orbit of the diagonal root state under the same words in each coprime prime-power component.

## Definitions

- Let M be an odd integer with M = pi_1^k_1 * ... * pi_n^k_n, where the pi_i are distinct primes and k_i >= 1.
- Let omega_comp_i = pi_i^k_i and let O_(omega_comp_i) = Orbit(omega_comp_i) be the corresponding local reachable orbit.
- Let v_0 = (1, 9, 3)^T be the root state.
- For a word w = g_1...g_t in {A, B, C}*, let G_w = G(g_t) ... G(g_1), where G(g) is the matrix for generator g; for the empty word, G_w = I.
- Let Phi : O_M -> O_(omega_comp_1) x ... x O_(omega_comp_n) be the CRT projection.

## Statement

Phi is injective, with image exactly

```
{ (G_w v_0 mod omega_comp_1, ..., G_w v_0 mod omega_comp_n) : w in {A, B, C}* }.
```

Thus Phi is a bijection onto the synchronized subset of the product of the prime-power component orbits. It does not, by itself, imply that every tuple in the full Cartesian product is reachable.

The former formula |O_(p^k)| = p^(2(k - 1)) * |O_(p)| is a separate prime-power orbit-cardinality claim and is not established here. It requires a proof of the relevant transitivity and lifting behavior over Z/p^k Z.
