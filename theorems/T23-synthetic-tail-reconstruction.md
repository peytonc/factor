---
id: T23
type: theorem
title: Synthetic Common-Tail Reconstruction
depends_on: [T01, T19]
variables: [u_X, z_X, W, r, alpha_X]
---

## Summary

> For every possible two-move prefix X, the common root-tail descendant W(1,3) is an integer linear combination of three of the other eight depth-two shadow descendants. Its determinant separation from the target is fixed by X and is preserved by every common suffix.

## Definitions

Let `u_X` denote the factor pair reached from the root (1,3) by the two-move word X, where X is one of AA, AB, AC, BA, BB, BC, CA, CB, CC. Let W be any common suffix, and write `z_X = W u_X`. Let `r=(1,3)` and `z_r=W r`.

The following table specifies a linear combination `C_X` of three shadow descendants. The notation `z_Y` means the descendant associated with prefix Y.

| Target prefix X | Synthetic root-tail C_X |
| :-- | :-- |
| AA | z_AC - z_BB + z_CA |
| AB, CC | z_AA + z_AC - z_CB |
| AC, BA, BB, BC, CA, CB | z_AA - z_AB + z_CC |

Define `alpha_X = |det(u_X,r)|/2`.

## Statement

**(a) Synthetic reconstruction.** For every two-move prefix X and every common suffix W,

```
C_X = z_r = W(1,3).
```

In particular, the common root-tail vector can be reconstructed without using the target descendant z_X itself.

**(b) Exact separation.** The values of `alpha_X` are

| X | AA | AB | AC | BA | BB | BC | CA | CB | CC |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| alpha_X | 2 | 2 | 3 | 2 | 2 | 5 | 1 | 1 | 4 |

For every common suffix W,

```
|det(z_X, C_X)| = 2 alpha_X.
```

**(c) Tail square identity.** If `N` is the target odd-leg product and `m` is the synthetic root-tail odd-leg product, then

```
N*m + alpha_X^2 = S^2,
S = (p_X q_r' + q_X p_r')/2,
```

where `z_X=(p_X,q_X)` and `C_X=(p_r',q_r')`. Thus the T19 shadow-separation identity applies to the synthetic tail.

**(d) Vector-level scope.** The reconstruction in (a) is an identity between complete two-component factor-pair vectors. It does not imply that the root-tail product m can be reconstructed from the three corresponding scalar products alone: taking the product of two coordinates is nonlinear, and no such scalar-only reconstruction is asserted here.

## Example

For X=AA and W equal to the suffix ACB,

```
z_AA = (17,43),
z_AC - z_BB + z_CA = (33,85) - (55,141) + (31,79) = (9,23).
```

The determinant has absolute value `|17*23 - 43*9| = 4 = 2 alpha_AA`, with `alpha_AA=2`.
