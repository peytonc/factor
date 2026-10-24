---
id: T15
type: theorem
title: Differential Suffix Propagation
depends_on: [T11]
variables: [P_key, P_shadow, G_key, G_swap, R, v_parent, alpha, delta, sigma]
---

## Summary

> Gives the exact single-swap leaf error vector: v_shadow - v_key = sigma * alpha * (R * delta).

## Definitions

- Let `(G_key, G_swap)` be an ordered pair of distinct generators from {A, B} or {B, C}.
- Let `P_key = R * G_key * P` and `P_shadow = R * G_swap * P`, so the paths differ by one swap at depth d.
- Let `v_parent = P * v_root` be the key-path node where the swap occurs, and `v_key`, `v_shadow` the resulting leaf state vectors.

## Statement

    v_shadow - v_key = sigma * alpha * (R * delta)

The leaf discrepancy is the fork's divergence vector carried through the common suffix, so neither path needs to be recomputed.
