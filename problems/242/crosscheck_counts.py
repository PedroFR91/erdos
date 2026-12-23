"""Recompute, independently of sieve.c, the per-chunk counts for small NMAX (numpy, direct
n mod m indexing instead of the word patterns) and compare with sieve.c's output."""
import sys, subprocess, os, re
import numpy as np
from math import isqrt
from tables import load

NMAX = int(sys.argv[1]); CH = int(sys.argv[2]); NCH = int(sys.argv[3])
G, R, mods, allow, NBIT = load()
out = 'cc_out'; os.makedirs(out, exist_ok=True)
for f in os.listdir(out): os.remove(os.path.join(out, f))
subprocess.run(['./sieve.exe', 'tables.bin', str(NMAX), str(CH), out, '0', str(NCH)], check=True)
bad = 0
for c in range(NCH):
    txt = open(f'{out}/chunk_{c:05d}.txt').read()
    S = dict(kv.split('=') for kv in txt.strip().splitlines()[-1].split()[1:])
    cand = after = sq = below = fc = prp = 0
    for r in R[c * CH:(c + 1) * CH]:
        n = r + G * np.arange((NMAX - r) // G + 1, dtype=np.int64)
        cand += len(n)
        a = np.ones(len(n), bool)
        for i in range(NBIT): a &= allow[i][n % mods[i]]
        after += int(a.sum())
        n = n[a]
        for i in range(NBIT, len(mods)):
            if len(n) == 0: break
            n = n[allow[i][n % mods[i]]]
        for v in n.tolist():
            if v < 10**8: below += 1
            elif isqrt(v) ** 2 == v: sq += 1
            elif pow(2, v - 1, v) != 1: fc += 1
            else: prp += 1
    mine = dict(cand=cand, after_bits=after, below_direct=below, squares=sq, fermat_composite=fc, prp=prp)
    ok = all(int(S[k]) == v for k, v in mine.items())
    bad += not ok
    print(c, 'OK' if ok else 'MISMATCH', mine, '' if ok else S)
print('mismatches:', bad)
