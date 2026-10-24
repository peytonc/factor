---
id: T06
type: proof
title: Modular Orbit Graph (Finite State Machine)
---

## Proof

The state space `(Z/MZ)^3` has a finite cardinality of M^3. The factor state matrices A, B, and C have determinants of +/-1. Since `gcd(det(G), M) = 1`, these matrices are invertible elements of the group GL(3, Z/MZ). Invertibility ensures that each generator acts as a permutation of the finite state space.

A permutation of a finite set has finite order, so each inverse `G^-1` is a positive power of `G`. Every backward edge can therefore be replaced by forward moves, and the set of states reachable from `v_root` (the orbit) is strongly connected. Every orbit state satisfies `v[0] * v[1] ≡ v[2]^2 (mod M)`, but the orbit does not fill that quadric: for `M = 5` it holds 12 of the quadric's 24 non-zero points.
