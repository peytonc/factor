---
id: T19
type: theorem
title: Shadow Separation
depends_on: [T01, T18]
variables: [u, v, a, b, c, R, p, q, alpha, S]
---

## Summary

> For a key node (p, q) and its shadow (p', q'), the cross-determinant |p q' - q p'| equals 2*alpha at every depth, where alpha is the fork's a, b or c; hence a*a' + alpha^2 is a perfect square and the key's factors follow from its shadow.

## Definitions

- Let `u = (p_u, q_u)` be a fork node with legs `a_u, b_u` and hypotenuse `c_u`.
- For a fork pair `{G, G'}` in `{B, C}`, `{A, B}` or `{A, C}`, let `alpha` be `a_u`, `b_u` or `c_u` respectively.
- Let `R` be any suffix word. Let `(p, q) = R G u` be the key node and `(p', q') = R G' u` the shadow, with state vectors `v, v'` and odd legs `a = pq` and `a' = p'q'`.

## Statement

**(a) Conservation.** For every suffix `R`, of any length,

    |p q' - q p'| = 2 alpha

Equivalently, `|v - v'| = 2 alpha`.

**(b) Square identity.** For every key/shadow pair,

    a * a' + alpha^2 = S^2,    where  S = (p q' + q p') / 2  is an integer.

**(c) Factor recovery.** Given only the shadow `(p', q')`, the fork value `alpha`, and the key's odd leg `a`:
- `S = sqrt(a a' + alpha^2)`, and `p q' - q p' = ±2 alpha`;
- `p = (S ± alpha) / q'` and `q = (S ∓ alpha) / p'`.

## Example

Fork `u = (3, 5)` (`a_u = 15`) with the B/C swap and suffix `ACB`: the key is `(41, 105)` and the shadow `(29, 75)`. Then `|41*75 - 105*29| = 30`, `4305 * 2175 + 15^2 = 3060^2`, and `p = (3060 + 15)/75 = 41`.
