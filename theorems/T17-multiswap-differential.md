---
id: T17
type: theorem
title: Multi-Swap Differential
depends_on: [T11, T15]
variables: [P_key, P_shadow, alpha_m, delta_m, e_m, M_m, sigma_m, R_m, Lambda]
---

## Summary

> Gives the exact 3D leaf difference for k swaps as a linear combination lying inside the lattice Lambda.

## Definitions

- Let `P_key` be the chronological sequence of generators leading to a leaf node v_key.
- Let `P_shadow` be a parallel sequence differing from P_key by k distinct adjacent matrix swaps at depths d_1, ..., d_k.
- Let `v_parent_m` be the key-path node at depth d_m immediately preceding the m-th swap point.
- Let `R_m` be the shadow-path suffix matrix product of all subsequent generators applied after the swapped generator at depth d_m down to the leaf: `R_m = G_leaf * ... * G_(d_m+2)`.
- Let `v_key` and `v_shadow` be the final 3-D algebraic state vectors evaluated at the leaf.

## Statement

The exact 3-dimensional vector difference between the shadow leaf (v_shadow) and the key leaf (v_key) is the linear combination of the independently propagated divergence vectors. Instead of causing chaotic or non-linear divergence, multiple path deviations accumulate via a perfect linear relationship. This exact difference vector lies strictly within the discrete integer vector lattice Lambda defined by the integer span of the propagated half-divergence vectors scaled by M_m:

```
v_shadow - v_key = Sum [ sigma_m * alpha_m * (R_m * delta_m) ]
                 = Sum [ sigma_m * M_m * (R_m * e_m) ]
```

where the summation runs from m = 1 to k, and the vector difference is an explicit element of the lattice `Lambda = Z-span{ M_m * (R_m * e_m) }`.
