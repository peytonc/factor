---
id: T05
type: theorem
title: Modular Algebraic State Transition
depends_on: [T01]
variables: [v, G, M, d]
---

## Summary

> Projects the infinite tree into a finite ring (Z/MZ)^3 via a ring homomorphism that commutes with the generators.

## Definitions

- Let `v_(d+1) ≡ G_(d+1) * v_d (mod M)` define the state transition over the finite ring (Z/MZ)^3.

## Statement

Establishes a homomorphism mapping the infinite PPT tree into a finite directed state-transition graph over Z/MZ. The linear algebraic structure of T01 is preserved under modular arithmetic. By projecting the state transitions onto a finite ring, the trajectory of any path in the infinite tree is mapped to a path within a bounded modular state space.
