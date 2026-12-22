---
id: T24
type: proof
title: Common-Suffix Quadratic Form and Factor Separation
---

## Proof

**(a)** By definition, the two rows of W give the linear forms L_1 and L_2, and their product is Q_W. Expanding gives

```
B^2 - 4AC
= (ad+bc)^2 - 4(ac)(bd)
= (ad-bc)^2
= det(W)^2
= 1.
```

Because W is unimodular, each row is primitive: a common divisor of either row would divide det(W). The two row forms are non-associate because their coefficient determinant is ±1. Unique factorization in Z[x,y] therefore shows that Q_W determines its two primitive linear factors up to their order and multiplication of both by -1. These are the four stated row factorizations.

**(b)** Let X=pq' and Y=qp'. Then

```
X*Y = (pq)(p'q') = N*m,
X+Y = 2S,
X-Y = p*q' - q*p' = det(W) det(u,r).
```

Since |det(u,r)|=2 alpha and |det(W)|=1, we have |X-Y|=2 alpha. The sum and difference give the unordered pair {X,Y}={S-alpha,S+alpha}, and hence N*m=(S-alpha)(S+alpha) and S^2=N*m+alpha^2.

Also,

```
Q_W(u+r)
= (L_1(u)+L_1(r))(L_2(u)+L_2(r))
= N + m + L_1(u)L_2(r) + L_1(r)L_2(u)
= N + m + X + Y
= N + m + 2S.
```

**(c)** Write the coefficient vector as (A,B,C). Its evaluations at u=(x1,y1), r=(x2,y2), and u+r give a linear system with rows

```
(x1^2, x1*y1, y1^2),
(x2^2, x2*y2, y2^2),
((x1+x2)^2, (x1+x2)(y1+y2), (y1+y2)^2).
```

The determinant of this evaluation matrix is exactly

```
-det(u,r)^3.
```

It is nonzero because alpha is positive. Therefore the system has exactly one solution over Q. The values N, m and N+m+2S, with S the positive square root of N*m+alpha^2, determine Q_W uniquely.

**(d)** Since N=pq and gcd(p,q)=1, it is enough to show gcd(q,q')=1 and gcd(p,p')=1. If a positive integer divides both q and q', then it divides

```
p*q' - q*p' = ±2 alpha.
```

It also divides q and hence N. Since N is odd and gcd(N,alpha)=1, this common divisor must be 1. The same argument applied to p and p' shows gcd(p,p')=1.

It follows that

```
gcd(N,X) = gcd(pq,pq') = p*gcd(q,q') = p,
gcd(N,Y) = gcd(pq,qp') = q*gcd(p,p') = q.
```

Since {X,Y}={S-alpha,S+alpha}, the two GCDs in the statement are p and q in some order.

If N is an odd semiprime and gcd(N,alpha)>1, then N>alpha implies that this GCD is a proper nontrivial divisor of N, so it already reveals a factor.

**(e)** If the target factor pair is known, T03 gives its unique path from the root. The first two moves identify u, and the remaining moves identify W. Applying W to r=(1,3) gives the root-tail pair and its product m=Q_W(r). The forward implication follows from (d): knowing m gives S by the positive integer square root and then gives p,q by the two GCDs.

This equivalence is about the information contained in m for a target known to be a node in the specified tree. It does not show how to calculate m from N without already having equivalent information.
