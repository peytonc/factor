---
id: T29
type: theorem
title: B-Run Modular Periods and Generalized CRT Synchronization
depends_on: [T01, T27, T28]
variables: [H, n, z, ell, e, E_ell, U_n, tau_n, r_i]
---

## Summary

> A B-run is a second-order linear recurrence governed by a fixed 2x2 matrix. A finite, explicit matrix-exponent bound gives an exact starting-pair period by divisor reduction. Across coprime modulus components, the global period is the least common multiple of the local periods, and local run positions synchronize exactly when the generalized CRT compatibility conditions hold.

## Definitions

Use the ordered factor-pair column vector z=(p,q)^T and the B-transition matrix

```
H = [[0, 1],
     [1, 2]].
```

The determinant of H is -1, so it is invertible modulo every n. Thus B^k z is the pair after k consecutive B moves. Equivalently, if x_0=p, x_1=q and x_(j+2)=2*x_(j+1)+x_j, then B^k(p,q)=(x_k,x_(k+1)).

For n >= 2, define the starting-pair period

```
tau_n(z) = min { k >= 1 : H^k z = z (mod n) }.
```

Write the known modulus factorization as n = product_(ell^e || n) ell^e. For an odd prime ell, let (2/ell) be the Legendre symbol and set

```
E_ell = ell - 1   if (2/ell) = +1,
        ell^2 - 1 if (2/ell) = -1.
```

Set E_2=2. Define the explicit return exponent bound

```
U_n = lcm_(ell^e || n) ( E_ell * ell^(e-1) ).
```

## Statement

**(a) Recurrence and matrix representation.** For every k >= 0,

```
B^k(p,q) = (x_k, x_(k+1)),
x_0=p, x_1=q, x_(j+2)=2*x_(j+1)+x_j.
```

Equivalently, H^k acts on the ordered factor-pair column vector.

**(b) Explicit exponent bound.** The matrix satisfies

```
H^U_n = I (mod n).
```

Consequently, tau_n(z) divides U_n for every starting pair z.

**(c) Exact period by divisor reduction.** Given the prime factorization of U_n, the following procedure returns tau_n(z) exactly:

1. Set t=U_n.
2. For each prime r dividing U_n, while r divides t and H^(t/r) z = z (mod n), replace t by t/r.
3. Return t.

This uses modular matrix exponentiation rather than walking the B orbit. Its runtime depends on factoring U_n; the theorem does not claim that factoring this auxiliary exponent is free.

**(d) Global period over coprime modulus components.** If n_1,...,n_s are pairwise coprime, N=product_i n_i, and z_i is z reduced modulo n_i, then

```
tau_N(z) = lcm_i tau_(n_i)(z_i).
```

Unlike the A/C periods in T28, these local B periods need not be pairwise coprime, even though the moduli are.

**(e) Generalized CRT synchronization.** Let tau_i=tau_(n_i)(z_i). A tuple of local B-run offsets r_i (mod tau_i) comes from one global exponent k if and only if

```
r_i = r_j (mod gcd(tau_i,tau_j))
```

for every pair i,j. When compatible, k is unique modulo lcm_i tau_i. When incompatible, no single global B-run exponent realizes all requested local phases.

**(f) Interval test.** Let k_0 be the least nonnegative generalized-CRT solution and T=lcm_i tau_i. For integer bounds 0 <= L <= U, the least (nonnegative) exponent k >= L in that class is

```
k_min = L + ((k_0-L) mod T).
```

The closed interval [L,U] contains a compatible global exponent exactly when k_min <= U.

## Scope and limitations

The period is for the ordered factor-pair residue (p,q). Projection to the three-coordinate state (p^2,q^2,pq) can identify distinct ordered-pair residues and therefore can have a shorter period.

Computing tau_n by divisor reduction requires factoring U_n. The bound is explicit once the modulus is factored, but this is not a proof of a uniformly fast period algorithm for arbitrary large moduli.

T29 handles a single consecutive B-run. It does not yet synchronize arbitrary words containing switches among A, B, and C.
