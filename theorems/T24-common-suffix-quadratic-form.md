---
id: T24
type: theorem
title: Common-Suffix Quadratic Form
depends_on: [T01, T19, T23]
variables: [W, Q_W, u, r, N, m, alpha, S]
---

## Summary

> Every common Berggren suffix defines a binary quadratic form of discriminant one whose values are the odd-leg products of the corresponding factor pairs. For a two-move target prefix and its root tail, the target product and tail product determine the form uniquely over Q.

## Definitions

Let W be a factor-pair suffix matrix,

```
W = [[a,b],[c,d]],   det(W) = ±1.
```

For a column vector x=(x,y), define

```
Q_W(x,y) = (a*x+b*y)(c*x+d*y)
         = A*x^2 + B*x*y + C*y^2,
A=ac, B=ad+bc, C=bd.
```

Let u be one of the nine two-move prefix pairs, let r=(1,3), and write Wu=(p,q), Wr=(p',q'). Set N=pq, m=p'q', and alpha=|det(u,r)|/2. Define

```
S = (p*q' + q*p')/2.
```

## Statement

**(a) Discriminant one.** The coefficients of Q_W satisfy

```
B^2 - 4*A*C = (ad-bc)^2 = 1.
```

**(b) Three evaluations.** The target product, root-tail product and separation square determine the values

```
Q_W(u) = N,
Q_W(r) = m,
Q_W(u+r) = N + m + 2*S,
S^2 = N*m + alpha^2.
```

**(c) Unique form reconstruction.** Since det(u,r)=±2 alpha is nonzero, the three evaluation points u, r and u+r determine a unique binary quadratic form over Q. Consequently, N and m, together with the positive square root S=sqrt(N*m+alpha^2), determine Q_W uniquely.

**(d) Scope.** This is a reconstruction theorem conditional on knowing the root-tail product m. T23 reconstructs the root-tail factor-pair vector from three complete shadow vectors; it does not show how to obtain m from the target product alone or from the three shadow products alone. No sub-trial-division factoring algorithm follows from this theorem by itself.

## Example

For the target prefix AA and suffix ACB, the target pair is (17,43), the root-tail pair is (9,23), N=731, m=207 and alpha=2. Then

```
S = (17*23 + 43*9)/2 = 389,
731*207 + 2^2 = 389^2.
```

The three values are Q_W(u_AA)=731, Q_W(r)=207 and Q_W(u_AA+r)=731+207+2*389=1716.
