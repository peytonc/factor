---
id: T05
type: theorem
title: Modular Algebraic State Transition
depends_on: [T01]
variables: [v, G, M, d, P, a, N_AB]
---

## Summary

> Projects the infinite tree into a finite ring (Z/MZ)^3 via a ring homomorphism that commutes with the generators; modulo 4 it shows that a fixes the parity of the number of A and B moves.

## Definitions

- Let `v_(d+1) ≡ G_(d+1) * v_d (mod M)` define the state transition over the finite ring (Z/MZ)^3.
- Let `N_AB(P)` be the number of A and B moves on a path P.

## Statement

Establishes a homomorphism mapping the infinite PPT tree into a finite directed state-transition graph over Z/MZ. The linear algebraic structure of T01 is preserved under modular arithmetic. By projecting the state transitions onto a finite ring, the trajectory of any path in the infinite tree is mapped to a path within a bounded modular state space.

**Corollary (mod-4 parity).** The homomorphism needs no assumption on M. For `M = 4` every node's state reduces to `[1, 1, 1]` or `[1, 1, 3]`; A and B exchange the two, and C fixes each. Hence the node reached by a path P has

    a ≡ 3 (mod 4)   <=>   N_AB(P) is even,

so `a_target mod 4` fixes the parity of the number of A and B moves on the path to the target node. Modulo 8 the move counts give no such rule: the paths AC and CA have the same moves but end at `a ≡ 5` and `a ≡ 1 (mod 8)`.
