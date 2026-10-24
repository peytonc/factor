---
id: T21
type: theorem
title: Grandchild Grid
depends_on: [T01, T18]
variables: [v, a, b, c, h, e_a, e_b, D]
---

## Summary

> Applying T18 at a node and again at each child places the nine grandchildren on a 3x3 grid whose rows are the children's T18 triangles, whose columns are copies of the node's own T18 triangle, and whose 2x2 blocks all have equal diagonals given by linear forms in a, b, c.

## Definitions

- Let `v` be a node with legs `a, b` and hypotenuse `c`, and let `h = [1,5,2]^T`.
- For moves `G1, G2`, let `X(G1, G2)` be the grandchild reached from `v` by `G1` then `G2`. Row `G1` holds the three children of `G1 v`; column `G2` holds the three grandchildren whose last move is `G2`.
- Let `(a1, b1, c1) = Berggren_G1 (a, b, c)` be the triple of the child `G1 v` (glossary matrices).
- Let the sign pair `(s, t)` of a last move be `(+,+)` for B, `(-,+)` for C and `(+,-)` for A.

## Statement

**(a) Two-level rule.** `X(G1, G2) = c1 h + s a1 e_a + t b1 e_b`. For any two grandchildren, with sign pairs `(s, t)`, `(s', t')` and child triples `(a1, b1, c1)`, `(a2, b2, c2)`:

    |X - X'|^2 = 2 (c1 c2 - s s' a1 a2 - t t' b1 b2)

**(b) Rows.** The children of `G1 v` form a right triangle with sides `2a1, 2b1, 2c1`, with the right angle at `X(G1, B)`.

**(c) Columns.** For each `G2`, the grandchildren `X(A, G2), X(B, G2), X(C, G2)` form a right triangle with sides `2a, 2b, 2c`, with the right angle at `X(B, G2)`.

**(d) Equal diagonals.** For `G1 ≠ G1'` and `G2 ≠ G2'`, `|X(G1, G2) - X(G1', G2')| = |X(G1, G2') - X(G1', G2)| = D`, where

| first moves \ last moves | A/B | A/C | B/C |
| :-- | :-- | :-- | :-- |
| **A/B** | `4(a + c)` | `2(3a + 2c)` | `2(2a + c)` |
| **A/C** | `2(a + 2b)` | `4(a + b)` | `2(2a + b)` |
| **B/C** | `2(2b + c)` | `2(3b + 2c)` | `4(b + c)` |

**(e) Trapezoid law.** Each 2x2 block has two row sides `r, r'` (from (b)), two equal column sides `k` (from (c)) and diagonals `D`. These satisfy `D^2 = r r' + k^2` when the last moves are B/C or A/B, and `D^2 = r r' - k^2` when they are A/C.

## Example

The root `(3, 4, 5)` has grandchildren `(7,24,25), (55,48,73), (45,28,53)` under A; `(39,80,89), (119,120,169), (77,36,85)` under B; and `(33,56,65), (65,72,97), (35,12,37)` under C. Take the block with first moves A/B and last moves A/B. Its row sides are `24` and `40`, its column sides are `8` and its diagonals are `32 = 4(3 + 5)`, with `32^2 = 24 * 40 + 8^2`.
