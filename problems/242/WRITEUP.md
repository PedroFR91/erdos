# Erdős #242 (Erdős–Straus): a reproducible verification up to 10^18

**Review:** PARTIAL, erdosproblemaday.com, 2026-12-23 — https://erdosproblemaday.com/submission/hdv564 (tables, small cases and survivor certificates checked; four random sieve chunks reproduced exactly; the full sieve was not rerun by the reviewers).

**Claim.** For every integer 2 < n ≤ 10^18 there are integers 0 < x < y < z with
4/n = 1/x + 1/y + 1/z.

**Status of the bound.** 10^17 was established by Salez (2014, arXiv:1406.6307). Mihnea and
Dumitru (2025, arXiv:2509.00128) reported 10^18. Their §2.2 disposes of the numbers left by the
sieve with the sentence that "none of them were prime", and gives no list, no count and no
primality method. This is a new, independent computation that reaches 10^18. Every step comes
with something a reader can re-check, and it does not depend on any primality claim.

**Reproduce:** `cd problems/242 && python verify_all.py` (about 5 min). The script:
- re-proves the sieve tables;
- re-verifies all n < 10^8;
- checks that the 1270 chunk files cover every residue class up to 10^18;
- re-checks the 13,151 explicit decompositions.

`--rerun=K` also re-runs K random sieve chunks and compares them with the published output. The
full sieve is `sieve.c` (MSVC: `build.bat`), and took 6.4 h with 8 threads on a Ryzen 7 5700G.

## Method

1. **Reduction to primes ≡ 1 (mod 24).** Scaling a solution for p by k gives one for kp, and
   4/4 = 1/2 + 1/3 + 1/6. So n = 4 and the odd primes suffice. Three identities with distinct
   denominators cover the other odd primes:
   - p = 4t−1: 4/p = 1/(t+1) + 1/(t(t+1)) + 1/(tp), and p = 3 uses 1/1 + 1/4 + 1/12;
   - p = 3t−1: 4/p = 1/t + 1/p + 1/(tp);
   - p = 8t−3: 4/p = 1/(2t) + 1/(tp) + 1/(2tp).
2. **Covered classes** (`families.py`). We start from Salez's two equations:
   - (I) 4ABCD = A + B + nC, which gives 4/n = 1/(ABD) + 1/(nACD) + 1/(nBCD);
   - (II) 4ABCD = n(A + B) + C, which gives 4/n = 1/(BCD) + 1/(ACD) + 1/(nABD).

   Fixing some of A, B, C, D and solving for the rest gives a congruence n ≡ c (mod M), and every
   n in that class has a solution. We use five such families (Salez's 14a, 14b, 14c, 15a, 15b).

   Distinctness of x, y, z is proved per family for n ≥ n_min. An entry is discarded when its one
   degenerate value of n lies in its own class. Entries are used only for n ≥ 10^8.
3. **Base residues.** Modulo G = 24·5·7·11·13·17·19·23 = 892,371,480, 152,398 classes ≡ 1 (mod 24)
   are not covered by an entry with M | G. Salez, with seven families, had 147,348.
4. **Sieve** (`sieve.c`). It runs over n = r + kG ≤ 10^18 for each of those classes r:
   - 40 moduli are applied as word-parallel bit sieves;
   - up to 2,213 further moduli (all primes ≤ 20,000) are tested per survivor.

   What remains is classified as:
   - a perfect square, hence composite;
   - a number with 2^(n−1) ≢ 1 (mod n), hence proved composite;
   - a base-2 probable prime, which is written out.
5. **Survivors** (`direct.py`). Each probable prime n gets an explicit decomposition. We take
   x = (n+m)/4 and a divisor d of x² with m | nx + d and m | nx + (nx)²/d. Then
   y = (nx + d)/m and z = (nx + (nx)²/d)/m.
6. **Small n** (`small.py`). All odd primes below 10^8 (5,761,454 of them) are handled directly.

## Results (n ≤ 10^18)

| quantity | count |
|---|---|
| candidates n = r + kG ≤ 10^18 in the 152,398 base classes | 170,778,653,750,936 |
| left after the 40 bit-sieve moduli | 350,161,418,063 |
| left after all moduli: below 10^8 (done by small.py) | 147 |
| left after all moduli: perfect squares | 59,473,914 |
| left after all moduli: Fermat-composite (base 2) | 19,989 |
| left after all moduli: base-2 probable primes, each with an explicit decomposition | **13,151** |

All 13,151 probable-prime survivors are in fact prime (BPSW, which has no exceptions below 2^64).
With our filters the sieve therefore does **not** leave only composites. Survivors have to be
certified individually, which is what `results/sieve_1e18_solutions.txt` does (`n x y z`, one
line each). For example, 128434834755265921 is a prime that no class entry covers, and it has the
decomposition x = 32108708688816485, y = 217046141823848228811482891763564,
z = 28873275030056217663162985409774539210798855207534491518768935140.

## Checks of the code

- `verify_tables.py` is an exhaustive check, taking 3 min:
  - every class removed by each of the 2,253 sieve moduli is matched to a family entry;
  - every one of the 80,531 entries used is evaluated at a large n in its class with exact
    arithmetic;
  - the 152,398 base classes are rebuilt step by step, with another 514 entries evaluated.
- `crosscheck_counts.py` re-implements the sieve independently in numpy (direct n mod m, no bit
  patterns). Its per-chunk counts agree exactly with `sieve.c` at N = 10^13.
- `crosscheck_large.py` does the same for whole residue classes at N = 10^18 (k up to 1.12·10^9),
  and gives an exact match.
- `verify_coverage.py` takes random n, finds the covering entry for each n the sieve removes,
  and builds and checks the decomposition (8,000 samples).

## Who did what

The code, the computation and this write-up are by Claude (Anthropic) working with PedroFR91.
PedroFR91 chose the problem, provided the machine, approved the plan and reviewed the results.
