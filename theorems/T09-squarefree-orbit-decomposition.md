---
id: T09
type: theorem
title: Square-Free Modular Orbit Decomposition
depends_on: [T06, T08]
variables: [M, v_0, w, G_w, O_M, O_pi, Phi]
---

## Summary

> For square-free M, CRT identifies the global reachable orbit with the synchronized orbit of the diagonal root state under the same words in every prime component. CRT alone does not establish the full Cartesian product of the component orbits.

## Definitions

- Let M be an odd square-free integer with M = pi_1 * ... * pi_n, where the pi_i are distinct primes.
- Let v_0 = (1, 9, 3)^T be the root state and O_m = Orbit(m) the states reachable from v_0 using forward words in A, B, C modulo m.
- For a word w = g_1...g_t in {A, B, C}*, let G_w = G(g_t) ... G(g_1), where G(g) is the matrix for generator g; for the empty word, G_w = I.
- Let Phi : O_M -> O_(pi_1) x ... x O_(pi_n) be the CRT projection v |-> (v mod pi_1, ..., v mod pi_n).

## Statement

Phi is injective, and its image is exactly

```
{ (G_w v_0 mod pi_1, ..., G_w v_0 mod pi_n) : w in {A, B, C}* }.
```

Thus Phi is a bijection from O_M onto this synchronized subset of the product of the prime orbits. Each coordinate projection is onto its corresponding prime orbit.

This statement does **not** establish that the synchronized subset is the full Cartesian product, or that
|O_M| = product_i |O_(pi_i)|. Those stronger claims require an additional action-level surjectivity proof.
