---
id: T05
type: proof
title: Modular Algebraic State Transition
---

## Proof

The state transition `v_(d+1) = G_(d+1) * v_d` represents a linear transformation in Z^3. The natural projection map `phi : Z -> Z/MZ` is a ring homomorphism, which implies that it commutes with matrix multiplication, satisfying `phi(G_(d+1) * v_d) = phi(G_(d+1)) * phi(v_d)`.

By induction, the state at any depth d is given by the composite transformation of the generator sequence modulo M: `v_d ≡ (G_d * ... * G_2 * G_1) * v_root (mod M)`. Since the cardinality of (Z/MZ)^3 is finite (M^3), the infinite sequence of transitions is mapped into a finite set of states.
