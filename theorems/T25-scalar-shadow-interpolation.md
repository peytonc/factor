---
id: T25
type: theorem
title: Scalar Shadow Interpolation
depends_on: [T01, T23, T24]
variables: [u_X, r, W, Q_W, N_Y, m]
---

## Summary

> For every common suffix matrix W, the root-tail product Q_W(r) is an exact rational linear combination of three shadow products Q_W(u_Y). The selected prefixes depend on the target's two-move prefix X, while the coefficients are independent of W.

## Definitions

Let r=(1,3)^T be the root factor pair and u_X the factor pair reached after a two-letter prefix X. Let W be any common suffix matrix acting on column factor pairs. Define Q_W(x,y) as the product of the two coordinates of W(x,y), N_Y=Q_W(u_Y), and m=Q_W(r).

Because W is an integer 2x2 matrix, Q_W is an integer-coefficient homogeneous binary quadratic form.

## Statement

| Target prefix X | Shadow products | Exact identity |
| :-- | :-- | :-- |
| AA | N_AC, N_BB, N_CA | 1001 m = -13 N_AC + 21 N_BB + 33 N_CA |
| AB, CC | N_AA, N_AC, N_CB | 715 m = 15 N_AA - 11 N_AC + 39 N_CB |
| AC, BA, BB, BC, CA, CB | N_AA, N_AB, N_CC | 105 m = 5 N_AA + 7 N_AB - 3 N_CC |

The right-hand sides are divisible by their displayed denominators for every integer W.

## Proof

Write an arbitrary homogeneous binary quadratic form as Q(x,y)=a*x^2+b*x*y+c*y^2. The nine depth-two prefix pairs are:

| Prefix | u_X |
| :-- | :-- |
| AA | (1,7) |
| AB | (5,11) |
| AC | (5,9) |
| BA | (3,13) |
| BB | (7,17) |
| BC | (7,11) |
| CA | (3,11) |
| CB | (5,13) |
| CC | (5,7) |

Each row of the statement is an identity in the three coefficients a,b,c. For example:
1001 Q(1,3) = -13 Q(5,9) + 21 Q(7,17) + 33 Q(3,11);
715 Q(1,3) = 15 Q(1,7) - 11 Q(5,9) + 39 Q(5,13);
105 Q(1,3) = 5 Q(1,7) + 7 Q(5,11) - 3 Q(5,7).
In each equation the coefficients of x^2, xy and y^2 agree separately. Thus the identities hold for every binary quadratic form, including Q_W for every W.

## Scope and limitation

T25 reconstructs the root-tail product from three shadow products when those products are available. It does not provide a method to obtain them from the target N alone. In view of T24's information-equivalence observation, this is an interpolation identity, not by itself a factoring algorithm.
