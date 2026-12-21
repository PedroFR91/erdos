# Erdős #779 — results summary

Generated 2026-12-21 22:48 UTC by `summarize.py`.

## 1. Proved (ECPP certificates)

- #779 is **proved for every 2 ≤ n ≤ 488**: for each n, P + p is certified prime by an ECPP certificate (PARI/GP 2.19.1 `primecert`, checked with `primecertisvalid`), with p = a(n) prime and p_n < p < P. Certificates: `certs/n<N>.primo` (Primo format).
- Certified values in total: 487; failures: none; largest certified number: 1478 digits.

## 2. Independent re-check of OEIS A005235, n ≤ 5300 (probable primes)

- 5299 of 5299 values OK; contiguous range 2 ≤ n ≤ 5300.
- Check: a(n) prime (exact), p_n < a(n) < P, P + a(n) Fermat PRP to bases 3 and 5 (OpenPFGW 4.1.9); n < 15 exact.

## 3. New values beyond OEIS (n > 5300, probable primes)

Least prime witness w(n) (all smaller primes p > p_n give P + p proved composite: small factor or failed Fermat test). Since w(n) < p_{n+1}², w(n) is also the Fortunate number a(n).

| n | p_n | w(n) | w(n)/p_n | PRP bases | CPU time |
|---|---|---|---|---|---|
| 5301 | 51817 | 82963 | 1.601 | 3, 5 | 2.4 h |
| 5302 | 51827 | 139661 | 2.695 | 3, 5 | 6.2 h |
| 5303 | 51829 | 59753 | 1.153 | 3, 5 | 0.7 h |
| 5304 | 51839 | 56737 | 1.095 | 3, 5 | 0.4 h |
| 5305 | 51853 | 90227 | 1.740 | 3, 5 | 2.9 h |
| 5306 | 51859 | 106627 | 2.056 | 3, 5 | 4.1 h |
| 5307 | 51869 | 119851 | 2.311 | 3, 5 | 4.9 h |
| 5308 | 51871 | 89519 | 1.726 | 3, 5 | 2.9 h |
| 5309 | 51893 | 92377 | 1.780 | 3, 5 | 2.9 h |
| 5310 | 51899 | 97327 | 1.875 | 3, 5 | 3.2 h |
| 5311 | 51907 | 86029 | 1.657 | 3, 5 | 2.5 h |
| 5312 | 51913 | 79669 | 1.535 | 3, 5 | 2.0 h |
| 5313 | 51929 | 67213 | 1.294 | 3, 5 | 1.1 h |
| 5314 | 51941 | 56767 | 1.093 | 3, 5 | 0.3 h |
| 5315 | 51949 | 84751 | 1.631 | 3, 5 | 2.3 h |
| 5320 | 52009 | 73609 | 1.415 | 3, 5 | 1.5 h |

Covered so far: 16 values; contiguous 5301 ≤ n ≤ 5315.

## 4. Size of the witness (polynomial-bound variant)

Over all 5315 values 2 ≤ n ≤ 5320 with a witness above:
- max w(n)/p_n = 7.150 at n = 1051;
- w(n) ≤ n² for every 3 ≤ n ≤ 5320 in the table;
- for n ≥ 1000: mean w(n)/p_n = 1.5795, median 1.3950.
- Heuristic model (see RESEARCH.md): w(n)/p_n − 1 ≈ Exp(rate e^γ). Predicts mean 1.5615, median 1.3892.
