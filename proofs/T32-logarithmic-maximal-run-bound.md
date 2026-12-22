---
id: T32
type: proof
title: Logarithmic Bound on Maximal Generator Runs
---

## Proof

The inverse rules and their ratio intervals follow from T16. Because \(p,q\) are odd and coprime, \(q=2p\) is impossible. Also \(q=3p\) implies \(p=1,q=3\), the root. Thus every non-root pair lies in exactly one of the three inverse regions.

Write \(Q=\max(p,q)=q\). We prove that after any two successive maximal inverse runs, the new larger coordinate is at most \(Q/3\). The proof is a case split on the first run.

**Case 1: The first run is A.**

Here \(q>3p\). Repeating \(A^{-1}\) gives \((p,s)\), where \(p<s\le3p\); if \(s=3p\), coprimality forces the root and there is no next run. Otherwise the next inverse letter is B or C. Either first inverse step sends \((p,s)\) to a pair whose larger coordinate is \(p\). Since \(q>3p\), this is less than \(q/3\).

**Case 2: The first run is C.**

Write \(d=q-p\). Then \(0<d<p\), \(d\) is even, and \(\gcd(p,d)=1\). Write

\`\`\`
p = k*d + t,    k >= 1,    0 < t < d.
\`\`\`

The maximal C-inverse run preserves the difference \(d\) and ends at \((t,t+d)\). The original larger coordinate is

\`\`\`
q = (k+1)*d + t.
\`\`\`

If \(t>d/2\), the next inverse move is B, taking \((t,t+d)\) to \((d-t,t)\). Its larger coordinate is \(t<q/3\), since \(q-3t=(k+1)d-2t>0\).

If \(t<d/2\), the next run is A. Let its endpoint be \((t,s)\), where

\`\`\`
s = t + d - 2*j*t,    j >= 1,    t < s <= 3*t.
\`\`\`

Hence \(d=s-t+2jt\ge s+t\), and

\`\`\`
q = (k+1)*d+t
  >= 2*d+t
  >= 2*s+3*t
  >= 3*s.
\`\`\`

Thus the larger coordinate after the next run is at most \(q/3\).

The remaining equality case \(t=d/2\) forces \(t=1,d=2\), because \(\gcd(t,d)=1\). The endpoint is then the root \((1,3)\), so no next run exists.

**Case 3: The first run is B.**

Initially \(2p<q<3p\). One inverse B step gives \((r,p)\), where

\`\`\`
r = q-2p,    0 < r < p,    q=2p+r.
\`\`\`

If the maximal B-run has at least two steps, then the second B inverse step is allowed, so \(2r<p<3r\), and it gives \((p-2r,r)\). The larger coordinate is \(r<q/3\), because \(q-3r=2(p-r)>0\). Additional B inverse steps only decrease the larger coordinate.

It remains to consider a B-run of exactly one step. Its endpoint is \((r,p)\), outside the B interval. Since the coordinates are odd, the ratio cannot equal 2; equality at 3 would be the root. Thus either \(p>3r\) or \(r<p<2r\).

If \(p>3r\), the next run is A and ends at \((r,s)\), where

\`\`\`
s = p - 2*j*r,    j >= 1,    r < s <= 3*r.
\`\`\`

Then the original larger coordinate satisfies

\`\`\`
q = 2p+r
  = 2*s + (4*j+1)*r
  >= 2*s+5*r
  > 3*s.
\`\`\`

If \(r<p<2r\), the next run is C. Put \(d=p-r\), so \(0<d<r\) and \(\gcd(r,d)=1\). Write \(r=k*d+t\), with \(k\ge1\) and \(0<t<d\). The C-run ends at \((t,t+d)\). Since \(q=2p+r=3r+2d\),

\`\`\`
q = (3*k+2)*d + 3*t,
q - 3*(t+d) = (3*k-1)*d > 0.
\`\`\`

So the larger coordinate after that run is also less than \(q/3\).

These cases establish the two-run contraction.

**Run-count bound.**

Let \(s=\lfloor R(p,q)/2\rfloor\). After \(s\) pairs of inverse runs, the larger coordinate is at most \(q/3^s\). The process ends at the root, whose larger coordinate is 3. Therefore

\`\`\`
3 <= q / 3^s,
3^(s+1) <= q,
s <= floor(log_3(q/3)).
\`\`\`

Since \(R(p,q)\le2s+1\), part (b) follows.

For a nontrivial semiprime \(N=pq\), the smaller prime factor satisfies \(p\ge3\), giving \(q\le N/3\). Substitution proves part (c).

Finally, T27 gives \(C^k(p,q)=(p+k(q-p),q+k(q-p))\). At the root \(d=2\), so \(C^k(1,3)=(1+2k,3+2k)\). For \(k=50\), this is \((101,103)\), and the product is \(10403\). The C-run inverse from T27 yields \(x=(\sqrt{d^2+4N}-d)/2=101\), hence \(k=50\). This proves part (d) and completes the proof.
