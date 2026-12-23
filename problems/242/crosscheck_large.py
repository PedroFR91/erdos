"""Independent numpy re-run of single residues at the full NMAX (k up to ~1.1e9), compared with
sieve.c run on the same residues (chunk size 1).  Usage: crosscheck_large.py NMAX idx [idx...]"""
import sys, os, subprocess
import numpy as np
from math import isqrt
from tables import load

NMAX = int(sys.argv[1]); idxs = [int(a) for a in sys.argv[2:]]
G, R, mods, allow, NBIT = load()
out = 'ccl_out'; os.makedirs(out, exist_ok=True)
for i in idxs:
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    subprocess.run(['./sieve.exe', 'tables.bin', str(NMAX), '1', out, str(i), str(i + 1)], check=True,
                   stderr=subprocess.DEVNULL)
    lines = open(f'{out}/chunk_{i:05d}.txt').read().split('\n')
    S = dict(kv.split('=') for kv in [l for l in lines if l.startswith('S')][0].split()[1:])
    Cp = sorted(int(l.split()[1]) for l in lines if l.startswith('P'))
    r = int(R[i]); K = (NMAX - r) // G + 1
    after = 0; surv = []
    for k0 in range(0, K, 10**7):
        n = r + G * np.arange(k0, min(K, k0 + 10**7), dtype=np.int64)
        a = np.ones(len(n), bool)
        for j in range(NBIT): a &= allow[j][n % mods[j]]
        after += int(a.sum()); n = n[a]
        for j in range(NBIT, len(mods)):
            if len(n) == 0: break
            n = n[allow[j][n % mods[j]]]
        surv += n.tolist()
    sq = sum(isqrt(v) ** 2 == v for v in surv if v >= 10**8)
    P = sorted(v for v in surv if v >= 10**8 and isqrt(v) ** 2 != v and pow(2, v - 1, v) == 1)
    ok = int(S['cand']) == K and int(S['after_bits']) == after and int(S['squares']) == sq and P == Cp
    print(i, r, 'OK' if ok else 'MISMATCH', 'K', K, 'after_bits', after, 'squares', sq, 'prp', len(P), flush=True)
