"""Independent check of Erdos #779 for every n covered by OEIS A005235.

Erdos #779 (Deaconescu): for n > 1 and P = p_1 * ... * p_n, is there a prime p
with p_n < p < P such that P + p is prime?

For each n in the OEIS b-file we take m = a(n) (Fortunate number) and check:
  1. m is prime (deterministic: m < 2^64, so BPSW is exact),
  2. p_n < m < P,
  3. P + m passes a BPSW probable-prime test (strong base-2 + strong Lucas).
If all hold, m is a witness for #779 at n (with P + m a BPSW-PRP).

Minimality of a(n) is NOT needed for #779 and is not re-checked here.

Resumable: values of n already marked ok in the output file are skipped.

Usage: python verify_oeis.py data/b005235.txt results/verify_oeis.jsonl [workers]
"""
import json
import sys
import time
from multiprocessing import Pool

import gmpy2


def nth_primes(count):
    ps, q = [], 2
    while len(ps) < count:
        ps.append(q)
        q = int(gmpy2.next_prime(q))
    return ps


def check(args):
    n, m, pn = args
    t = time.time()
    P = gmpy2.primorial(pn)  # product of primes <= p_n
    m_prime = m < 2**64 and bool(gmpy2.is_bpsw_prp(m))
    in_range = pn < m < P
    big_prp = bool(gmpy2.is_bpsw_prp(P + m))
    return {
        "n": n, "p_n": pn, "witness": m,
        "witness_prime": m_prime, "in_range": in_range,
        "P_plus_witness_bpsw_prp": big_prp,
        "digits_P": len(str(P)) if n <= 50 else int(gmpy2.num_digits(P)),
        "ok": m_prime and in_range and big_prp,
        "secs": round(time.time() - t, 3),
    }


def main():
    bfile, out = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    rows = []
    with open(bfile) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            n, a = map(int, line.split())
            rows.append((n, a))
    primes = nth_primes(max(n for n, _ in rows))
    done = set()
    try:
        with open(out) as f:
            for line in f:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:  # line cut off by an interrupted run
                    continue
                if r["ok"]:
                    done.add(r["n"])
    except FileNotFoundError:
        pass
    jobs = [(n, a, primes[n - 1]) for n, a in rows if n >= 2 and n not in done]
    # Largest first so the long jobs start early.
    jobs.sort(key=lambda j: -j[0])
    bad = 0
    with Pool(workers) as pool, open(out, "a") as fo:
        for r in pool.imap_unordered(check, jobs):
            fo.write(json.dumps(r) + "\n")
            fo.flush()
            if not r["ok"]:
                bad += 1
                print("FAIL", r, flush=True)
    print(f"checked {len(jobs)} new values of n (skipped {len(done)} already ok), failures: {bad}")


if __name__ == "__main__":
    main()
