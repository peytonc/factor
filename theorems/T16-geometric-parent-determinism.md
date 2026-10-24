---
id: T16
type: theorem
title: Geometric Parent Determinism
depends_on: [T01, T03]
variables: [p, q, lambda, mu, f_A, f_B, f_C, W, k, F_W, Z_W, a_target, p_target]
---

## Summary

> For a node with known (p,q), the generating parent's matrix is read off from the ratio lambda = q/p; the last k moves confine lambda to one of 3^k tiling intervals, which for a_target is an interval for p_target, so reading the target's path is the same problem as bracketing its factor.

## Definitions

- Let `p` and `q` be the known integer factors of a PPT node, satisfying `1 <= p < q`.
- Let `lambda = q / p` be the factor ratio of the child node.
- Let `f_A(mu) = mu + 2`, `f_B(mu) = 2 + 1/mu` and `f_C(mu) = 2 - 1/mu` be the ratio maps: the move G sends a node of ratio `mu` to a child of ratio `f_G(mu)`. As Moebius matrices they are `[[1,2],[0,1]]`, `[[2,1],[1,0]]` and `[[2,-1],[1,0]]`.
- Let `W = x_1 x_2 ... x_k` be the last k moves of a path, latest first (`x_1` is the move that produced the node), and let `F_W = f_(x_1) o f_(x_2) o ... o f_(x_k)`, with Moebius matrix `[[r, s], [t, u]]`, the product of the matrices of `x_1, ..., x_k` in that order.
- Let the ratio cylinder `Z_W = F_W((1, inf))` be the open interval with endpoints `F_W(1) = (r + s)/(t + u)` and `F_W(inf) = r/t` (`+inf` when `t = 0`), written `Z_W = (z_lo, z_hi)`.

## Statement

**(a) One move.** Unlike the target semiprime a_target, where the path is obscured by unknown factors, any node with known p and q values allows for immediate backtracking. The specific generator matrix used to create the current node from its parent can be identified deterministically by checking the interval of lambda.

If `lambda > 3`, the current node is an A-child.

If `2 < lambda < 3`, the current node is a B-child.

If `1 < lambda < 2`, the current node is a C-child.

If `lambda = 3`, the node is the root v_root and has no parent.

**(b) k moves.** For every node at depth `d >= k` whose last k moves, latest first, are `W`, `lambda in Z_W`. For each `k >= 1` the `3^k` cylinders `Z_W` with `|W| = k` are pairwise disjoint and cover `(1, inf)` apart from finitely many endpoints, so `W` is the only word of length k with `lambda in Z_W`. The case `k = 1` is (a): `Z_C = (1, 2)`, `Z_B = (2, 3)` and `Z_A = (3, inf)`.

**(c) The target.** On the target node `lambda_target = q_target / p_target = a_target / p_target^2`, a strictly decreasing function of `p_target`. Hence for every word `W`,

    lambda_target in Z_W   <=>   sqrt(a_target / z_hi) < p_target < sqrt(a_target / z_lo),

where `sqrt(a_target / z_hi) = 0` when `z_hi = inf`. Reading the last k moves of the target's path is therefore the same problem as bracketing `p_target`, and the backtracking of (a) cannot start without a guess for `p_target`. For each k the closed brackets of the `3^k` cylinders cover `[0, sqrt(a_target)]` in order of p, so sweeping them and testing `a_target mod p` at every integer they contain is trial division.

## Example

The path `BCB` reaches `(11, 29)`, so take `a_target = 319`. Its last two moves, latest first, are `W = BC`, with matrix `[[2,1],[1,0]] * [[2,-1],[1,0]] = [[5,-2],[2,-1]]`; the endpoints are `F_W(1) = 3` and `F_W(inf) = 5/2`, so `Z_W = (5/2, 3)`, which contains `lambda = 29/11`. By (c), `sqrt(319/3) < p_target < sqrt(319/(5/2))`, i.e. `10.31 < p_target < 11.30`, so `p_target = 11`.
