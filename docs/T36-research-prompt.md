# AI Research Prompt: T36 — Dependent Selective Collisions in the Berggren Walk

Continue the factorization research in:

https://github.com/peytonc/factor

Work directly on main. Do not create or use other branches.

Begin by inspecting the current HEAD and independently reviewing T35, its computational follow-up, T30, and T31. Treat previous empirical claims as hypotheses to recheck.

## Research outcome (T36)

The central question now has a conditional asymptotic upper bound. For
distinct primes (P_0le p<q), the original same-letter Berggren trajectory
satisfies
[
mathbb E[	au_{m sel}]=O(sqrt p+log(pq)).
]
The bound is from every initial projective state. It uses the squarefree
expansion theorem for perfect connected Zariski closures and the Markov-chain
birthday theorem. The one-step singular gap is zero; the proof instead
establishes a two-step singular contraction through the exact Gram-step
support.

See the formal statement and proof in
[theorems/T36-dependent-selective-collisions.md](../theorems/T36-dependent-selective-collisions.md)
and [proofs/T36-dependent-selective-collisions.md](../proofs/T36-dependent-selective-collisions.md).
The exact finite checks and external references are recorded in
[T36-computational-followup.md](T36-computational-followup.md).

The result does not supply a matching lower bound, a Poisson approximation,
an (O(sqrt p)) bound uniform in arbitrary imbalance, or a practical
factoring advantage over Pollard rho. Search routines remain factor-blind.


## Central research question

For an odd semiprime N = p q whose factors are unknown, how long does one random Berggren trajectory modulo N take to produce a selective projective collision?

A selective collision means that two observations reduce to the same point in P^1(F_p) but different points in P^1(F_q), or vice versa. Such a collision exposes a nontrivial factor through the GCD of the corresponding determinant with N.

The search algorithm must receive only N and its random seed/state. It must never receive p, q, a target tree path, a precomputed factor residue, or any other hidden factor information. Known factors may be retained outside the search solely to verify benchmark outputs.

## Mandatory mathematical tasks

1. Reconstruct the exact original Markov chain. Define the projective transition matrix P_l for the original A/B/C walk on P^1(F_l). Independently prove irreducibility, aperiodicity, and uniform stationarity. Verify every transition formula, including the point at infinity.

2. Quantify single-component dependence. Prove the stationary identity

   Pr[X_0 = X_k] = trace(P_l^k)/(l+1).

   Derive rigorous bounds on lag correlations, spectral gap, singular values, non-normal effects, and convergence from the root. Do not infer a mixing theorem from numerical eigenvalues or finite-field experiments.

3. Analyze the coupled semiprime walk. The same random A/B/C letter drives both reductions modulo p and q. Analyze the joint transition operator

   K = (A_p tensor A_q + B_p tensor B_q + C_p tensor C_q)/3.

   Do not replace K with P_p tensor P_q. Determine invariant components, stationary law, irreducibility, periodicity, and dependence between the two prime components. Seek counterexamples for small prime pairs.

4. Prove selective-collision bounds. For observations X_0,...,X_t, study the first pair whose projective reductions collide modulo exactly one prime component. Seek rigorous upper and lower bounds and, where justified, birthday or Poisson approximations with explicit error terms. Separate within-prime collision from selective collision and account for pair dependence.

5. Audit batch GCD equal to N. Independently prove or disprove that deduplication modulo N, sub-batch discriminants, and cross-resultants recover a selective pair whenever one exists among the samples. Search for counterexamples and test all small semiprimes exhaustively.

6. Compare alternative walks only when their full factoring costs can be analyzed. Explore lazy or symmetric generator distributions if useful. Distinguish rigorously between properties of a modified walk and the original forward Berggren walk.

7. Establish asymptotic complexity. Determine whether expected selective-collision time is O(sqrt(p)), where p is the smaller prime factor, whether a matching lower bound holds, and whether any constants or structural improvements can beat Pollard rho. Do not assume the answer.

## Computational program

Use exact finite-field enumeration for small primes and prime pairs. Develop adversarial and random starting-state tests, exact lag-return tables, joint-chain checks, and reproducible Monte Carlo experiments.

Test balanced and unbalanced semiprimes over increasing bit sizes. Compare the original Berggren walk against independent affine projective sampling, Brent Pollard rho, and other appropriate Pollard-rho cycle strategies. Include ECM when the target sizes and available implementation make it a meaningful baseline.

Measure wall time, peak memory, sample count, walk steps, modular multiplications, GCD operations, polynomial operations, and success/failure rates. Preserve raw seeded inputs and outputs. Never pass hidden factors or target paths into the search routines.

Account for the cost of every auxiliary operation, including sample conversion, denominator GCDs, batch construction, polynomial arithmetic, subdivision, and any factorization of auxiliary moduli.

## Research discipline

Distinguish established theorems, conditional propositions, computational evidence, and conjectures. Seek counterexamples before attempting general proofs. Check balanced and unbalanced semiprimes separately.

A faster-mixing walk does not automatically produce a faster factoring algorithm. A collision in one prime component does not automatically produce a selective collision. Do not use independence assumptions for successive observations or for the two prime components unless they are proved.

Do not promote numerical observations into theorem statements. State the exact hypotheses for every claimed bound. If a proof fails, identify the obstruction precisely.

## Repository contributions

Preserve the existing repository structure. Do not create a T36 theorem merely to fill the catalog.

If a genuinely new mathematical result survives independent checking, add its theorem, independent proof, exact validator, and corresponding README and test documentation. Keep reproducible experiments separate from theorem assertions.

Run the relevant tests and record exact commands and results. Commit directly to main only after mathematical validation and successful execution of the relevant tests. If no new theorem or practical improvement emerges, commit a carefully documented negative result or make no code change and explain why.

## Required deliverable

Answer the central question with the strongest result that can actually be justified: either a rigorous selective-collision time bound for the original coupled Berggren walk, or a rigorous obstruction/equivalence showing why it cannot outperform established collision-based factoring methods.

State explicitly what remains unknown, what assumptions are necessary, and whether the result changes the practical factoring outlook.
