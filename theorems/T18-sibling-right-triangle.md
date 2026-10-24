---
id: T18
type: theorem
title: Sibling Right Triangle and Branch Reflections
depends_on: [T01, T11]
variables: [v, a, b, c, e_a, e_b, R_a, R_b]
---

## Summary

> B = R_a C = R_b A for two fixed perpendicular reflections, so the three children of every node form a right triangle with sides 2a, 2b, 2c.

## Definitions

- Let `R_e(u) = u + 2<u, e> e` be the reflection in the mirror orthogonal to `e` (for `Q(e) = -1`).
- Let `R_a = R_(e_a)` and `R_b = R_(e_b)`. As integer matrices, `R_a = [[1,0,0],[16,1,-8],[4,0,-1]]` and `R_b = [[4,1,-4],[9,4,-12],[6,2,-7]]`.

## Statement

**(a) Branch reflections.** `B = R_a C` and `B = R_b A`. The mirrors are perpendicular (`<e_a, e_b> = 0`), so `R_a R_b = R_b R_a` and `A = (R_b R_a) C`: the A-child is the half-turn of the C-child.

**(b) Sibling right triangle.** For every node `v` with legs `a, b` and hypotenuse `c`:

```
|v_B - v_C| = 2a,    |v_B - v_A| = 2b,    |v_A - v_C| = 2c,    <v_B - v_C, v_B - v_A> = 0.
```

The children form a right triangle, with the right angle at the B-child, similar to the node's own triangle with ratio 2.

## Example

The root (3, 4, 5) has children (5, 12, 13), (21, 20, 29) and (15, 8, 17), with separations 6, 8 and 10.
