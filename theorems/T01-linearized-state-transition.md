---
id: T01
type: theorem
title: Linearized Algebraic State Transition
depends_on: []
variables: [v, G, A, B, C, p, q, a]
---

## Summary

> Maps PPT geometry (c,b) to algebraic factors via linear matrices A/B/C acting on v=[p^2,q^2,a]^T.

## Definitions

- Let `v_(d+1) = G_(d+1) * v_d` be the state transition to a child node at depth d+1.

## Statement

The children of a node `v` are `A v`, `B v` and `C v`. On the factor pair the three moves are
`A: (p, q) -> (p, 2p + q)`, `B: (p, q) -> (q, 2q + p)` and `C: (p, q) -> (q, 2q - p)`, i.e. the 2x2 matrices
`[[1,0],[2,1]]`, `[[0,1],[1,2]]` and `[[0,1],[-1,2]]`.

Matrix **A** preserves the factor p, increases a, and preserves orientation with det(A) = 1.

Matrix **B** promotes the old q to the new p, increases a, and reverses orientation with det(B) = -1.

Matrix **C** promotes the old q to the new p, increases a, and preserves orientation with det(C) = 1.
