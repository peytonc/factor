---
id: T08
type: theorem
title: Prime Modular Orbit Cardinality
depends_on: [T01, T06, T07]
variables: [M, Orbit_M]
---

## Summary

> Gives exact state counts per odd-leg residue class in the prime modular orbit.

## Definitions

- Let `M` be an odd prime modulus.

## Statement

- `|Orbit(M)| = (M^2 - 1) / 2`.
- `|{ v in Orbit(M) : v[2] ≡ 0 (mod M) }| = M - 1`.
- `|{ v in Orbit(M) : v[2] ≡ k (mod M) }| = (M - 1)/2` for each `k in {1, ..., M-1}`.
