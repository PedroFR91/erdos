"""Search for the least prime witness of Erdos #779 for a range of n.

For each n: P = p_n#. Scan primes p > p_n in increasing order; the first p with P + p a
probable prime is the least prime witness w(n).

Rigour of each step:
  * a candidate removed by the sieve has P + p divisible by a prime q in (p_n, SIEVE_LIMIT]
    with q < P + p, so P + p is proved composite;
  * a candidate whose Fermat test fails is proved composite;
  * the witness itself is only a probable prime (Fermat base 3 and base 5 via PFGW).
So "no smaller prime works" is rigorous; "P + w(n) is prime" is PRP.

Also: any m > 1 coprime to P has all prime factors > p_n, so if w(n) < p_{n+1}^2 then every
composite m < w(n) shares a factor with P, hence w(n) equals the Fortunate number a(n)
(OEIS A005235), up to the PRP caveat. The flag `equals_fortunate` records this check.

Resumable. Usage: python search.py N_START N_END results/search.jsonl [workers]
"""
import json
import sys
import time
from multiprocessing import Pool

import gmpy2

from pfgw_util import prp

SIEVE_LIMIT = 3_000_000
WINDOW = 4  # scan p in (p_n, WINDOW * p_n] first; grow the window if needed


def primes_upto(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return [i for i in range(limit + 1) if sieve[i]]


SMALL_PRIMES = None


def init():
    global SMALL_PRIMES
    SMALL_PRIMES = primes_upto(SIEVE_LIMIT)


def search(job):
    n, pn, pn1 = job
    t0 = time.time()
    P = gmpy2.primorial(pn)
    lo, hi = pn, WINDOW * pn
    tested = sieved = 0
    while True:
        cands = [p for p in SMALL_PRIMES if lo < p <= hi] if hi <= SIEVE_LIMIT else None
        if cands is None:
            raise RuntimeError(f"n={n}: window beyond sieve limit")
        excluded = set()
        for q in SMALL_PRIMES:
            if q <= pn:
                continue
            t = (-int(P % q)) % q
            # values p in (lo, hi] with p ≡ t (mod q); p == q itself would mean q | P + q, i.e. q | P: impossible
            start = t if t > lo else t + ((lo - t) // q + 1) * q
            for v in range(start, hi + 1, q):
                excluded.add(v)
        for p in cands:
            if p in excluded:
                sieved += 1
                continue
            tested += 1
            if prp(f"{pn}#+{p}", 3):
                ok5 = prp(f"{pn}#+{p}", 5)
                return {"n": n, "p_n": pn, "witness": p, "prp_base3": True, "prp_base5": ok5,
                        "ratio_w_over_pn": round(p / pn, 4),
                        "equals_fortunate": p < pn1 * pn1,
                        "pfgw_tests": tested, "sieved": sieved,
                        "digits_P": int(gmpy2.num_digits(P)), "secs": round(time.time() - t0, 1)}
        lo, hi = hi, 2 * hi


def main():
    n0, n1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    primes, q = [], 2
    while len(primes) < n1 + 1:
        primes.append(q)
        q = int(gmpy2.next_prime(q))
    done = set()
    try:
        for line in open(out):
            try:
                done.add(json.loads(line)["n"])
            except json.JSONDecodeError:
                continue
    except FileNotFoundError:
        pass
    jobs = [(n, primes[n - 1], primes[n]) for n in range(n0, n1 + 1) if n not in done]
    with Pool(workers, initializer=init) as pool, open(out, "a") as fo:
        for r in pool.imap_unordered(search, jobs):
            fo.write(json.dumps(r) + "\n")
            fo.flush()
            print(f"n={r['n']} witness={r['witness']} base5={r['prp_base5']} "
                  f"tests={r['pfgw_tests']} {r['secs']}s", flush=True)


if __name__ == "__main__":
    main()
