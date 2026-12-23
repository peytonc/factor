# T35 computational follow-up

This directory contains reproducible experiments supporting T35. They are
not additional theorem statements and do not establish a quantitative mixing
bound for the original Berggren walk.

## Components

- t35_projective.py retains a standard-library reference implementation of
  polynomial multiplication, monic remainders, product/remainder trees, split
  discriminants, cross-resultants, and tree-guided recovery when a batch GCD
  equals N. The optional FLINT backend uses optimized polynomial products and
  monic remainder trees; it does not call field-only discriminant routines.
- run_t35_benchmarks.py compares fixed/adaptive IID affine sampling, IID
  samples from the full projective product space, root/stationary Berggren
  walks with fixed/adaptive sample schedules, two adaptive IID projective
  starting policies, and an instrumented Brent rho baseline.
- compare_adaptive_initial_batches.py isolates the projective adaptive
  starting-batch policy on balanced and unbalanced semiprimes. Hidden factors
  remain in the parent harness for validation only.
  Semiprimes are generated reproducibly; each search routine receives only
  N and its own pseudorandom generator. The known factors are retained only
  by the outer harness for checking whether the returned value is a factor.
- t35_api.py exposes a parameterized factoring entry point. It receives
  only N and T35Parameters; semiprime generation and hidden-factor validation
  are isolated in the benchmark harness.
- run_t35_parameter_grid.py explores Cartesian products of sampler, startup
  batch, checkpoint growth, sample budget, and arithmetic backend. It uses a
  spawned process pool, but automatically limits concurrency using available
  RAM as well as CPU affinity. The conservative default planning reservation
  is 4 GiB per worker plus 12 GiB for the OS. Each test is capped at 1 million
  observations by default, and workers are recycled after two tests to
  release retained native allocations. The parent alone writes CSVs. Its
  randomized factor-size mode uses shuffled balanced cycles so every ordered
  size pair in the selected range appears once per cycle.
- t35_mixing_diagnostics.py computes exact finite-field lag-return
  probabilities and root-start total-variation distances for the projective
  chain. These are finite computations, not a proof of a uniform mixing rate.

## Reproduce

From the repository root, run:

    python benchmarks/run_t35_benchmarks.py --scenarios 12x12,16x16,12x20 --trials 3 --seed 20261222 --csv benchmarks/t35_results.csv

For the optional FLINT backend, install it and compare both implementations:

    python -m pip install -e ".[test,fast]"
    python benchmarks/run_t35_benchmarks.py --backends python,flint --scenarios 12x12,16x16,12x20 --trials 3 --seed 20261222 --csv benchmarks/t35_backends.csv

    python benchmarks/compare_adaptive_initial_batches.py --scenarios 16x48,20x40,20x20,24x24 --trials 3 --seed 20261225 --csv benchmarks/t35_adaptive_starts.csv
    python benchmarks/run_t35_parameter_grid.py --trials 5 --max-runtime-hours 12
    # Resume a stopped grid run without repeating completed configurations or rho baselines:
    python benchmarks/run_t35_parameter_grid.py --trials 5 --max-runtime-hours 12 --resume

    # Conservative randomized run. --workers 24 is a request, not a promise.
    python benchmarks/run_t35_parameter_grid.py --random-factor-bits 32:48 --workers 24 \
      --worker-memory-gib 4 --memory-reserve-gib 12 \
      --memory-sample-cap 1000000 --worker-max-tasks 2 --shuffle-configs \
      --csv benchmarks/t35_random_v3_results.csv \
      --baseline-csv benchmarks/t35_random_v3_rho_baselines.csv \
      --summary-csv benchmarks/t35_random_v3_summary.csv
    # Resume with the exact same arguments plus --resume:
    python benchmarks/run_t35_parameter_grid.py --random-factor-bits 32:48 --workers 24 \
      --worker-memory-gib 4 --memory-reserve-gib 12 \
      --memory-sample-cap 1000000 --worker-max-tasks 2 --shuffle-configs \
      --csv benchmarks/t35_random_v3_results.csv \
      --baseline-csv benchmarks/t35_random_v3_rho_baselines.csv \
      --summary-csv benchmarks/t35_random_v3_summary.csv --resume
    # Example expanded grid:
    python benchmarks/run_t35_parameter_grid.py --scenarios 16x16,16x48,24x24,24x40 --initial-batches 16,32,64,128,256 --growth-factors 1.25,1.5,2,3 --max-sample-multipliers 4,8,16 --samplers iid_projective,iid_affine,berggren_root,berggren_stationary --trials 10 --max-runtime-hours 24
    python benchmarks/t35_mixing_diagnostics.py --primes 5,11,31,101 --max-lag 8 --max-steps 12 --csv benchmarks/t35_lag_diagnostics.csv

    pytest tests/test_t35_projective_algorithms.py

