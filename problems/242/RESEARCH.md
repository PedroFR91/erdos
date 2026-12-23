# Erdős #242 — Erdős–Straus: 4/n = 1/x + 1/y + 1/z

**Statement (formal-conjectures):** for every n > 2 there are integers 1 ≤ x < y < z with
4/n = 1/x + 1/y + 1/z.  Status: open.  No submissions on MathMining as of 2026-12-22.

## Prior computation
- Swett (1999): verified n ≤ 10^14.
- Salez (2014, arXiv:1406.6307): n ≤ 10^17 with 7 families of "modular equations" and a sieve
  over residues mod G = 24·5·7·11·13·17·19·23; 16 h on a 2010 laptop.
- Mihnea & Dumitru (2025, arXiv:2509.00128): claim n ≤ 10^18 with 140,000 filters.  Their §2.2
  disposes of the sieve survivors by saying "none of them were prime"; no survivor list, count
  or primality method is given (criticised in the Pith review).  So the 10^18 bound has not been
  independently and reproducibly verified.

## Our approach (independent code, certificates for everything)
1. **Reduction.** Solutions scale (4/(kn) from 4/n), so it suffices to treat n = 4 and odd
   primes.  Identities with distinct denominators:
   - p ≡ 3 (mod 4), p = 4t−1: 4/p = 1/(t+1) + 1/(t(t+1)) + 1/(tp)  (p = 3: 1/1 + 1/4 + 1/12)
   - p ≡ 2 (mod 3), p = 3t−1: 4/p = 1/t + 1/p + 1/(tp)
   - p ≡ 5 (mod 8), p = 8t−3: 4/p = 1/(2t) + 1/(tp) + 1/(2tp)
   Remaining primes are ≡ 1 (mod 24).
2. **Families** (`families.py`): from Salez's Prop. 1 equations
   (I) 4ABCD = A+B+nC ⇒ 4/n = 1/(ABD) + 1/(nACD) + 1/(nBCD),
   (II) 4ABCD = n(A+B)+C ⇒ 4/n = 1/(BCD) + 1/(ACD) + 1/(nABD),
   fixing some parameters gives classes n ≡ c (mod M) that are covered.  We use five families
   (Salez's 14a, 14b, 14c, 15a, 15b); distinctness of x, y, z is proved per family for
   n ≥ nmin, and entries whose single degenerate value lies in their class are dropped.
3. **Base residues.** Classes n ≡ 1 (mod 24) modulo G = 892,371,480 not covered by entries with
   M | G: 152,398 (Salez, with 7 families: 147,348).
4. **Sieve** (`sieve.c`, MSVC + OpenMP): n = r + kG ≤ 10^18; 40 moduli as word-parallel bit
   sieves, then up to 2,213 more (primes ≤ 20,000) checked per survivor.  Left-overs:
   perfect squares (composite), Fermat base-2 failures (proved composite), and base-2 probable
   primes, which are written out.
5. **Survivors** (`solve_survivors.py`, `direct.py`): every probable-prime survivor gets an
   explicit decomposition, checked exactly.  No primality claim is needed.
6. **Small n** (`small.py`): all odd primes < 10^8 directly (identities or explicit search),
   because family entries are only used for n ≥ 10^8.

## Checks
- `crosscheck_counts.py`: per-chunk counts of sieve.c reproduced by an independent numpy
  implementation (direct n mod m indexing, no bit patterns): 6/6 chunks identical at N = 10^13.
- `verify_coverage.py`: random n; for each one the sieve removes, the covering entry is found
  and the decomposition built and checked (5,000 base-residue samples + 3,000 general).
- `verify_tables.py`: exhaustive — every removed class of every modulus (and of G) is matched to
  an entry, and every used entry is evaluated at a large n in its class.

## Log
- 2026-12-22: picked #242 (free on MathMining).  Families + tables + sieve written and checked.
  small.py: all 5,761,454 odd primes < 10^8 verified (719,781 by explicit decomposition).
  Sieve to 10^18 launched (1270 chunks × ~19 s, 8 threads).  First chunks: ~10 base-2 PRP
  survivors per chunk, all BPSW-prime, all decomposed explicitly in milliseconds — i.e. with
  our filters the survivors are *not* all composite, which is why we certify them explicitly.
- 2026-12-23: verify_tables.py passed: all 2,253 sieve tables match the family entries exactly
  (80,531 entries evaluated), and the 152,398 base residues mod G are rebuilt step by step and
  match (514 more entries evaluated).  173 s.
- 2026-12-23: sieve to 10^18 finished (1270 chunks, 22,888 thread-chunk seconds ≈ 6.4 h wall on
  8 threads).  1.708e14 candidates; survivors: 59,473,914 squares, 19,989 Fermat-composite,
  13,151 base-2 PRP — all BPSW-prime, all decomposed (solve_survivors.py, 96 s).
  crosscheck_large.py: 3 whole residue classes at N = 10^18 re-done in numpy, exact match.
  verify_all.py --rerun=2: all checks pass, re-run chunks identical.
