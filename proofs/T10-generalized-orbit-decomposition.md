---
id: T10
type: proof
title: Generalized Modular Orbit Decomposition
---

## Proof

The CRT applies to rings of the form `Z/MZ ≅ prod Z/(pi_i^k_i)Z`, since the moduli `pi_i^k_i` are pairwise coprime. Each matrix of `Gamma` acts componentwise on the rings `Z/(pi_i^k_i)Z`, so `Phi` is one-to-one. It is onto by the argument of T09: the determinant-1 part of `Gamma` contains the image of `SL(2, Z/MZ) ≅ prod SL(2, Z/(pi_i^k_i)Z)` acting on `(p, q)`, and each factor is transitive on the pairs `(p, q)` not both divisible by `pi_i`. Within one component the orbit cannot be decomposed further by the CRT, because powers of the same prime `pi_i` are not coprime.

The cardinality `|O_(omega_comp_i)|` follows because the PPT state vector is never zero mod `pi_i` (primitive). The projection from modulo `pi_i^k_i` to modulo `pi_i` is surjective with fibers of size `pi_i^(2(k_i - 1))` on the 2D quadric of the orbit, lifting the solutions from the field `Z/pi_iZ` to the ring `Z/pi_i^k_iZ`.

