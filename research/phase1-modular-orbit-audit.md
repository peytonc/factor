# Phase 1 audit: T09 and T10 modular-orbit decomposition

## Scope

This audit reviews the logical support currently given for T09 (square-free moduli) and T10 (odd prime-power and mixed moduli). It does not replace either theorem and does not claim a counterexample to either statement.

## What CRT proves immediately

For pairwise coprime moduli m_i with product M, the ring isomorphism
Z/MZ ~= product_i Z/m_i Z induces a bijection on ambient state spaces:
(Z/MZ)^3 ~= product_i (Z/m_i Z)^3.

Because A, B and C have integer entries, this bijection intertwines each generator action componentwise. Consequently, the image of Orbit(M) is exactly the orbit of the single diagonal starting tuple (v_root mod m_i)_i under the *same words* in A, B and C.

This is a synchronized/diagonal orbit. CRT alone does not identify it with the full Cartesian product of the separate component orbits.

## T09 proof gap

The current T09 proof attempts to establish full-product surjectivity using a determinant-one subgroup, projective special linear groups, and Goursat's lemma. The proof does not provide the required subgroup projections, simplicity/non-isomorphism hypotheses, treatment of small prime components, or the action-level argument converting group surjectivity into transitivity on the claimed product of state orbits.

The numerical tests for configured small square-free moduli are useful evidence, but they do not prove the general statement for every odd square-free modulus.

**Audit conclusion:** CRT equivariance is established. The claimed full Cartesian-product orbit decomposition remains unproved by the current written argument and should be treated as open pending a complete group-action proof or a counterexample.

## T10 proof gap

For a prime power p^k, the ambient CRT decomposition has only one component and therefore says nothing about the size of the orbit within that component. The claimed fiber size p^(2(k-1)) requires a proof that the generated group acts transitively on the relevant primitive projective residue classes over Z/p^k Z, together with a precise account of the sign identification in the factor-pair-to-state-vector map.

The current proof asserts that the determinant-one part contains the required SL(2, Z/p^k Z) action, but does not derive this containment from the actual A, B and C generators. The Hensel-fiber count is therefore not established by the current proof.

For mixed odd moduli, CRT again gives a synchronized orbit inside the product of prime-power component orbits. Full product surjectivity requires an additional argument; it does not follow from componentwise action alone.

**Audit conclusion:** retain the CRT equivariance and componentwise transition statements. Mark full-product and uniform-fiber cardinality claims as requiring proof. Existing finite tests remain experimental validation only.

## Recommended disposition

1. Do not use T09's full Cartesian-product conclusion as a theorem dependency for new algorithms until its group-action proof is completed.
2. Do not use T10's prime-power cardinality formula as a proven pruning bound until the primitive projective orbit and lifting argument is supplied.
3. Preserve existing tests, but label them as finite computational checks rather than proof of universal statements.
4. Future modular algorithms should represent reachable global states as the synchronized orbit of local tuples. This representation is correct by CRT and does not assume product surjectivity.
