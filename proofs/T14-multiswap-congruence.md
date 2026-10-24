---
id: T14
type: proof
title: Multiple Swaps Modular Congruence
---

## Proof

From T12 and T13, the m-th swap introduces a difference vector `Delta_m` that is a multiple of `M_m`.

Apply the swaps one at a time, from the deepest to the shallowest. Each step acts on a key-path parent, and its difference is carried to the leaf by the shadow-path suffix `R_m`. Because the moves are linear maps over the integers, the steps add up: `v_shadow - v_key = Sum [ R_m * Delta_m ]` for `m = 1 to k`.

Since each term `R_m * Delta_m` is a multiple of `M_m`, the sum is divisible by every common divisor of the `M_m`. The tightest guaranteed modulus is therefore `GCD(M_1, ..., M_k)`.
