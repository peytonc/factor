---
id: T20
type: theorem
title: Tail Separation
depends_on: [T01, T19]
variables: [x, u_j, y_j, p, q, a, alpha, S]
---

## Summary

> Deleting the first j moves of a node's path moves the node by exactly |3 p_u - q_u|, where u is the node those j moves reach (2 or 4 for a single move); hence a*a' + alpha^2 is a perfect square and the one-move tail yields a factor of a.

## Definitions

- Let `x = (p, q)` be a node with path `G_1 G_2 ... G_d` from `v_root`, odd leg `a = pq` and state vector `v`.
- For `1 <= j <= d`, let the prefix node `u_j = (p_u, q_u)` be the node reached by `G_1 ... G_j`, and the tail node `y_j = (p', q')` the node reached by `G_(j+1) ... G_d` alone (so `y_d = v_root`), with odd leg `a'` and state vector `v'`.

## Statement

**(a) Tail separation.** For every `j`, whatever the moves `G_(j+1) ... G_d`,

    |p q' - q p'| = |3 p_u - q_u| = 2 alpha_j

Equivalently, `|v - v'| = 2 alpha_j`.

**(b) Unit steps.** Deleting the first move gives `alpha_1 = 1` if `G_1` is A or B, and `alpha_1 = 2` if `G_1` is C. The tails `x, y_1, y_2, ..., v_root` therefore form a chain whose consecutive members are 2 or 4 apart.

**(c) Square identity.** For every `j`,

    a * a' + alpha_j^2 = S^2,    where  S = (p q' + q p') / 2  is an integer.

**(d) Factor from the one-move tail.** If `p > 1` and `j = 1`, then `S^2 ≡ alpha_1^2 (mod a)` with `S ≢ ±alpha_1 (mod a)`, and `gcd(S - alpha_1, a)` is `p` or `q`.

## Example

`x = (1009, 1693)`, `a = 1708237`, has the 16-move path `BCCCBCCCCCCCCCAC`. Deleting the first move gives the tail `(475, 797)` with `a' = 378575` and `alpha_1 = 1`. Then `1708237 * 378575 + 1 = 804174^2` and `gcd(804173, 1708237) = 1009`.
