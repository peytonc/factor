---
id: T17
type: proof
title: Multi-Swap Differential
---

## Proof

Apply the k swaps one at a time, from the deepest to the shallowest. Each step changes one move of a path whose prefix is still the key prefix, so its fork is `v_parent_m` on the key path, and whose suffix already carries the deeper swaps, so its suffix is the shadow-path product `R_m`. By T15 that step changes the leaf by `sigma_m * alpha_m * (R_m * delta_m)`. The k steps telescope from `v_key` to `v_shadow`, so `v_shadow - v_key` is the sum of the k terms.

Substituting `delta_m = 2 * e_m` into the expression allows the scalar 2 to be grouped with alpha_m, forming `M_m = 2 * alpha_m`. This shows that every individual vector term in the sum is a strict integer multiple of M_m, meaning the final total vector difference is a precise integer linear combination of the basis vectors `M_m * (R_m * e_m)`, proving strict membership in the lattice Lambda.
