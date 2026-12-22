---
id: T23
type: proof
title: Synthetic Common-Tail Reconstruction
---

## Proof

**(a)** Direct calculation from the nine listed depth-two prefix pairs gives the three identities

```
u_AC - u_BB + u_CA = (1,3),
u_AA + u_AC - u_CB = (1,3),
u_AA - u_AB + u_CC = (1,3).
```

The cases in the table assign to each target X a combination that does not use u_X. Since W is linear, applying W to each base identity gives the corresponding identity among descendants. In general, if the selected coefficients are c_Y, then

```
sum_Y c_Y z_Y
= sum_Y c_Y W u_Y
= W(sum_Y c_Y u_Y)
= W(1,3)
= z_r.
```

**(b)** The determinant of W is ±1, so

```
|det(z_X,C_X)| = |det(Wu_X,Wr)|
               = |det(W)| |det(u_X,r)|
               = 2 alpha_X.
```

Computing |det(u_X,(1,3))| for the nine listed prefix pairs gives 4,4,6,4,4,10,2,2,8, respectively, yielding the table.

**(c)** Apply T19(b) to the target and synthetic-tail pair z_X and C_X, whose half cross-determinant is alpha_X. This gives the stated square identity.

**(d)** The proof in (a) establishes equality of vectors, not a linear identity among their coordinate products. Since the coordinate product is a quadratic function of the vector coordinates, a corresponding scalar-product identity does not follow from the vector combination.
