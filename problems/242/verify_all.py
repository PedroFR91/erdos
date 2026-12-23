"""One-command check of the Erdős #242 verification up to NMAX = 10^18.

  python verify_all.py            # ~5 min: tables, small n, survivor decompositions, chunk files
  python verify_all.py --rerun=K  # also re-run K random sieve chunks (needs sieve.exe, ~20 s each)

What is checked:
 1. tables.bin is the file used by the run (sha256) and is sound: verify_tables.py.
 2. every odd prime < 10^8 directly: small.py.
 3. the 1270 chunk files cover every base residue, with NMAX = 10^18; totals are recomputed.
 4. every probable-prime survivor listed in the chunk files has a decomposition in
    results/sieve_1e18_solutions.txt, re-checked here with exact integers (4xyz = n(xy+yz+zx),
    0 < x < y < z).
"""
import sys, os, glob, hashlib, subprocess, random, re
from tables import load

D = 'results/sieve_1e18'; NMAX = 10**18
def run(cmd):
    print('$', ' '.join(cmd), flush=True)
    subprocess.run(cmd, check=True, env=dict(os.environ, PYTHONIOENCODING='utf-8'))

h = hashlib.sha256(open('tables.bin', 'rb').read()).hexdigest()
assert h == open('results/tables.sha256').read().split()[0], 'tables.bin differs from the one used'
print('tables.bin sha256 OK', h)
run([sys.executable, 'verify_tables.py'])
run([sys.executable, 'small.py', '4'])

G, R, mods, allow, NBIT = load()
files = sorted(glob.glob(D + '/chunk_*.txt'))
seen = 0; tot = {}; prp = []
for c, fn in enumerate(files):
    assert fn.endswith(f'chunk_{c:05d}.txt'), fn
    lines = open(fn).read().split('\n')
    S = dict(kv.split('=') for kv in [l for l in lines if l.startswith('S')][0].split()[1:])
    i0, i1 = map(int, S['residues'].split('..'))
    assert i0 == seen and int(S['NMAX']) == NMAX, fn
    seen = i1
    for k in ('cand', 'after_bits', 'below_direct', 'squares', 'fermat_composite', 'prp'):
        tot[k] = tot.get(k, 0) + int(S[k])
    P = [int(l.split()[1]) for l in lines if l.startswith('P')]
    assert len(P) == int(S['prp']), fn
    prp += P
assert seen == len(R), 'chunks do not cover all base residues'
assert tot['cand'] == sum((NMAX - int(r)) // G + 1 for r in R), 'candidate count mismatch'
print(f'{len(files)} chunk files cover all {len(R)} base residues up to {NMAX}:', tot)

sol = {}
for l in open(D + '_solutions.txt'):
    n, x, y, z = map(int, l.split()[:4])
    assert 0 < x < y < z and 4 * x * y * z == n * (x * y + y * z + z * x), l
    sol[n] = (x, y, z)
missing = [n for n in prp if n not in sol]
assert not missing, missing[:5]
print(f'all {len(prp)} probable-prime survivors have a checked decomposition')

m = re.search(r'--rerun=(\d+)', ' '.join(sys.argv))
if m:
    import tempfile
    tmp = tempfile.mkdtemp()
    for c in random.sample(range(len(files)), int(m.group(1))):
        run(['./sieve.exe', 'tables.bin', str(NMAX), '120', tmp, str(c), str(c + 1)])
        a = open(f'{tmp}/chunk_{c:05d}.txt').read().split('\n'); b = open(files[c]).read().split('\n')
        key = lambda L: (sorted(l for l in L if l.startswith('P')), re.sub(r' secs=\S+', '', [l for l in L if l.startswith('S')][0]))
        assert key(a) == key(b), f'chunk {c} differs on re-run'
        print(f'chunk {c} re-run: identical')
print('=> Erdős #242: 4/n = 1/x+1/y+1/z with distinct x<y<z for every 2 < n <= 10^18.')
