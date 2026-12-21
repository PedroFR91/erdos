"""Build results/SUMMARY.md from the result files (re-run any time; it only reads files)."""
import json
import math
import os
import statistics
from datetime import datetime, timezone

import gmpy2

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
EG = 0.5772156649015329  # Euler–Mascheroni


def load(name):
    path = os.path.join(R, name)
    if not os.path.exists(path):
        return []
    out = []
    for line in open(path):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def contiguous_from(ns, start):
    s, m = set(ns), start - 1
    while m + 1 in s:
        m += 1
    return m


def main():
    ver = load("verify_oeis_pfgw.jsonl")
    ver_ok = [r["n"] for r in ver if r["ok"]]
    ecpp = load("ecpp.jsonl") + load("ecpp_odd.jsonl")
    ecpp_ok = [r["n"] for r in ecpp if r["witness_ok"] and r["cert_valid"]]
    ecpp_bad = [r["n"] for r in ecpp if not (r["witness_ok"] and r["cert_valid"])]
    srch = sorted(load("search.jsonl"), key=lambda r: r["n"])

    # witness table: OEIS-verified n<=5300 plus new values
    w = {r["n"]: r["witness"] for r in ver if r["ok"]}
    w.update({r["n"]: r["witness"] for r in srch if r["prp_base3"] and r["prp_base5"]})
    maxn = max(w)
    primes, q = [], 2
    while len(primes) < maxn:
        primes.append(q)
        q = int(gmpy2.next_prime(q))
    ratio = {n: w[n] / primes[n - 1] for n in w}
    big = [ratio[n] for n in w if n >= 1000]
    worst = max(ratio, key=ratio.get)
    over_n2 = [n for n in w if n >= 3 and w[n] > n * n]

    L = []
    L.append("# Erdős #779 — results summary\n")
    L.append(f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC by `summarize.py`.\n")
    L.append("## 1. Proved (ECPP certificates)\n")
    c = contiguous_from(ecpp_ok, 2)
    L.append(f"- #779 is **proved for every 2 ≤ n ≤ {c}**: for each n, P + p is certified prime by an "
             f"ECPP certificate (PARI/GP 2.19.1 `primecert`, checked with `primecertisvalid`), with p = a(n) "
             f"prime and p_n < p < P. Certificates: `certs/n<N>.primo` (Primo format).")
    L.append(f"- Certified values in total: {len(ecpp_ok)}; failures: {ecpp_bad or 'none'}; "
             f"largest certified number: {max((r['digits'] for r in ecpp), default=0)} digits.\n")
    L.append("## 2. Independent re-check of OEIS A005235, n ≤ 5300 (probable primes)\n")
    L.append(f"- {len(ver_ok)} of {len(ver)} values OK; contiguous range 2 ≤ n ≤ {contiguous_from(ver_ok, 2)}.")
    L.append("- Check: a(n) prime (exact), p_n < a(n) < P, P + a(n) Fermat PRP to bases 3 and 5 "
             "(OpenPFGW 4.1.9); n < 15 exact.\n")
    L.append("## 3. New values beyond OEIS (n > 5300, probable primes)\n")
    L.append("Least prime witness w(n) (all smaller primes p > p_n give P + p proved composite: "
             "small factor or failed Fermat test). Since w(n) < p_{n+1}², w(n) is also the Fortunate number a(n).\n")
    L.append("| n | p_n | w(n) | w(n)/p_n | PRP bases | CPU time |")
    L.append("|---|---|---|---|---|---|")
    for r in srch:
        bases = "3, 5" if r["prp_base5"] else "3 only"
        L.append(f"| {r['n']} | {r['p_n']} | {r['witness']} | {r['ratio_w_over_pn']:.3f} | {bases} | "
                 f"{r['secs'] / 3600:.1f} h |")
    done = [r["n"] for r in srch]
    if done:
        L.append(f"\nCovered so far: {len(done)} values; contiguous 5301 ≤ n ≤ {contiguous_from(done, 5301)}.\n")
    L.append("## 4. Size of the witness (polynomial-bound variant)\n")
    L.append(f"Over all {len(w)} values 2 ≤ n ≤ {maxn} with a witness above:")
    L.append(f"- max w(n)/p_n = {ratio[worst]:.3f} at n = {worst};")
    L.append(f"- w(n) ≤ n² for every 3 ≤ n ≤ {maxn} in the table" + (f" except {over_n2}" if over_n2 else "") + ";")
    L.append(f"- for n ≥ 1000: mean w(n)/p_n = {statistics.mean(big):.4f}, median {statistics.median(big):.4f}.")
    L.append(f"- Heuristic model (see RESEARCH.md): w(n)/p_n − 1 ≈ Exp(rate e^γ). Predicts mean "
             f"{1 + math.exp(-EG):.4f}, median {1 + math.log(2) * math.exp(-EG):.4f}.")
    open(os.path.join(R, "SUMMARY.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
