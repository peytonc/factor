---
id: T18
type: theorem
title: Sibling Right Triangle and Branch Reflections
slug: sibling-right-triangle
depends_on: [T01, T11]
notation: ../glossary.md
variables: [v, a, b, c, delta_a, delta_b, e_a, e_b, R_a, R_b]
status: proven
proof_file: ../proofs/T18-sibling-right-triangle-proof.md
---

# T18 — Sibling Right Triangle and Branch Reflections

> The three generators differ by two fixed, perpendicular reflections. As a result, the three children of every node sit at the corners of a right triangle whose sides are exactly twice the node's own triangle: 2a, 2b, 2c.

## Definitions

- Let `Q(u) = u[0]u[1] - u[2]^2` be the quadratic form preserved by A, B, C (every state vector has `Q(v) = 0`), with bilinear form `<u, w> = (u[0]w[1] + u[1]w[0])/2 - u[2]w[2]`.
- For `Q(u) < 0` define the length `|u| = sqrt(-Q(u))`.
- Let `R_e(u) = u + 2<u, e> e` be the reflection in the mirror orthogonal to `e` (for `Q(e) = -1`).
- Let `R_a = R_(e_a)` and `R_b = R_(e_b)`, with `e_a = [0,4,1]^T` and `e_b = [1,3,2]^T` (glossary). As integer matrices, `R_a = [[1,0,0],[16,1,-8],[4,0,-1]]` and `R_b = [[4,1,-4],[9,4,-12],[6,2,-7]]`.

## Statement

**(a) Branch reflections.** `B = R_a C` and `B = R_b A`. The mirrors are perpendicular (`<e_a, e_b> = 0`), so `R_a R_b = R_b R_a` and `A = (R_b R_a) C`: the A-child is the half-turn of the C-child.

**(b) Sibling right triangle.** For every node `v` with legs `a, b` and hypotenuse `c`:

```
|v_B - v_C| = 2a,    |v_B - v_A| = 2b,    |v_A - v_C| = 2c,    <v_B - v_C, v_B - v_A> = 0.
```

The children form a right triangle, with the right angle at the B-child, similar to the node's own triangle with ratio 2.

## Relation to T01–T17

T11 gives the two coordinate differences `v_B - v_C` and `v_B - v_A`. T18 adds what T11 does not contain:
- **Why those differences exist:** fixed reflections link the generators.
- **Their invariant lengths and the right angle between them.**
- **The third pair (A, C)** and its separation `2c`, which T11–T15 never treat, since they only allow adjacent swaps.
