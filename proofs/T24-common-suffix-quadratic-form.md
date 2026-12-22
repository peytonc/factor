---
id: T24
type: proof
title: Common-Suffix Quadratic Form
---

## Proof

**(a)** Expanding the coefficients gives

```
B^2 - 4AC
= (ad+bc)^2 - 4(ac)(bd)
= (ad-bc)^2
= det(W)^2
= 1.
```

**(b)** By definition Q_W(x)=product of the two coordinates of Wx, so Q_W(u)=N and Q_W(r)=m. Also,

```
Q_W(u+r)
= (L1(u)+L1(r))(L2(u)+L2(r))
= N + m + L1(u)L2(r) + L1(r)L2(u)
= N + m + 2S.
```

By T19, the determinant separation |det(Wu,Wr)|=2 alpha gives N*m+alpha^2=S^2.

**(c)** Write the coefficient vector as (A,B,C). Its evaluations at u=(x1,y1), r=(x2,y2), and u+r give a linear system with rows

```
(x1^2, x1*y1, y1^2),
(x2^2, x2*y2, y2^2),
((x1+x2)^2, (x1+x2)(y1+y2), (y1+y2)^2).
```

The determinant of this evaluation matrix is, up to sign, det(u,r)^3, which is nonzero because alpha is positive. Therefore the system has exactly one solution over Q.

**(d)** The final statement records the logical scope: the theorem reconstructs Q_W when m is supplied, but does not provide a method to obtain m from N alone.
