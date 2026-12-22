# Erdős #779 — Deaconescu's primorial question

**Statement.** Let n > 1 and P = p_1 p_2 ⋯ p_n (the product of the first n primes).
Is there always a prime p with p_n < p < P such that P + p is prime?
Erdős expected the least such p to be at most n^{O(1)}.

Sources: erdosproblems.com/779; Lean statement in google-deepmind/formal-conjectures
(`FormalConjectures/ErdosProblems/779.lean`, `erdos_779` and `erdos_779.variants.polynomial_bound`).
Community database (teorth/erdosproblems, 2026-12-20): status `falsifiable`, no prize,
5 forum posts, OEIS link A005235.

## Prior work found (2026-12-21)

- **OEIS A005235 (Fortunate numbers).** a(n) = least m > 1 with p_n# + m prime.
  Every m with 1 < m ≤ p_n shares a factor with P, so a(n) > p_n. If a(n) < p_{n+1}^2,
  then a(n) is prime (all its prime factors exceed p_n).
- **Fortune's conjecture** (a(n) is always prime) **implies #779**: if a(n) is prime, then
  p = a(n) is a witness. (a(n) < P holds in all the data; in general it follows from Nagura (1952):
  there is a prime in (x, 6x/5) for x ≥ 25, applied with x = P + 1 — TO CHECK before citing.) #779 is *weaker*: it needs some prime p, not
  necessarily the least m.
- The A005235 b-file covers n = 1..5300 (T. D. Noe ≤ 2000, P. Cami ≤ 3000, S. Batalov ≤ 4600,
  M. Pickl ≤ 5300, Oct 2026), all terms prime. These are probable-prime computations.
  ⇒ #779 has numerical evidence for 2 ≤ n ≤ 5300.
- Golomb (1981): strong Cramér ⇒ Fortune for n > 1618 (hence ⇒ #779 for those n).
- Conjectures in A005235 (Cami 2017): a(n)/p_n < 8 for all n. That would give least witness
  < 8 p_n = O(n log n), far below n^{O(1)}.
- Nothing found on arXiv for "Deaconescu primorial" or "Erdos problem 779"; no #779 entries in
  the erdosproblemaday.com /submissions listing (2026-12-21).

## Plan

1. **Independent re-check of n ≤ 5300** (`verify_oeis.py`): for each n, a(n) is prime,
   p_n < a(n) < P, and P + a(n) is a BPSW probable prime. Result → `results/verify_oeis.jsonl`.
2. **Rigorous range**: primality certificates (ECPP, PARI/GP `primecert`) for P + p, for small n.
   Turns "probable" into "proved" for 2 ≤ n ≤ N₀.
3. **New range** n > 5300: search for the least prime witness (which also gives a(n) as long as
   a(n) < p_{n+1}^2). Expensive: about 2,800 tests of 22,000-digit numbers per n.
4. **Polynomial-bound variant**: statistics of (least witness)/p_n and log(witness)/log n.

## Timings (this PC, gmpy2 2.3.2, 16 threads)

| n | digits of P | strong PRP base 2 | full BPSW (prime input) |
|---|---|---|---|
| 1000 | 3,393 | 0.16 s | — |
| 3000 | 11,829 | 3.7 s | — |
| 5300 | 22,385 | 16.5 s | 115 s |

## Size of the witness (polynomial-bound variant) — from A005235, n ≤ 5300

- max a(n)/p_n = 7.150 (n = 1051). Mean over n ≥ 1000: 1.579; median 1.393.
- a(n) ≤ n² for every 3 ≤ n ≤ 5300 (n = 2: a = 5 > 4). For n ≥ 100, max log a(n)/log n = 1.588.
- a(n) < p_{n+1}² for all n < 5300, so a(n) is automatically prime there.

**Heuristic model (Cramér-type).** P + p is coprime to every prime ≤ p_n, so its chance of
being prime is about ∏_{q ≤ p_n} (1 − 1/q)^{-1} / ln P ≈ e^γ ln p_n / p_n (Mertens; ln P = θ(p_n) ≈ p_n).
There are about (x − 1) p_n / ln p_n primes in (p_n, x p_n], so the expected number of
witnesses there is ≈ e^γ (x − 1). Model: a(n)/p_n − 1 ≈ Exp(rate e^γ ≈ 1.781).
Predictions vs data (n ≥ 1000): mean 1 + e^{-γ} = 1.561 (data 1.579);
median 1 + ln 2 · e^{-γ} = 1.389 (data 1.393). The model predicts a(n)/p_n is unbounded but
grows only like ln n / e^γ, i.e. least witness ≈ p_n ln n = O(n log² n): consistent with Erdős's
n^{O(1)} and against Cami's conjectured bound a(n)/p_n < 8 holding forever.
Compare the OEIS conjectures for lim Σa(n)/Σp_n: π/2 ≈ 1.5708 (Cami 2017) and 3/2 (Rocchelli 2022).
The model gives 1 + e^{-γ} ≈ 1.5615, which differs from both.
Literature check (2026-12-21): neither MathWorld "Fortunate Prime" nor the abstract of
Čejchan–Křížek–Somer (JIS 2022) gives a distribution/heuristic for a(n). Not checked: the JIS PDF body,
Golomb 1981. Present it as a heuristic remark, not as a theorem or a claimed first.

## Log

- 2026-12-21: problem chosen; prior work collected.
- 2026-12-21: gmpy2 too slow under load (316 s/test at n≈5300); switched to PFGW 4.1.9 (2.6–3.6 s idle).
- 2026-12-21: `verify_oeis_pfgw.py` finished: **all 5299 values 2 ≤ n ≤ 5300 OK** (witness a(n) prime,
  p_n < a(n) < P, P + a(n) Fermat PRP base 3 and base 5; n < 15 exact). File: results/verify_oeis_pfgw.jsonl.
- 2026-12-21: started overnight (BelowNormal priority): `search.py 5301 5600` (6 workers) and
  `ecpp_certify.py` for n = 2..700 (two processes, even/odd n → results/ecpp.jsonl, results/ecpp_odd.jsonl).
- 2026-12-21 15:52: jobs killed by a session restart; relaunched detached via `start_jobs.ps1` (WMI).
- 2026-12-22: submission hppg6d reviewed **PARTIAL** (they re-checked n = 30, 60, 100 themselves).
  Asked for a one-command certificate check → `verify_certs.py` (PARI `primecertisvalid` after converting
  Primo → PARI, plus an independent Python ECPP-chain verifier with `--independent`). Tamper tests pass.
- 2026-12-22: ECPP stopped at n = 576 (~40 min per n). All 575 certificates valid ⇒ #779 proved for 2 ≤ n ≤ 576.
  Search: 46 new values, contiguous 5301 ≤ n ≤ 5329.
- 2026-12-22 (night): PC rebooted at 21:47 and killed the search (results up to then were saved;
  in-flight n restart from scratch). Relaunched with 10 workers (ECPP no longer competes).
  Search: 59 new values, contiguous 5301 ≤ n ≤ 5351, all PRP to bases 3 and 5, all < p_{n+1}^2.
  Largest witness so far: a(5339) = 195751 (9007 PFGW tests, 11.6 h).
