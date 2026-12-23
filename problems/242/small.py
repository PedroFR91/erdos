"""Erdős #242 for 2 < n < 10^8, directly.  Every n > 2 has an odd prime factor or is 2^k with
k >= 2, and solutions scale, so it suffices to treat 4 and the odd primes.  Primes that are not
≡ 1 (mod 24) are covered by the three identities in identities() (checked here for every such
prime anyway); primes ≡ 1 (mod 24) get an explicit decomposition from direct.py."""
import sys, time
from multiprocessing import Pool
from sympy import primerange
from direct import decompose, check

LIMIT = 10**8

def identity(p):
    if p == 3:
        return (1, 4, 12)
    if p % 4 == 3:               # 4/(4t-1) = 1/(t+1) + 1/(t(t+1)) + 1/(t n)
        t = (p + 1) // 4; return (t + 1, t * (t + 1), t * p)
    if p % 3 == 2:               # 4/(3t-1) = 1/t + 1/n + 1/(t n)
        t = (p + 1) // 3; return (t, p, t * p)
    if p % 8 == 5:               # 4/(8t-3) = 1/(2t) + 1/(t n) + 1/(2 t n)
        t = (p + 3) // 8; return (2 * t, t * p, 2 * t * p)
    return None

def work(rng):
    lo, hi = rng
    nid = ndir = 0
    worst = 0
    for p in primerange(max(lo, 3), hi):
        s = identity(p)
        if s:
            check(p, s); nid += 1
        else:
            assert p % 24 == 1
            s = decompose(p)
            assert s, p
            ndir += 1
    return nid, ndir

if __name__ == '__main__':
    t = time.time()
    check(4, (2, 3, 6))
    step = 10**6
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        res = pool.map(work, [(a, a + step) for a in range(0, LIMIT, step)])
    nid = sum(r[0] for r in res); ndir = sum(r[1] for r in res)
    msg = (f'2 < n < {LIMIT}: n=4 and all {nid + ndir} odd primes verified '
           f'({nid} by identities, {ndir} primes = 1 mod 24 by explicit decomposition) '
           f'in {time.time() - t:.0f}s')
    print(msg)
    open('results/small.txt', 'w', encoding='utf-8').write(msg + '\n')
