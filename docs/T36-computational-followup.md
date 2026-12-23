# T36 computational follow-up

This file records the exact finite checks accompanying T36. It does not turn
finite-field computations into a proof of expansion or a mixing theorem.

## Exact validator

The validator in
\`tests/test_t36_dependent_selective_collisions.py\` checks:

- The four exact Gram-support witnesses \(S,R,G,V\), the identity \(SRG=A^2\),
  and the two nontrivial unipotent matrices with distinct fixed projective lines.
- All three projective transition maps over \(\mathbb F_\ell\) for
  \(\ell=3,5,7,11,13\), including the point at infinity.
- Permutation stationarity, local root reachability, and the aperiodicity
  self-loop on those fields.
- Same-letter coupled reachability for \((p,q)=(3,5),(3,7),(5,7),(5,11)\).
- Exact lag-return fractions and the counterexample
  \(1/36\ne(1/6)(1/9)\) for the lag-one joint return at \((3,5)\).

Run it from the repository root with:

    pytest tests/test_t36_dependent_selective_collisions.py

These tests verify finite algebraic identities and small state graphs. They do
not validate the external expansion theorem or the Markov birthday theorem;
those are the explicit mathematical inputs to the proof.

## Experimental boundary

No new Monte Carlo claim or large-bit factoring benchmark is included in this
contribution. T35's target-only benchmark remains a baseline for later work.
In particular, this update does not add an ECM comparison, process-RSS
measurement, or evidence of a practical speed advantage over Pollard rho.

## External theorem inputs

1. A. Salehi Golsefidy and P. P. Varju, “Expansion in perfect groups,”
   *Geometric and Functional Analysis* 22 (2012), Theorem 1,
   [arXiv:1108.4900](https://arxiv.org/abs/1108.4900).
2. C. R. Matthews, L. N. Vaserstein and B. Weisfeiler,
   “Congruence properties of Zariski-dense subgroups I,”
   *Proceedings of the London Mathematical Society* 48 (1984), 514–532,
   [doi:10.1112/plms/s3-48.3.514](https://doi.org/10.1112/plms/s3-48.3.514).
3. J. H. Kim, R. Montenegro, Y. Peres and P. Tetali,
   “A Birthday Paradox for Markov Chains with an Optimal Bound for Collision
   in the Pollard Rho Algorithm for Discrete Logarithm,” *Annals of Applied
   Probability* 20 (2010), 495–521, Theorem 3.2,
   [doi:10.1214/09-AAP625](https://doi.org/10.1214/09-AAP625).
