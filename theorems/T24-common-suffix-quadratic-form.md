---
id: T24
type: theorem
title: Common-Suffix Quadratic Form and Factor Separation
depends_on: [T01, T03, T19, T23]
variables: [W, Q_W, L_1, L_2, u, r, N, m, alpha, S, X, Y]
---

## Summary

> Every common Berggren suffix defines an integral binary quadratic form of discriminant one, factored by the two rows of its suffix matrix. Its target and root-tail evaluations determine the form uniquely. The two row cross-products are S ± alpha, and their GCDs recover the target factor pair when alpha is coprime to the target product.

## Definitions

Let W be a factor-pair suffix matrix,

```
W = [[a,b],[c,d]],   det(W) = ±1.
```

Define the two row forms

```
L_1(x,y) = a*x + b*y,
L_2(x,y) = c*x + d*y.
```

For a column vector x=(x,y), define

```
Q_W(x,y) = L_1(x,y) L_2(x,y)
         = A*x^2 + B*x*y + C*y^2,
A=ac, B=ad+bc, C=bd.
```

Let u be one of the nine two-move prefix pairs, let r=(1,3), and write Wu=(p,q), Wr=(p',q'). Set N=pq, m=p'q', and alpha=|det(u,r)|/2. Define

```
X = p*q',  Y = q*p',  S = (X+Y)/2.
```

The target pair and root-tail pair are primitive factor pairs with odd coordinates.

## Statement

**(a) Row factorization and discriminant one.** The form is the product of the two integer row forms of W,

```
Q_W = L_1 L_2,
B^2 - 4*A*C = (ad-bc)^2 = 1.
```

Both row forms are primitive because W is unimodular. Consequently, the polynomial factorization of Q_W determines W up to simultaneous sign change of both rows and interchange of the two rows. These give four equivalent row factorizations.

**(b) Cross-product separation.** The row cross-products satisfy

```
X*Y = N*m,
X+Y = 2*S,
|X-Y| = 2*alpha.
```

Therefore,

```
{X,Y} = {S-alpha, S+alpha},
N*m = (S-alpha)(S+alpha),
S^2 = N*m + alpha^2.
```

Equivalently, the form evaluations are

```
Q_W(u) = N,
Q_W(r) = m,
Q_W(u+r) = N + m + 2*S.
```

**(c) Unique form reconstruction.** Since det(u,r)=±2 alpha is nonzero, the three evaluation points u, r and u+r determine a unique binary quadratic form over Q. Consequently, N and m, together with the positive square root S=sqrt(N*m+alpha^2), determine Q_W uniquely.

**(d) Factor-pair recovery from the tail product.** Suppose N=pq with gcd(p,q)=1 and gcd(N,alpha)=1. Then

```
{gcd(N,S-alpha), gcd(N,S+alpha)} = {p,q}.
```

Thus, for a target odd semiprime with distinct prime factors, knowing m, together with N and the known alpha, recovers its two prime factors by one integer square root and two GCD computations.

If gcd(N,alpha)>1 and N>alpha, then gcd(N,alpha) already supplies a nontrivial factor of the semiprime. Hence the coprimality condition does not hide a difficult exceptional semiprime case in this setting.

**(e) Information equivalence and algorithmic scope.** For an actual target node with its two-move prefix fixed, knowing the root-tail product m is sufficient to recover the target factor pair by (d), subject to the stated semiprime conditions. Conversely, knowing the target factor pair determines its unique Berggren path (T03), hence its two-move prefix and remaining suffix W, and therefore determines m=Q_W(r).

Thus, in this tree setting, knowing m is equivalent to knowing the target factorization. This is an information equivalence, not a factoring algorithm: the theorem does not provide a way to obtain m from N alone. T23 reconstructs the complete root-tail vector from three complete shadow vectors, but does not derive m from the target product alone or from the three shadow products alone.

## Example

For the target prefix AA and suffix ACB, the target pair is (17,43), the root-tail pair is (9,23), N=731, m=207 and alpha=2. Then

```
X = 17*23 = 391,
Y = 43*9 = 387,
S = (391+387)/2 = 389,
731*207 + 2^2 = 389^2.
```

The GCDs recover the factors:

```
gcd(731,389-2) = 43,
gcd(731,389+2) = 17.
```

The three form evaluations are Q_W(u_AA)=731, Q_W(r)=207 and Q_W(u_AA+r)=731+207+2*389=1716.
