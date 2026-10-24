---
id: T07
type: theorem
title: Prime Modular Axis Alignment
depends_on: [T06]
variables: [M, v, B_M, I_M, X_axes, p, q, a]
---

## Summary

> For prime M, a zero odd-leg residue holds iff exactly one factor (p or q) is congruent to zero.

## Definitions

- Let `M` be an odd prime modulus.
- Let `v = [p^2, q^2, a]^T in Orbit(M)` be a state vector in the modular orbit Orbit(M).
- Let `B_M = { v in Orbit(M) : v[2] ≡ 0 (mod M) }` be the set of axis nodes.
- Let `I_M = { v in Orbit(M) : v[2] ≢ 0 (mod M) }` be the set of interior nodes.
- Let `X_axes = { v in Orbit(M) : v[0] ≡ 0 (mod M) XOR v[1] ≡ 0 (mod M) }` be the set of nodes lying strictly on exactly one geometric axis of the parameter space.

## Statement

- `v in B_M  <=>  v in X_axes`: the odd leg is zero mod M iff exactly one factor (p or q) is zero mod M.
- `v in I_M  =>  p ≢ 0 (mod M) AND q ≢ 0 (mod M)`.
- The origin `p ≡ q ≡ 0 (mod M)` is never reached.
