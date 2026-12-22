# Erdős Problem #779 — verified range, proofs for small n, and new values

**Author:** PedroFR91 (with Claude Opus 5.5 as research assistant; see "Who did what").
**Status claimed:** partial result (computational). This does **not** settle #779.
**Review:** PARTIAL, erdosproblemaday.com, 2026-12-22 — https://erdosproblemaday.com/submission/hppg6d

## Check the proofs in one command

```
python verify_certs.py
```

For every `certs/n<N>.primo` this checks that the certified number is exactly p_N# + a(N) with
a(N) prime and p_N < a(N) < p_N#, and then validates the ECPP chain twice: with an independent
~60-line Python/gmpy2 verifier (no PARI) and with PARI/GP `primecertisvalid` after converting the
certificate back to PARI's format. Use `--pari` or `--python` for one check only. It prints the
range of n proved and writes `results/verify_certs.jsonl`. Requirements: Python 3 + gmpy2, and `gp`
on the PATH for the PARI check. Tampered certificates (altered T, J or W, or a certificate filed
under the wrong n) are rejected by both checks.

## The problem

Let n > 1 and P = p_1 p_2 ⋯ p_n. Deaconescu asked whether there is always a prime p with
p_n < p < P such that P + p is prime. Erdős expected the least such p to be ≤ n^{O(1)}.
(erdosproblems.com/779; Lean statement `erdos_779` in google-deepmind/formal-conjectures.)

## Observation (known ingredients, stated for #779)

Let a(n) be the Fortunate number (OEIS A005235): the least m > 1 with P + m prime.
Every 1 < m ≤ p_n shares a prime factor with P, so a(n) > p_n, and if a(n) < p_{n+1}² then all
prime factors of a(n) exceed p_n and a(n) is prime. Hence **Fortune's conjecture (a(n) is always prime)
implies #779**, with p = a(n). #779 is weaker: it asks for some prime p, not for the least m.

## Results

All numbers below are reproducible from the scripts in this folder; the current figures are in
[`results/SUMMARY.md`](results/SUMMARY.md).

1. **Proved for 2 ≤ n ≤ N_proved** (**N_proved = 576**; certificate generation stopped there, at ~40 min per n).
   For each n we give p = a(n), check that p is prime and p_n < p < P, and give an
   **ECPP primality certificate** of P + p (PARI/GP 2.19.1 `primecert`, validated with
   `primecertisvalid`, exported in Primo format to `certs/n<N>.primo`). Largest certified
   number: 1793 digits. Script: `ecpp_certify.py`. All 575 certificates re-validated with
   `verify_certs.py` (see above).

2. **Independent re-check for 2 ≤ n ≤ 5300 (probable primes).** For each n, a(n) from the OEIS b-file is
   prime (exact), p_n < a(n) < P, and P + a(n) is a Fermat probable prime to bases 3 and 5
   (OpenPFGW 4.1.9; exact for n < 15). All 5299 values pass. Script: `verify_oeis_pfgw.py`,
   data: `results/verify_oeis_pfgw.jsonl`.
   ⇒ #779 holds for every 2 ≤ n ≤ 5300, with P + p only a *probable* prime (Fermat, bases 3 and 5) for n > N_proved.

3. **New values n > 5300 (probable primes)**, not in OEIS A005235 as of its Oct 2026 b-file.
   For each n we find the **least prime witness** w(n): every prime p_n < p < w(n) has P + p proved
   composite (a factor ≤ 3·10⁶ from a sieve, or a failed Fermat test), and P + w(n) is a Fermat PRP
   to bases 3 and 5. Since w(n) < p_{n+1}², w(n) = a(n) as well. Table in `results/SUMMARY.md`
   (46 values as of 2026-12-22, contiguous 5301 ≤ n ≤ 5329; the search continues). Script: `search.py`.

4. **Size of the witness (polynomial-bound variant), numerically.** For all n with data
   (2 ≤ n ≤ 5300 and the new values): max w(n)/p_n = 7.150 (n = 1051), and w(n) ≤ n² for all
   n ≥ 3. So Erdős's n^{O(1)} expectation holds with exponent 2 in this range.

5. **Heuristic remark (not a theorem).** P + p is coprime to all primes ≤ p_n, so by Mertens its
   "probability" of being prime is ≈ e^γ ln p_n / ln P ≈ e^γ ln p_n / p_n. With ≈ (x−1)p_n/ln p_n
   primes in (p_n, x p_n], this predicts w(n)/p_n − 1 ≈ Exp(rate e^γ):
   mean 1 + e^{−γ} ≈ 1.5615 and median 1 + e^{−γ} ln 2 ≈ 1.3892. Observed for 1000 ≤ n ≤ 5300:
   mean 1.5795, median 1.3950. The model suggests w(n)/p_n is unbounded but grows like ln n,
   i.e. w(n) ≈ p_n ln n = O(n log² n). It also gives lim Σw/Σp_n = 1 + e^{−γ}, which differs from the
   values π/2 and 3/2 conjectured in OEIS A005235. We did not find this model in MathWorld or the
   JIS 2022 paper on A005235, but we have not done a full literature search and claim no priority.

## What is proved and what is not

- Proved: #779 for 2 ≤ n ≤ N_proved (certificates included).
- Probable only: P + p prime for N_proved < n ≤ 5300 and for the new n > 5300 (Fermat PRP, two bases).
- Proved, for the new values: minimality of w(n) among primes (all smaller candidates proved composite).
- Not attempted: any general proof of #779.

## Who did what

- Claude Opus 5.5 (Anthropic), in Claude Code: literature/data search, all code, running the
  computations, the heuristic model and this write-up.
- PedroFR91: chose the problem, provided the machine, approved the setup, reviewed the results.
- Checks done: the search script reproduces OEIS a(n) at n = 100, 500, 1000, 1500;
  the verifier rejects a deliberately wrong a(1000); ECPP certificates validated by PARI.

## Reproduce

Python 3.13 + gmpy2, OpenPFGW 4.1.9, PARI/GP 2.19.1.
```
python verify_oeis_pfgw.py data/b005235.txt results/verify_oeis_pfgw.jsonl 7
python search.py 5301 5600 results/search.jsonl 6
python ecpp_certify.py 2 700 1 data/b005235.txt results/ecpp.jsonl
python summarize.py
python verify_certs.py
```
