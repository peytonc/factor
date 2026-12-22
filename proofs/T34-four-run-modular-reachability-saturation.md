---
id: T34
type: proof
title: Four-Run Modular Reachability Saturation
---

## Proof

Write \(M=\prod_{i=1}^t m_i\), where the \(m_i=\ell_i^{a_i}\) are the
pairwise-coprime prime-power components of \(M\). Work first in one local
ring \(\mathbb Z/m_i\mathbb Z\), and suppress the index \(i\).

It is convenient to use coordinates \((p,d)\), where \(d=q-p\). In these
coordinates the pure runs have the formulas

\[
C^x(p,d)=(p+xd,d),\qquad
A^y(p,d)=(p,d+2yp).
\]

These follow directly from the factor-pair transitions. T28 gives the exact
return periods at a pair with first coordinate \(p\) and difference \(d\):

\[
P_A(m_i;p)=\frac{m_i}{\gcd(m_i,2p)},\qquad
P_C(m_i;d)=\frac{m_i}{\gcd(m_i,d)}.
\]

In particular, each local period divides \(m_i\).

Because the source pair is primitive, \(p\) and \(d=q-p\) cannot both be
nonunits in the local ring: otherwise both \(p\) and \(q=p+d\) would be
divisible by \(\ell_i\). Similarly, the target pair is primitive, so \(r\)
and \(e=s-r\) cannot both be nonunits. Thus at least one of \(p,d\) is a
unit, and at least one of \(r,e\) is a unit.

We construct four local exponent residues for the fixed run pattern
\(C^xA^yC^zA^w\), using two cases.

### Case 1: The target difference \(e\) is a unit

Choose

\[
x_i=
\begin{cases}
0,&p\text{ is a unit},\\
1,&p\text{ is a nonunit}.
\end{cases}
\]

If \(p\) is a nonunit, source primitivity forces \(d\) and \(q=p+d\) to be
units. Hence in either branch

\[
P=p+x_i d
\]

is a unit. Define

\[
y_i=(e-d)(2P)^{-1},\qquad
z_i=(r-P)e^{-1},\qquad
w_i=0
\]

in \(\mathbb Z/m_i\mathbb Z\). Since \(M\) is odd, 2 is a unit. The four
local runs act as

\[
(p,d)
\xrightarrow{C^{x_i}}(P,d)
\xrightarrow{A^{y_i}}(P,e)
\xrightarrow{C^{z_i}}(r,e)
\xrightarrow{A^0}(r,e).
\]

Thus the target is reached.

The local periods for the four slots are, respectively,

\[
\left(
\frac{m_i}{\gcd(m_i,d)},
\frac{m_i}{\gcd(m_i,2P)},
\frac{m_i}{\gcd(m_i,e)},
\frac{m_i}{\gcd(m_i,2r)}
\right).
\]

These are precisely the C- and A-run periods at the start of their
respective slots. The second and third periods equal \(m_i\), because
\(P\) and \(e\) are units.

### Case 2: The target difference \(e\) is a nonunit

Target primitivity forces \(r\) to be a unit. Choose

\[
y_i=
\begin{cases}
0,&d\text{ is a unit},\\
1,&d\text{ is a nonunit}.
\end{cases}
\]

If \(d\) is a nonunit, source primitivity forces \(p\) to be a unit.
Consequently,

\[
D=d+2y_i p
\]

is a unit in either branch. Set

\[
x_i=0,\qquad
z_i=(r-p)D^{-1},\qquad
w_i=(e-D)(2r)^{-1}.
\]

Then

\[
(p,d)
\xrightarrow{C^{x_i}}(p,d)
\xrightarrow{A^{y_i}}(p,D)
\xrightarrow{C^{z_i}}(r,D)
\xrightarrow{A^{w_i}}(r,e).
\]

Again, the target is reached. The four local periods are

\[
\left(
\frac{m_i}{\gcd(m_i,d)},
\frac{m_i}{\gcd(m_i,2p)},
\frac{m_i}{\gcd(m_i,D)},
\frac{m_i}{\gcd(m_i,2r)}
\right).
\]

The third period equals \(m_i\), because \(D\) is a unit, and the fourth
equals \(m_i\), because \(r\) is a unit.

### Synchronization across prime powers

In either case, the four local exponent residues and their four corresponding
local periods have now been specified. Every period in slot \(j\) divides
the prime power \(m_i\). Since the \(m_i\) are pairwise coprime, the local
periods for a fixed slot are pairwise coprime across all components.

Apply the ordinary Chinese Remainder Theorem separately to each of the four
slots. This produces global exponents \(x,y,z,w\) whose reductions modulo
each local period equal the prescribed local exponent residues.

By T28, changing a run exponent by a multiple of its starting-pair period
does not change that run's terminal pair modulo the corresponding prime
power. Applying this fact successively to the four slots shows that the
global word \(C^xA^yC^zA^w\) sends the source to the target modulo every
\(m_i\), and hence modulo \(M\).

A CRT representative may be zero. Replace any zero representative by one
positive full combined period for that slot; this preserves every local
residue and makes all four exponents positive. The word therefore consists
of exactly four maximal runs.

### Padding to any larger exact run count

At the target pair \(v=(r,s)\), T28 supplies positive periods
\(P_C(M;e)\) and \(P_A(M;r)\). Their corresponding powers fix \(v\) modulo
\(M\). Starting after the final A-run, append a C-run of exponent
\(P_C(M;e)\), then an A-run of exponent \(P_A(M;r)\), and continue
alternating as needed. Every appended run is positive, fixes the same
residue pair, and differs in generator from its predecessor.

This adds any prescribed number of runs without changing the terminal
residue. Hence every exact run count \(R\ge4\) reaches the target.

Finally, any finite collection of odd moduli is equivalent to its odd least
common multiple. The same construction applies to that combined modulus,
which proves the modular-pruning consequence and completes the theorem.
