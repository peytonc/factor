---
id: T18
type: proof
title: Sibling Right Triangle and Branch Reflections (Proof)
slug: sibling-right-triangle-proof
proves: T18
depends_on: [T01, T11]
status: proven
theorem_file: ../theorems/T18-sibling-right-triangle.md
---

# T18 — Sibling Right Triangle and Branch Reflections (Proof)

> Proof of [T18 — Sibling Right Triangle and Branch Reflections](../theorems/T18-sibling-right-triangle.md).

## Argument

Direct evaluation gives `Q(e_a) = 0*4 - 1 = -1`, `Q(e_b) = 1*3 - 4 = -1` and `<e_a, e_b> = (0*3 + 4*1)/2 - 2 = 0`.

**(a)** In matrix form, `R_e = I + 2 e e^T G`, where `G` is the Gram matrix of `< , >`. Multiplying out gives the integer matrices `R_a`, `R_b` stated in the theorem, and the identities `R_a C = B` and `R_b A = B` hold entry by entry. Each `R_e` is an involution (`R_e^2 = I`). Reflections in perpendicular mirrors commute. Hence `A = R_b B = R_b R_a C`.

**(b)** By (a), `v_B - v_C = R_a v_C - v_C = 2<v_C, e_a> e_a`. For `v = [p^2, q^2, pq]`, `v_C = [q^2, (2q-p)^2, q(2q-p)]` gives `<v_C, e_a> = 2q^2 - q(2q-p) = pq = a`, so `v_B - v_C = 2a e_a`. This is T11's `a * delta_a`, now explained by the reflection.

Likewise `v_B - v_A = 2b e_b`. Then:
- `Q(2a e_a) = -4a^2` and `Q(2b e_b) = -4b^2`.
- The two legs are perpendicular because `<e_a, e_b> = 0`.
- `v_A - v_C = 2a e_a - 2b e_b` has `Q = -4a^2 - 4b^2 = -4c^2`.

Example: the node (3, 4, 5) has children (5, 12, 13), (21, 20, 29) and (15, 8, 17), with separations 6, 8 and 10.

## Cited Results

- [T01 — Linearized Algebraic State Transition](../theorems/T01-linearized-state-transition.md)
- [T11 — Sibling Divergence](../theorems/T11-sibling-divergence.md)

## Notation

All symbols are defined in [glossary.md](../glossary.md).
