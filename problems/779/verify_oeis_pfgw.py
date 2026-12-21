"""Independent check of Erdos #779 for every n in OEIS A005235, using PFGW.

For each n >= 2 with m = a(n) from the b-file, checks:
  1. m is prime (exact: m < 2^64 and gmpy2 BPSW is deterministic there),
  2. p_n < m < P = p_n#   (P has thousands of digits; m < 10^6, so this is immediate for n >= 8;
     checked exactly for small n),
  3. P + m is a Fermat probable prime to base 3 AND to base 5 (two independent PFGW runs).
Small cases (P + m < 2^64) are checked exactly with gmpy2.

Resumable: n already marked ok in the output are skipped.
Usage: python verify_oeis_pfgw.py data/b005235.txt results/verify_oeis_pfgw.jsonl [workers]
"""
import json
import sys
import time
from multiprocessing import Pool

import gmpy2

from pfgw_util import prp


def check(job):
    n, m, pn = job
    t = time.time()
    m_prime = m < 2**64 and bool(gmpy2.is_bpsw_prp(m))
    if n < 15:
        P = gmpy2.primorial(pn)
        in_range = pn < m < P
        N = P + m
        exact = N < 2**64
        b3 = b5 = bool(gmpy2.is_bpsw_prp(N))
    else:
        in_range = pn < m  # m < 10^6 < P
        exact = False
        b3 = prp(f"{pn}#+{m}", 3)
        b5 = prp(f"{pn}#+{m}", 5) if b3 else False
    return {"n": n, "p_n": pn, "witness": m, "witness_prime": m_prime, "in_range": in_range,
            "prp_base3": b3, "prp_base5": b5, "exact_small_case": exact,
            "ok": m_prime and in_range and b3 and b5, "secs": round(time.time() - t, 2)}


def main():
    bfile, out = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 7
    rows = []
    for line in open(bfile):
        line = line.strip()
        if line and not line.startswith("#"):
            n, a = map(int, line.split())
            rows.append((n, a))
    primes, q = [], 2
    while len(primes) < max(n for n, _ in rows):
        primes.append(q)
        q = int(gmpy2.next_prime(q))
    done = set()
    try:
        for line in open(out):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r["ok"]:
                done.add(r["n"])
    except FileNotFoundError:
        pass
    jobs = sorted(((n, a, primes[n - 1]) for n, a in rows if n >= 2 and n not in done),
                  key=lambda j: -j[0])
    bad = 0
    with Pool(workers) as pool, open(out, "a") as fo:
        for r in pool.imap_unordered(check, jobs):
            fo.write(json.dumps(r) + "\n")
            fo.flush()
            if not r["ok"]:
                bad += 1
                print("FAIL", r, flush=True)
    print(f"checked {len(jobs)} new n (skipped {len(done)} already ok); failures: {bad}")


if __name__ == "__main__":
    main()
