---
id: T27
type: theorem
title: Pure-Generator Run Algebra
depends_on: [T01]
variables: [p, q, d, k, x_n, N]
---

## Summary

> A consecutive run of one Berggren generator admits an exact closed form or a one-dimensional recurrence. A and C runs have direct linear formulas and exact inversions from the terminal odd-leg product; B runs are described by a second-order recurrence.

## Definitions

For a factor pair 0<p<q, set d=q-p. The factor-pair transitions are
A(p,q)=(p,2p+q), B(p,q)=(q,2q+p), C(p,q)=(q,2q-p).
A run G^k means k consecutive applications of G, where k is a nonnegative integer. Let N be the product of the terminal pair.

## Statement

**(a) A-run.** For every k>=0,
A^k(p,q)=(p,q+2kp).
If its terminal product is N, then
k=(N-pq)/(2p^2),
provided the quotient is a nonnegative integer.

**(b) C-run.** With d=q-p>0,
C^k(p,q)=(p+kd,q+kd).
Writing x=p+kd gives N=x(x+d), hence
x=(sqrt(d^2+4N)-d)/2, and k=(x-p)/d.
A valid inverse requires d^2+4N to be a perfect square, x integral with x>=p, and d|(x-p).

**(c) B-run.** Define x_0=p, x_1=q, and x_(n+2)=2*x_(n+1)+x_n. Then
B^k(p,q)=(x_k,x_(k+1))
for every k>=0, and N=x_k*x_(k+1). For fixed initial p,q, a B-run length can be recovered by finding the index with this product, if one exists.

**(d) Uniqueness.** For fixed positive p<q, x_n is strictly increasing. Thus x_n*x_(n+1) is strictly increasing and at most one B-run length produces a specified N.

## Proof

For A, p is invariant and q increases by 2p per step. Induction gives the closed form and N=p(q+2kp), yielding the inverse.

For C, the difference between the new coordinates is (2q-p)-q=q-p=d, so d is invariant and the first coordinate increases by d per step. Induction gives (p+kd,q+kd). Setting x=p+kd yields N=x(x+d); the quadratic formula and stated divisibility conditions give the inverse.

For B, if the current pair is (x_n,x_(n+1)), one step produces (x_(n+1),2x_(n+1)+x_n)=(x_(n+1),x_(n+2)). Induction proves the recurrence formula. Since x_(n+1)>x_n>0, consecutive products strictly increase, proving uniqueness.