The scenario 12x20 is unbalanced; 12x12 and 16x16 are balanced.
The seed and trial order determine both the generated semiprimes and the
independent per-algorithm random streams. The CSV intentionally does not
contain the hidden factors or target paths.

## Parameterized factoring API and long-running grid

A standalone call looks like:

    from benchmarks.t35_api import T35Parameters, factorize_t35

    # The default backend is pure Python; install the fast extra and select
    # backend="flint" for performance experiments.
    parameters = T35Parameters(
        sampler="iid_projective",
        initial_batch=64,
        batch_growth=2.0,
        max_sample_multiplier=8,
        backend="flint",
        seed=20261226,
    )
    factor = factorize_t35(N, parameters)

The API accepts N, an immutable T35Parameters object, and an optional
diagnostics dictionary. Its parameter axes are:

- sampler: `iid_projective`, `iid_affine`, `berggren_root`,
  `berggren_stationary`;
- initial batch: first checkpoint size;
- batch growth: any finite factor greater than one (not only doubling);
- maximum sample multiplier: cap relative to the N-only fourth-root target;
- optional absolute max_samples cap;
- polynomial backend: standard-library `python` or optional `flint`;
- RNG seed: deterministic replay.

The grid runner keeps factorization separate from data generation and
verification. Each generated input has one rho baseline record; the same
record is joined to every T35 configuration for that input. T35's timed run
has statistics disabled, then (by default) a deterministic diagnostic replay
collects counters. The replay's time is reported separately and is not used
as the algorithm wall time.

Every result row includes N bit length, known factor bit lengths and their
gap (harness metadata only), sampler/configuration, success, elapsed time,
sample count, checkpoint-size summaries, duplicate observations, incremental
discriminant and cross-resultant counts, polynomial merge counts, and the
complete counter map as JSON. Berggren rows additionally report A/B/C counts,
generator run count, longest repeated-generator run, and a compact path digest.
The summary CSV aggregates median and 90th-percentile time, success rate,
sample counts, and path/work counters per scenario and configuration.

The runner writes and flushes each row so interrupted long runs retain
their results. `--workers` requests independent worker processes; the
effective count is limited by both CPU affinity and estimated available RAM.
By default, the runner reserves 4 GiB per worker and 12 GiB for the OS. These
are conservative planning estimates rather than operating-system hard memory
limits. The default `--memory-sample-cap 1000000` also caps each individual
T35 attempt after calculating its normal N-scaled budget. The CSV records the
uncapped budget, effective sample cap, whether the budget was clipped,
available memory, worker count, and worker PIDs. Use a new output filename
when changing the CSV schema or resource policy.

With `--random-factor-bits 32:48`, the runner creates an endless randomized
workload unless `--cases` is supplied. It shuffles all 289 ordered factor-bit
pairs once per cycle, then repeats with a new deterministic shuffle. This
provides randomized test order and balanced coverage of every size pair.
Each prime is generated by drawing fresh random odd candidates and accepting
Miller-Rabin probable primes; factors are not passed to T35. The CSV records
both factor bit lengths, smaller/larger factor sizes, the bit-size gap,
`log2(q/p)`, cycle, and position in that cycle. Miller-Rabin uses the
configured number of random bases, so the generated factors are reproducible
probable primes rather than formal primality certificates.

On Python 3.11 and newer, workers are restarted after two tests by default
(`--worker-max-tasks`) to release memory retained by Python and native
allocators. Press Ctrl+C to stop: queued work is cancelled, already-running
jobs are collected where possible, and the summary is regenerated from the
raw CSV. Rerunning the same command with `--resume` starts at the first
incomplete input and skips its completed configurations while reusing the
saved rho baseline. Keep the same seed, factor-bit range, prime-round count,
parameter grid, memory sample cap, and output paths when resuming. `--max-runtime-hours` remains available
for an automatic stop, but is not needed for a manually controlled run.

