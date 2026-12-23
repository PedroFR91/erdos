"""Exhaustive soundness check of tables.bin.

For every sieve modulus m: rebuild the covered classes from the family entries with M | lcm(24,m),
check they are exactly the classes tables.bin marks as covered, and evaluate every entry that is
used at a large n in its class with families.solution (exact check of 4xyz = n(xy+yz+zx),
x,y,z distinct, all integrality conditions asserted).  Since each entry is an algebraic identity
valid on its whole class (see families.py), this proves every class removed by the sieve.
The base residues are checked the same way for the modulus G (entries with M | G)."""
import sys, random, time
import numpy as np
from math import lcm
from tables import load
from filters import entries_dividing, NMIN_DIRECT
from families import solution

random.seed(7)
G, R, mods, allow, NBIT = load()

def check_modulus(m, allowed):
    Q = lcm(24, m)
    s = np.arange(m, dtype=np.int64)
    ns = np.full(m, -1, dtype=np.int64)
    for k in range(Q // m):
        v = s + m * k; ok = (v % 24 == 1) & (ns < 0); ns[ok] = v[ok]
    covered = ns < 0                    # vacuous classes (incompatible with 1 mod 24)
    used = 0
    for fam, params, c, M, nmin, exc in entries_dividing(Q):
        if nmin > NMIN_DIRECT or (isinstance(exc, int) and exc % M == c):
            continue
        hit = (ns >= 0) & (ns % M == c) & ~covered
        if hit.any():
            covered |= hit; used += 1
            n = c + M * random.randint(10**12, 10**15)
            if fam == '14a' and n % 2 == 0: n += M
            solution(fam, params, n)
    assert np.array_equal(covered, ~allowed), m
    return used

t = time.time(); tot = 0
for i, (m, a) in enumerate(zip(mods, allow)):
    tot += check_modulus(m, a)
    if i % 250 == 0: print(i, m, tot, f'{time.time()-t:.0f}s', flush=True)
print(f'all {len(mods)} sieve tables verified ({tot} entries evaluated)')

# base residues: rebuild them step by step (G_k = 24*5*...*q) and evaluate one representative
# solution for every (M, c) entry that removes a class; compare with tables.bin.
def entries_by_class(Q):
    d = {}
    for fam, params, c, M, nmin, exc in entries_dividing(Q):
        if nmin > NMIN_DIRECT or (isinstance(exc, int) and exc % M == c):
            continue
        d.setdefault(M, {}).setdefault(c, (fam, params))
    return d

Gk = 24; Rk = np.array([1], dtype=np.int64); used = 0
for q in (5, 7, 11, 13, 17, 19, 23):
    G2 = Gk * q
    cand = (Rk[None, :] + Gk * np.arange(q, dtype=np.int64)[:, None]).ravel()
    keep = np.ones(len(cand), bool)
    for M, cs in entries_by_class(G2).items():
        res = cand % M
        hit = np.isin(res, np.fromiter(cs, dtype=np.int64)) & keep
        for c in np.unique(res[hit]).tolist():
            fam, params = cs[c]
            n = int(cand[hit & (res == c)][0]) + G2 * random.randint(10**6, 10**9)
            if fam == '14a' and n % 2 == 0: n += G2
            solution(fam, params, n); used += 1
        keep &= ~hit
    Rk = np.sort(cand[keep]); Gk = G2
    print(Gk, len(Rk), used, f'{time.time()-t:.0f}s', flush=True)
assert Gk == G and np.array_equal(Rk, np.sort(R))
print(f'base residues verified: {len(R)} classes left mod G, {used} entries evaluated, {time.time()-t:.0f}s')
