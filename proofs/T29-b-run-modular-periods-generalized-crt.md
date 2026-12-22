---
id: T29
type: proof
title: B-Run Modular Periods and Generalized CRT Synchronization
---

## Proof

**(a)** The factor-pair B transition is (p,q) -> (q,p+2q). This is multiplication by H. Applying it repeatedly gives the recurrence x_(j+2)=2*x_(j+1)+x_j and the stated pair formula by induction.

**(b)** The characteristic polynomial of H is X^2-2X-1, with discriminant 8.

For an odd prime ell, the polynomial has distinct roots because ell does not divide 8. If 2 is a quadratic residue modulo ell, both roots lie in the multiplicative group of the field F_ell. The matrix is diagonalizable over F_ell, and each nonzero eigenvalue has order dividing ell-1. Hence H^(ell-1)=I modulo ell.

If 2 is a quadratic non-residue, the polynomial is irreducible over F_ell and its roots lie in F_(ell^2). The roots are nonzero and each has multiplicative order dividing ell^2-1. Diagonalizing over F_(ell^2) gives H^(ell^2-1)=I modulo ell.

For ell=2, direct calculation gives

```
H^2 = [[1, 2],
       [2, 5]] = I (mod 2).
```

We use the elementary lifting fact: if X=I+ell^j Y with j>=1, then X^ell=I (mod ell^(j+1)) for odd ell; for ell=2, X^2=I (mod 2^(j+1)). The odd-prime statement follows by expanding (I+ell^j Y)^ell and observing that every nonconstant term is divisible by ell^(j+1). The 2-adic statement follows from X^2=I+2^(j+1)Y+2^(2j)Y^2.

Starting with the exponent E_ell, which makes H^E_ell congruent to I modulo ell, repeated lifting therefore gives

```
H^(E_ell * ell^(e-1)) = I (mod ell^e).
```

For ell=2 the same conclusion follows by starting with E_2=2. Taking the least common multiple over the pairwise coprime prime-power components gives H^U_n=I modulo n by CRT.

Since H^U_n z=z, the orbit of z returns after U_n steps. The least positive return time tau_n(z) divides U_n: the return times of an invertible cyclic action are exactly the multiples of its least positive period.

**(c)** The divisor-reduction procedure maintains the invariant H^t z=z modulo n. If a prime r divides t and H^(t/r)z=z, removing r preserves the invariant. At termination, no prime divisor r of the remaining t can be removed.

If the returned t were larger than the true period tau_n(z), then tau_n(z) would divide t and t/tau_n(z)>1. Choose a prime r dividing that quotient. Then tau_n(z) divides t/r, so H^(t/r)z=z, contradicting termination. Thus the returned t is exactly tau_n(z).

**(d)** By CRT, H^k z=z modulo N if and only if H^k z_i=z_i modulo every n_i. For each component this is equivalent to tau_(n_i)(z_i) dividing k. The least positive k satisfying all these divisibilities is their least common multiple.

**(e)** The generalized CRT theorem for possibly non-coprime moduli states that the system k=r_i modulo tau_i is solvable exactly when every pair of residues agrees modulo the gcd of its moduli. When it is solvable, all solutions form one residue class modulo the least common multiple. Applying this theorem to the local B periods gives the claim. Since the moduli n_i are pairwise coprime but the periods tau_i need not be, the compatibility conditions cannot in general be omitted.

**(f)** All nonnegative members of the compatible global class are k_0+tT for integers t>=0 after choosing the least nonnegative representative k_0. The first such member not smaller than L is L+((k_0-L) mod T). It belongs to [L,U] exactly when it is no larger than U.
