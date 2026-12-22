---
id: T28
type: theorem
title: A/C Modular Run Periods and CRT Synchronization
depends_on: [T01, T09, T10, T27]
variables: [n, p, q, d, k, P_A, P_C, n_i, r_i]
---

## Summary

> In factor-pair coordinates modulo n, pure A and C runs have exact state-dependent periods. For pairwise coprime modulus components, every chosen tuple of local run offsets is represented by one global exponent, found by CRT.

## Definitions

Let n >= 2 and consider an ordered factor-pair residue (p,q) in (Z/nZ)^2. The transitions are

```
A(p,q) = (p, q+2p)
C(p,q) = (q, 2q-p).
```

Set d = q-p. Let P_A(n;p) and P_C(n;d) denote the least positive integers k for which A^k(p,q)=(p,q) and C^k(p,q)=(p,q), respectively, modulo n.

For pairwise coprime moduli n_1,...,n_s, write N = product_i n_i and let (p,q) be one common integer starting pair, reduced in each component.

## Statement

**(a) Exact A-run period.**

```
A^k(p,q) = (p, q+2kp)  (mod n)
P_A(n;p) = n / gcd(n, 2p).
```

**(b) Exact C-run period.**

```
C^k(p,q) = (p+kd, q+kd)  (mod n),  d=q-p
P_C(n;d) = n / gcd(n, d).
```

Both formulas allow non-primitive residue pairs and periods equal to 1.

**(c) Product of local periods.**

For either generator G in {A,C}, let P_i be the period of the starting pair modulo n_i and P_N the period modulo N. Then

```
P_N = product_i P_i.
```

In particular, the P_i are pairwise coprime because each divides n_i.

**(d) CRT synchronization of run positions.**

For any chosen local offsets r_i modulo P_i, there is a unique global exponent k modulo P_N satisfying

```
k = r_i (mod P_i)  for every i.
```

At that exponent, the global factor-pair residue modulo N reduces to the selected local factor-pair residue at offset r_i in every component.

**(e) Testing an allowable exponent interval without enumeration.**

Let r be the unique CRT residue in [0,P_N-1], and let 0 <= L <= U be an allowable run-length interval. The least exponent k >= L in that residue class is

```
k_min = L + ((r-L) mod P_N).
```

The interval contains an admissible exponent if and only if k_min <= U.

## Scope and limitation

The periods in this theorem are exact for ordered factor-pair residues (p,q). The map (p,q) -> (p^2,q^2,pq) can identify distinct pair residues over a composite modulus, so the induced period of the three-coordinate state can be smaller. The theorem synchronizes a chosen tuple of pair-coordinate phases; a modular state constraint that corresponds to several pair phases must retain that union of phases.

This result compresses pure A/C run positions. It does not yet address B-run periods or arbitrary words containing switches between generators.
