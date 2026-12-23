"""Covered residue classes per modulus, built from families.py."""
from math import gcd, lcm
import numpy as np
from families import divisors, entries_with_modulus, entries_15b

def entries_dividing(Q):
    """All entries (fam, params, c, M, nmin, exc) with M | Q."""
    out = []
    for M in divisors(Q):
        for fam, params, c, nmin, exc in entries_with_modulus(M):
            out.append((fam, params, c, M, nmin, exc))
    out += entries_15b(Q)
    return out

def covered_mask(m, ents=None):
    """mask[s] = True iff every n ≡ 1 (mod 24), n ≡ s (mod m), n large, is covered by one entry
    (exceptional single values are returned separately).  Classes inconsistent with
    n ≡ 1 (mod 24) are also True (vacuous)."""
    Q = lcm(24, m)
    if ents is None:
        ents = entries_dividing(Q)
    # residue of the class (1 mod 24, s mod m) modulo Q, for each s
    s = np.arange(m, dtype=np.int64)
    ns = np.full(m, -1, dtype=np.int64)
    for k in range(Q // m):
        v = (s + m * k)
        ok = (v % 24 == 1)
        ns[ok & (ns < 0)] = v[ok & (ns < 0)]
    mask = ns < 0
    used = {}
    for fam, params, c, M, nmin, exc in ents:
        if fam == '14a' and M % 2 == 0:
            continue
        hit = (ns >= 0) & (ns % M == c)
        new = hit & ~mask
        if new.any():
            used[(fam, params, M)] = int(new.sum())
        mask |= hit
    return mask, ns, used

NMIN_DIRECT = 10**8   # every n < NMIN_DIRECT is verified directly (small.py)

def entry_tables(Q):
    """{M: sorted array of covered residues c mod M} for entries with M | Q, keeping only
    entries that are valid on their whole class for n >= NMIN_DIRECT (no exceptional value
    inside the class)."""
    tab = {}
    for fam, params, c, M, nmin, exc in entries_dividing(Q):
        if nmin > NMIN_DIRECT:
            continue
        if isinstance(exc, int) and exc % M == c:
            continue
        tab.setdefault(M, set()).add(c)
    return {M: np.array(sorted(s), dtype=np.int64) for M, s in tab.items()}

def survivors(cand, tab):
    keep = np.ones(len(cand), bool)
    for M, cs in tab.items():
        keep &= ~np.isin(cand % M, cs, assume_unique=False)
    return keep

def base_residues(primes=(5, 7, 11, 13, 17, 19, 23), verbose=True):
    G = 24
    R = np.array([1], dtype=np.int64)
    for q in primes:
        G2 = G * q
        cand = (R[None, :] + G * np.arange(q, dtype=np.int64)[:, None]).ravel()
        R = np.sort(cand[survivors(cand, entry_tables(G2))])
        G = G2
        if verbose:
            print(G, len(R), flush=True)
    return G, R

def sieve_mask(m):
    """allowed[s] = True iff the class (n ≡ 1 mod 24, n ≡ s mod m) is NOT covered (must be kept)."""
    Q = lcm(24, m)
    tab = entry_tables(Q)
    s = np.arange(m, dtype=np.int64)
    ns = np.full(m, -1, dtype=np.int64)
    for k in range(Q // m):
        v = s + m * k
        ok = (v % 24 == 1) & (ns < 0)
        ns[ok] = v[ok]
    allowed = ns >= 0
    allowed[allowed] = survivors(ns[allowed], tab)
    return allowed
