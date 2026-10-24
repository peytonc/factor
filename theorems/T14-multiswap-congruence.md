---
id: T14
type: theorem
title: Multiple Swaps Modular Congruence
depends_on: [T12, T13]
variables: [P_key, P_shadow, v_parent, alpha_m, M_m]
---

## Summary

> After k swaps, the leaf stays congruent to the key path modulo the GCD of the per-swap moduli.

## Definitions

- Let `P_key` be the target sequence of generators leading to a leaf node v_key.
- Let `P_shadow` be a sequence differing from P_key by k distinct swaps (restricted to A vs B or B vs C) at depths d_1, ..., d_k.
- Let `v_parent_m` be the key-path node at depth `d_m` where the m-th swap occurs, and `M_m = 2*alpha_m` its modulus (glossary).
- Let `v_key` and `v_shadow` be the resulting leaf state vectors.

## Statement

    v_shadow ≡ v_key (mod GCD(M_1, M_2, ..., M_k))
