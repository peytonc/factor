---
id: T06
type: theorem
title: Modular Orbit Graph (Finite State Machine)
depends_on: [T05]
variables: [M, G, Gamma, Orbit_M, v_root, v_d, a_target]
---

## Summary

> The modular state graph is strongly connected because the generators are invertible permutations of a finite space; hence no residue test modulo any M that leaves the number of remaining moves free can rule out a prefix.

## Statement

Projects the infinite descent of the PPT tree into a finite directed graph modulo M. Because the matrices A, B, C are invertible and act on a finite state space, the modular graph is strongly connected. This holds for every modulus `M >= 2`, odd or even, because `det(G) = ±1` is a unit modulo every M.

**Corollary (no residue pruning).** Let `v_d` be any node of the tree, the end of some prefix path. For every modulus M and every state `u` in Orbit(M), some continuation path from `v_d` ends at a node congruent to `u` modulo M; in particular every prefix can be continued to a node congruent to the target node modulo M. A test that discards a prefix because `v_d mod M` cannot lead to `a_target mod M` therefore never discards anything, for any M. The corollary concerns reachability in some number of moves; it says nothing about tests that also fix the number of remaining moves.
