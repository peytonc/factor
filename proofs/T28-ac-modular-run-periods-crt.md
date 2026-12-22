---
id: T28
type: proof
title: A/C Modular Run Periods and CRT Synchronization
---

## Proof

**(a)** Each A step leaves p fixed and adds 2p to q. Induction gives A^k(p,q)=(p,q+2kp). The pair returns to its starting residue exactly when n divides 2kp. The least positive k satisfying this divisibility is the additive order of 2p in Z/nZ, namely n/gcd(n,2p).

**(b)** A C step maps (p,q) to (q,2q-p)=(p+d,q+d), where d=q-p. The difference of the coordinates remains d, so induction gives C^k(p,q)=(p+kd,q+kd). The pair returns exactly when n divides kd. The least positive such k is n/gcd(n,d).

**(c)** Let N=product_i n_i with pairwise coprime n_i. For any integer x,

```
gcd(N,x) = product_i gcd(n_i,x).
```

Applying this with x=2p for A and x=d for C gives

```
N/gcd(N,x) = product_i (n_i/gcd(n_i,x)).
```

The period formulas from (a) and (b) therefore give P_N=product_i P_i. Since P_i divides n_i, the periods P_i are pairwise coprime.

**(d)** The Chinese Remainder Theorem applied to the pairwise coprime periods P_i gives a unique residue k modulo product_i P_i with k=r_i modulo P_i for every i. By (c), this product is P_N. The closed forms in (a) and (b) depend only on the starting pair and the exponent modulo n_i, so the global run at exponent k reduces to the local run at offset r_i in each component.

**(e)** All nonnegative exponents in the CRT class are r+tP_N. The least such exponent not smaller than L is L+((r-L) mod P_N). It lies in the closed interval [L,U] exactly when it is at most U. This gives an interval-membership test without scanning the exponents.
