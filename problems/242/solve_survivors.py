"""Give every probable-prime survivor of the sieve an explicit decomposition.
Reads results/<dir>/chunk_*.txt, writes results/<dir>_solutions.txt (n x y z) and a summary."""
import sys, glob, os
import gmpy2
from direct import decompose

d = sys.argv[1] if len(sys.argv) > 1 else 'results/sieve_1e18'
outfn = d + '_solutions.txt'
done = set()
if os.path.exists(outfn):
    done = {int(l.split()[0]) for l in open(outfn)}
tot = {}
with open(outfn, 'a') as out:
    for fn in sorted(glob.glob(d + '/chunk_*.txt')):
        for l in open(fn):
            if l[0] == 'P':
                n = int(l.split()[1])
                if n in done: continue
                s = decompose(n)
                assert s, n
                out.write(f'{n} {s[0]} {s[1]} {s[2]} {"prime" if gmpy2.is_prime(n) else "composite"}\n')
                done.add(n)
            elif l[0] == 'S':
                for kv in l.split()[1:]:
                    k, v = kv.split('=')
                    if k in ('cand', 'after_bits', 'below_direct', 'squares', 'fermat_composite', 'prp'):
                        tot[k] = tot.get(k, 0) + int(v)
                tot['chunks'] = tot.get('chunks', 0) + 1
print(tot, 'solutions:', len(done))
