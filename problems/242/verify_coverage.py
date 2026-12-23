"""End-to-end soundness check of the tables: for random n ≡ 1 (mod 24) up to 10^18, find the
covering class the sieve would use and build the explicit decomposition 4/n = 1/x+1/y+1/z from
families.py, checking it with exact integer arithmetic (families.solution asserts it)."""
import sys, random
from math import lcm, isqrt
from functools import lru_cache
from tables import load
from filters import entries_dividing, NMIN_DIRECT
from families import solution

G, R, mods, allow, NBIT = load()
Rset = set(R.tolist())

@lru_cache(maxsize=None)
def ents(Q):
    out = []
    for fam, params, c, M, nmin, exc in entries_dividing(Q):
        if nmin > NMIN_DIRECT or (isinstance(exc, int) and exc % M == c):
            continue
        out.append((fam, params, c, M))
    return out

def explain(n, Q):
    for fam, params, c, M in ents(Q):
        if n % M == c and not (fam == '14a' and n % 2 == 0):
            return fam, params, M, solution(fam, params, n)
    return None

random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
mode = sys.argv[3] if len(sys.argv) > 3 else 'any'
stats = {}
for _ in range(N):
    if mode == 'base':
        n = random.choice(R.tolist()) + G * random.randint(1, 10**18 // G)
    else:
        n = 24 * random.randint(10**8 // 24, 10**18 // 24) + 1
    if n % G not in Rset:
        e = explain(n, G)
        assert e, ('base residue claimed covered but no entry', n)
        key = 'base'
    else:
        key = None
        for m, a in zip(mods, allow):
            if not a[n % m]:
                e = explain(n, lcm(24, m))
                assert e, ('modulus', m, 'claims covered but no entry for', n)
                key = 'sieve'
                break
        if key is None:
            key = 'square' if isqrt(n) ** 2 == n else 'survivor'
    stats[key] = stats.get(key, 0) + 1
print(stats)