## Arithmetic and interpretation

Polynomial coefficients are represented low-degree first. The discriminant
is evaluated as the signed product of P'(x_i) at the roots of the monic
split polynomial P(T)=product(T-x_i). The product/remainder tree is valid
over composite residue rings because every divisor used in reduction is
monic; no inverse of an arbitrary coefficient is required.

The standard-library reference backend uses schoolbook polynomial
multiplication. The optional FLINT backend accelerates polynomial products and
monic remainder operations over the composite ring Z/NZ. Direct FLINT
discriminant and resultant routines are not used because they reject composite
moduli. Neither backend is currently claimed to beat Pollard rho.

### When a batch GCD is N

A batch GCD equal to N means that collisions occurred in both prime
components; it does not mean that any one pair collided in both. The
implementation removes duplicate residues modulo N, builds one balanced
product tree, and computes the leaf derivative products. If an individual
derivative GCD is proper, it is already a factor witness.

When those derivative GCDs are all 1 or N, the recovery path reuses the
existing tree. For a leaf whose derivative has GCD N, the sibling nodes on
its path to the root partition all other samples. Evaluating those sibling
polynomials at the leaf either gives a proper factor immediately or identifies
an ambiguous GCD-N subtree, which is descended in place until a single
pairwise difference exposes a proper GCD. Cross-block recovery uses the same
idea: it builds the right-hand product tree once, evaluates it at the left
points, and descends that retained tree for an ambiguous point.

This replaces recursive rebuilding of sub-batch product trees and repeated
cross-resultants with one initial tree per recovery problem, one scan of the
per-point products, and targeted descent through only ambiguous blocks.
The normal discriminant computation is unchanged. With distinct affine
residues modulo N, a pair cannot collide modulo both prime factors, so a
GCD-N collision block must eventually contain a proper pairwise GCD. If all
remaining pairs are identical modulo N, deduplication removes them and
another batch is needed.

### What is counted

The benchmark records wall time, Python-traced peak allocation, successes,
sample count, Berggren walk steps, product-tree multiplication count,
an estimate of coefficient products in the product tree, remainder-tree
call count, and Brent rho iterations, modular multiplications, GCD calls,
and batches. Product-tree operation estimates and rho modular-operation
counts are different kinds of work; do not compare them as if they were
identical machine instructions.

tracemalloc measures Python-traced allocations, not process RSS. Timings
are sensitive to Python version, CPU, interpreter warm-up, and tracing
overhead. Use repeated runs and retain raw CSV before drawing performance
conclusions.

## Mathematical limitations

T35 proves factor extraction conditional on a selective projective
collision. It does not prove that successive observations of one Berggren
walk are independent or give a quantitative mixing rate. Under a stationary
uniform start on P^1(F_p), the exact lag-k return probability is

    trace(P_p^k)/(p+1),

where P_p is the transition matrix. It need not equal the IID value
1/(p+1). The diagnostics compute these quantities for small finite fields.

The coupled walk modulo pq uses the same A/B/C choices in both components.
Its joint transition is not the product of two independent local chains.
Consequently, local collision probabilities alone do not determine the
selective-collision probability.

T36 now supplies a theoretical expected selective-collision upper bound
(O(\sqrt p+\log N)) for the original coupled walk, under its stated
large-prime hypotheses. That theorem does not change the interpretation of
these measurements: the benchmark remains a correctness and measurement
baseline, not evidence of a competitive factoring algorithm. ECM and GNFS
are not included as baselines.


## T36 theoretical result

The T36 proof combines a two-step singular-value contraction, obtained by
transferring squarefree expansion to the exact Gram-step support, with the
Markov-chain birthday theorem. It proves an expected
\(O(\sqrt p+\log N)\) selective-collision upper bound for sufficiently large
distinct prime factors \(p<q\). It explicitly does not assume independent
successive observations or replace the coupled operator by a tensor product
of marginal chains.

The proof and exact finite checks are in
[../proofs/T36-dependent-selective-collisions.md](../proofs/T36-dependent-selective-collisions.md)
and [../docs/T36-computational-followup.md](../docs/T36-computational-followup.md).
The result bounds walk steps only. Determinant/GCD scans, batch discriminants,
polynomial operations, subdivision, memory, and wall time still need to be
measured before any factoring-performance comparison.

