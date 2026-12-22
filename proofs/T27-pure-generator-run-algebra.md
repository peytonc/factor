---
id: T27
type: proof
title: Pure-Generator Run Algebra
---

## Proof

The factor-pair transitions are A(p,q)=(p,2p+q), B(p,q)=(q,2q+p), and C(p,q)=(q,2q-p).

For A, p remains fixed and q increases by 2p at each step. Hence A^k(p,q)=(p,q+2kp), and the terminal product is pq+2kp^2.

For C, d=q-p is invariant because the new difference is (2q-p)-q=q-p. The first coordinate increases by d each step, giving C^k(p,q)=(p+kd,q+kd). Its product is x(x+d) with x=p+kd, yielding the stated quadratic inverse.

For B, set x_0=p and x_1=q. A B step maps (x_n,x_(n+1)) to (x_(n+1),2x_(n+1)+x_n). The recurrence therefore gives B^k(p,q)=(x_k,x_(k+1)). Positivity implies strict increase of x_n and of consecutive products, so the run length is unique when it exists.
