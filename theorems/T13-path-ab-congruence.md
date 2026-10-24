---
id: T13
type: theorem
title: Path A/B Modular Congruence
depends_on: [T11]
variables: [P, G_key, G_swap, R, v_parent, b_parent]
---

## Summary

> An A<->B swap keeps every descendant congruent to the key path modulo 2*b_parent.

## Definitions

- Let `P` be a sequence of generators applied to v_root to reach a parent node v_parent at depth d (maintaining right-to-left multiplication order).
- Let `G_key` and `G_swap` be A and B in either order, and `R` any suffix (glossary).
- Let `P_1 = R * G_key * P` be the key matrix sequence and `P_2 = R * G_swap * P` the shadow sequence.
- Let `v_i = P_1 * v_root` and `w_i = P_2 * v_root` be the nodes at depth `i > d`.

## Statement

For every depth `i > d`, `v_i ≡ w_i (mod 2*b_parent)`: the residues stay locked although the values diverge.
