---
id: T16
type: proof
title: Geometric Parent Determinism
---

## Proof

**(a)** Consider the forward transformations from a parent node (p_parent, q_parent) to a child node (p, q).

The child factors for A are `p = p_parent`, `q = 2 p_parent + q_parent`. The ratio is `lambda = (2 p_parent + q_parent)/p_parent = 2 + q_parent/p_parent`. Since q_parent > p_parent, `q_parent/p_parent > 1`, implying `lambda > 3`.

The child factors for B are `p = q_parent`, `q = 2 q_parent + p_parent`. The ratio is `lambda = (2 q_parent + p_parent)/q_parent = 2 + p_parent/q_parent`. Since `0 < p_parent < q_parent`, the term `p_parent/q_parent in (0, 1)`, implying `2 < lambda < 3`.

The child factors for C are `p = q_parent`, `q = 2 q_parent - p_parent`. The ratio is `lambda = (2 q_parent - p_parent)/q_parent = 2 - p_parent/q_parent`. Since `0 < p_parent < q_parent`, the term `p_parent/q_parent in (0, 1)`, implying `1 < lambda < 2`.

Because the intervals (1, 2), (2, 3), and (3, inf) are disjoint, and lambda = 3 uniquely identifies the root (1, 3), the factor ratio lambda uniquely identifies the generator that created the child.

**(b)** With `mu = q_parent/p_parent`, the three computations in (a) read `lambda = f_A(mu)`, `f_B(mu)` and `f_C(mu)`. Each map is strictly monotone on `(1, inf)` (`f_A` and `f_C` increasing, `f_B` decreasing), with images `(3, inf)`, `(2, 3)` and `(1, 2)`.

*Containment.* Let `nu_j` be the ancestor j moves above the node, so `nu_0` is the node and `x_j` carries `nu_j` to `nu_(j-1)`. Then `lambda(nu_(j-1)) = f_(x_j)(lambda(nu_j))`, and composing for `j = 1, ..., k` gives `lambda = F_W(lambda(nu_k))`. Since `k <= d`, `nu_k` is a node, so `lambda(nu_k) in (1, inf)` and `lambda in F_W((1, inf)) = Z_W`. As a composition of continuous, strictly monotone maps of `(1, inf)` into itself, `F_W` is continuous and strictly monotone on `(1, inf)`, so `Z_W` is the open interval between its limits `F_W(1)` and `F_W(inf)`, which are read off the Moebius matrix as stated.

*Partition.* Induct on k, starting from the single cylinder `(1, inf)` at `k = 0`. Appending a letter X to W gives `F_(WX) = F_W o f_X`, so `Z_(WX) = F_W(f_X((1, inf)))`. The three sets `f_X((1, inf))` partition `(1, inf)` minus `{2, 3}`, and `F_W` is injective, so `Z_(WA)`, `Z_(WB)` and `Z_(WC)` partition `Z_W` minus the two points `F_W(2)` and `F_W(3)`. Hence the cylinders of each length k are pairwise disjoint and cover `(1, inf)` apart from finitely many endpoints. By containment `lambda` lies in the open cylinder of its own last k moves, which is disjoint from every other cylinder of length k, so that word is the only one.

**(c)** The target node exists by T03, with `p = p_target` and `q = q_target`, so `lambda_target = q_target/p_target = p_target q_target / p_target^2 = a_target / p_target^2`. The map `p -> a_target / p^2` is a strictly decreasing bijection from `(0, inf)` onto `(0, inf)`, so `lambda_target` lies in `(z_lo, z_hi)` exactly when `p_target` lies in `(sqrt(a_target/z_hi), sqrt(a_target/z_lo))`, with the lower end `0` when `z_hi = inf`. By (b) the cylinders of length k cover `(1, inf)` apart from finitely many endpoints, so under this bijection their open brackets are disjoint and cover `(0, sqrt(a_target))` apart from finitely many points, in reverse order of lambda, i.e. in order of p. Each missed point is an end of a neighbouring bracket, so the closed brackets cover `[0, sqrt(a_target)]`; they contain every integer `p` with `1 <= p < sqrt(a_target)`, and testing `a_target mod p` at each of them is trial division.
