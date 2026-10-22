---
id: T19
type: theorem
title: Shadow Separation
depends_on: [T01, T12, T13, T15, T18]
notation: ../glossary.md
variables: [v, a, b, c, R, p, q, alpha]
---

# T19 — Shadow Separation

> For a key node (p, q) and its shadow (p', q'), the cross-determinant |p q' - q p'| equals 2*alpha at every depth, where alpha is the fork's a, b or c; hence a*a' + alpha^2 is a perfect square and the key's factors follow from its shadow.

## Definitions

- Let `u = (p_u, q_u)` be a fork node with legs `a_u, b_u` and hypotenuse `c_u`.
- For a fork pair `{G, G'}` in `{B, C}`, `{A, B}` or `{A, C}`, let `alpha` be `a_u`, `b_u` or `c_u` respectively.
- Let `R` be any suffix word. Let `(p, q) = R G u` be the key node and `(p', q') = R G' u` the shadow, with odd legs `a = pq` and `a' = p'q'`.

## Statement

**(a) Conservation.** For every suffix `R`, of any length,

    |p q' - q p'| = 2 alpha

Equivalently, `|v - v'| = 2 alpha`, where `|u| = sqrt(-Q(u))`.

**(b) Square identity.** For every key/shadow pair,

    a * a' + alpha^2 = S^2,    where  S = (p q' + q p') / 2  is an integer.

**(c) Factor recovery.** Given only the shadow `(p', q')`, the fork value `alpha`, and the key's odd leg `a`:
- `S = sqrt(a a' + alpha^2)`, and `p q' - q p' = ±2 alpha`;
- `p = (S ± alpha) / q'` and `q = (S ∓ alpha) / p'`.

**(d) All three fork types.** The law holds for B/C (`2a_u`), A/B (`2b_u`) and A/C (`2c_u`) forks.
