---
id: T21
type: proof
title: Grandchild Grid
---

## Proof

**Frame.** Direct evaluation gives `Q(h) = 5 - 4 = 1` and `<h, e_a> = <h, e_b> = 0`. With `Q(e_a) = Q(e_b) = -1` and `<e_a, e_b> = 0` (T18), the vectors `h, e_a, e_b` form an orthonormal frame of signature `(+, -, -)`.

**(a)** For `v = [p^2, q^2, pq]` (T01), `B v = [q^2, p^2 + 4q^2 + 4pq, 2q^2 + pq] = c h + a e_a + b e_b`, checked component by component. By T18, `C v = B v - 2a e_a` and `A v = B v - 2b e_b`. So every child of a node with triple `(a, b, c)` is `c h + s a e_a + t b e_b`, with the sign pair of its move. Applying this rule at the child `G1 v` gives `X(G1, G2)`. Since `X` and `X'` are null, `|X - X'|^2 = -Q(X - X') = 2<X, X'>`, and the frame gives the formula.

**(b)** Same child: `c1^2 = a1^2 + b1^2`. B/C has `s s' = -1, t t' = 1`, giving `|X - X'|^2 = 2(c1^2 + a1^2 - b1^2) = 4 a1^2`. Likewise A/B gives `4 b1^2` and A/C gives `4 c1^2`. The right angle follows from (a): the sides from `X(G1, B)` are `2a1 e_a` and `2b1 e_b`.

**(c)** Same last move: `s s' = t t' = 1`. Substituting the child triples gives `c1 c2 - a1 a2 - b1 b2 = 2a^2, 2b^2, 2c^2` for the child pairs B/C, A/B, A/C. The right angle at `X(B, G2)` follows because `G2` preserves `< , >` and `X(B, G2) - X(C, G2)`, `X(B, G2) - X(A, G2)` are the images of the perpendicular legs `2a e_a`, `2b e_b`.

**(d)** The two diagonals use the same sign products `s s'` and `t t'`, so (a) gives them the same length. Substituting the child triples into (a) gives the table.

**(e)** By (b), `r r'` is `4 a1 a2`, `4 b1 b2` or `4 c1 c2`. By (c), `k^2 = 2(c1 c2 - a1 a2 - b1 b2)`. Comparing with (a): for B/C, `r r' + k^2 = 2(c1 c2 + a1 a2 - b1 b2) = D^2`. For A/B, `r r' + k^2 = 2(c1 c2 - a1 a2 + b1 b2) = D^2`. For A/C, `r r' - k^2 = 2(c1 c2 + a1 a2 + b1 b2) = D^2`.