## Practical implementation updates

The Berggren sampler now has three target-only modes: the historical root
start, an exact stationary random start, and geometrically growing adaptive
batches. The stationary start samples a uniform pair modulo N and accepts it
only when gcd(a,b,N)=1; a proper GCD is returned immediately. The accepted
pair projects to independent uniform projective states modulo the prime
components by CRT. This is an implementation of the T30 state-space result,
not an extra theorem.

Projective states remain homogeneous through the walk. Nonzero denominator
checks are batched, and all unit denominators are inverted with one modular
inverse rather than one inverse per sample. The common point at infinity is
handled separately; a nonunit numerator there directly exposes a factor.

The runner compares IID affine sampling, adaptive IID affine sampling, IID
full-projective sampling, adaptive IID full-projective sampling, root-start and
stationary-start Berggren walks, fixed and adaptive batch schedules, and Brent
rho. Affine samples are independent uniform residues modulo N, so CRT gives
independent uniform finite-field samples in the two prime components. The
full-projective sampler instead draws N-primitive residue pairs, which project
by CRT to independent uniform projective points (including infinity). Adaptive
IID and adaptive Berggren modes use the same geometric checkpoint schedule
and incremental discriminant backend, so their collision-search efficiency
can be compared directly.
The affine-only sampler remains as a separate control. The runner records
the selected backend, unique observations, observations converted to affine
coordinates, actual fallback reprocessing, walk steps, denominator-product
GCDs, inversions, incremental discriminant batches, wall time, and
Python-traced peak allocation. The FLINT adaptive path updates the cumulative
discriminant via Disc(PQ)=Disc(P)Disc(Q)Res(P,Q)^2 and only invokes full
subdivision when a combined GCD is N. It defers the cumulative polynomial
multiplication until after the updated discriminant GCD and recovery checks;
when that checkpoint finds a factor, the unused merge is skipped. The CSV
records `incremental_polynomial_merges` and
`incremental_polynomial_merge_skips` to make this measurable. Product-tree
coefficient estimates remain estimates, not measured FLINT or Python
instruction counts. The Python reference backend is the default so a
standard-library installation remains usable; request `--backends python,flint`
explicitly to include FLINT.

The FLINT implementation is optional and must be installed with
`python-flint`. Its discriminant and cross-difference outputs are checked
against the pure-Python reference over composite moduli, including semiprime
examples. FLINT's native discriminant and resultant methods reject composite
coefficient moduli, so the implementation deliberately computes both through
monic product/remainder trees. Passing these arithmetic checks establishes
exact agreement on tested cases, not a performance advantage. Use repeated
larger runs and retain raw CSV before drawing any timing conclusion.

### Adaptive starting batch

The full-projective IID adaptive path starts with 64 observations by default
and doubles the checkpoint only if no factor has appeared. Its maximum sample
budget remains N-derived. A small start avoids paying for an N^(1/4)-scale
first batch when the smaller prime factor is much smaller than sqrt(N), while
still allowing the schedule to grow for balanced factors.

A paired 3-trial-per-case comparison on 16x48, 20x40, 20x20, and 24x24-bit
semiprimes found 12/12 successes for starts 16, 32, 64, and N^(1/4)/2. Start
64 took 39.25 ms median overall versus 56.36 ms for N^(1/4)/2. On 16x48 it
used 1,024 rather than 31,284 median samples; on 20x40 it used 2,048 rather
than 14,456. It was 7–17% slower on the two balanced cases. The same-run Brent
Pollard-rho median was 0.464 ms, so this is a T35 adaptive-schedule improvement,
not evidence that T35 beats Pollard rho. Raw data is preserved in the
[adaptive-start comparison workflow](https://github.com/peytonc/factor/actions/runs/51248240630).

The separate GitHub Actions workflow
[`.github/workflows/factor-benchmarks.yml`](../.github/workflows/factor-benchmarks.yml)
runs medium-size cases (20x20, 20x28, 24x24, and 24x32 factor bits) and stores
the raw CSV as a workflow artifact. It can also be launched manually from the
repository's Actions tab. These sizes remain exploratory and should be
increased as runtime and memory permit.
