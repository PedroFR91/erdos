"""Write tables.bin for sieve.c: base residues mod G and allowed-residue tables per modulus.

Usage: python gen_tables.py [PMAX]
Moduli: primes 29..PMAX.  The first NBIT of them (ordered by effectiveness) are applied as
word-parallel bit sieves, the rest are checked per surviving candidate.
"""
import sys, struct, time
import numpy as np
from sympy import primerange
from filters import sieve_mask

PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
NBIT = 40
G = 892371480
R = np.load('base_residues.npy')

t = time.time()
masks = {}
for q in primerange(29, PMAX + 1):
    masks[q] = sieve_mask(q)
print(f'{len(masks)} moduli up to {PMAX} in {time.time()-t:.0f}s', flush=True)

# order by effectiveness on a random sample (greedy)
rng = np.random.default_rng(12345)
S = R[rng.integers(0, len(R), 2_000_000)] + G * rng.integers(10**6, 10**9, 2_000_000)
alive_S = S
order = []
rest = list(masks)
while rest and len(alive_S) > 0 and len(order) < 300:
    def gain(q):
        return (~masks[q][alive_S % q]).sum()
    if len(order) < NBIT:      # bit moduli: cost ~ 1/64 per candidate regardless of gain
        best = max(rest, key=gain)
    else:                      # per-candidate moduli: maximise removal per check
        best = max(rest, key=gain)
    order.append(best); rest.remove(best)
    alive_S = alive_S[masks[best][alive_S % best]]
    if len(order) % 20 == 0:
        print(len(order), best, len(alive_S) / len(S), flush=True)
order += sorted(rest)
print('sample survivors after greedy part:', len(alive_S))

with open('tables.bin', 'wb') as f:
    f.write(struct.pack('<QQII', G, len(R), len(order), NBIT))
    f.write(R.astype('<u8').tobytes())
    for q in order:
        a = masks[q].astype(np.uint8)
        f.write(struct.pack('<I', q)); f.write(a.tobytes())
print('wrote tables.bin', 'first bit moduli:', order[:NBIT])
