---
id: T32
type: theorem
title: Logarithmic Bound on Maximal Generator Runs
depends_on: [T03, T16, T27]
variables: [p, q, N, R, d, k, t, q_j]
---

## Summary

> Although a Berggren path can contain linearly many individual moves, its unique path decomposes into only logarithmically many maximal constant-generator runs. Every two successive maximal inverse runs reduce the larger factor by at least a factor of three.

## Definitions

Let \((p,q)\) be a nontrivial factor pair of a PPT node, with

\`\`\`
1 < p < q,  p and q odd,  gcd(p,q)=1.
\`\`\`

Let \(R(p,q)\) be the number of maximal constant-letter blocks in its unique root path from T03. Reversing the path preserves this number, so it may be counted by grouping consecutive inverse moves while descending from \((p,q)\) to the root \((1,3)\).

The inverse moves from T16 are

\`\`\`
A^(-1)(p,q) = (p, q-2p)     when q > 3p,
B^(-1)(p,q) = (q-2p, p)     when 2p < q < 3p,
C^(-1)(p,q) = (2p-q, p)     when p < q < 2p.
\`\`\`

A maximal inverse run consists of all consecutive applications of the same inverse generator until its ratio condition no longer holds.

## Statement

**(a) Two-run contraction.** Let \((p_j,q_j)\) be the pair after \(j\) maximal inverse runs, with \(q_j\) its larger coordinate. Whenever two further runs occur,

\`\`\`
q_(j+2) <= q_j / 3.
\`\`\`

**(b) Logarithmic run-count bound.** The inverse process terminates at \((1,3)\). Pairing its runs gives

\`\`\`
R(p,q) <= 2 floor(log_3(q/3)) + 1.
\`\`\`

In particular, the number of maximal generator runs is \(O(\log q)\), even though their individual lengths need not be small.

**(c) Bound using only the target odd leg.** If \(N=pq\) and the target is a nontrivial odd semiprime, then \(p\ge3\), so \(q\le N/3\). Therefore,

\`\`\`
R(p,q) <= 2 floor(log_3(N/9)) + 1.
\`\`\`

This bound is available from the known target product without knowing either factor.

**(d) Long paths can have one run.** For every \(k\ge0\),

\`\`\`
C^k(1,3) = (1+2k, 3+2k).
\`\`\`

Thus \((101,103)\), whose odd leg is \(10403\), has a 50-move path consisting of the single run \(C^{50}\). T27 recovers this run directly from the terminal product by solving \(x(x+2)=10403\), giving \(x=101\) and \(k=50\).

## Algorithmic consequence and limitation

T27 supplies exact algebra for individual runs, and T29 supplies modular periods for B-runs. T32 shows that a complete target path has only logarithmically many run slots, so a run-compressed representation avoids work proportional to long repeated-letter segments.

This is a structural compression result, not yet a factoring algorithm. It does not determine the run letters or run lengths from \(N\), and enumerating all possible run-letter patterns is not claimed to be faster than trial division. Any proposed run-based factoring method must still demonstrate how the unknown run sequence and run lengths are recovered efficiently.
