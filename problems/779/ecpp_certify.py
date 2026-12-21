"""Rigorous proof of Erdos #779 for small n via ECPP certificates (PARI/GP primecert).

For each n in [N0, N1] (taking every STRIDE-th n starting at N0, so several copies can run
in parallel) we take the witness p = a(n) from OEIS A005235, check p is prime and
p_n < p < P, and ask PARI for an ECPP certificate of P + p. PARI checks the certificate
(primecertisvalid) and we export it in Primo format to certs/n{n}.primo so it can be checked
independently (e.g. with Primo, or PARI's own primecertisvalid after import).

Resumable (skips n already in the output). Usage:
  python ecpp_certify.py N0 N1 STRIDE data/b005235.txt results/ecpp.jsonl
"""
import json
import os
import subprocess
import sys
import tempfile
import time

GP = os.environ.get("GP", "gp")
HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.join(HERE, "certs")

GP_SCRIPT = r"""
default(nbthreads,1);
n={n}; m={m};
P=prod(i=1,n,prime(i));
ok_m = isprime(m) && prime(n) < m && m < P;
N=P+m;
c=primecert(N);
valid=primecertisvalid(c);
s=primecertexport(c,1);
write1("{certfile}", s);
print("RESULT ", ok_m, " ", valid, " ", #digits(N));
quit
"""


def main():
    n0, n1, stride, bfile, out = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]),
                                  sys.argv[4], sys.argv[5])
    a = {}
    for line in open(bfile):
        line = line.strip()
        if line and not line.startswith("#"):
            k, v = map(int, line.split())
            a[k] = v
    os.makedirs(CERTS, exist_ok=True)
    done = set()
    if os.path.exists(out):
        for line in open(out):
            try:
                done.add(json.loads(line)["n"])
            except json.JSONDecodeError:
                pass
    for n in range(n0, n1 + 1, stride):
        if n in done or n < 2:
            continue
        m = a[n]
        certfile = os.path.join(CERTS, f"n{n}.primo").replace("\\", "/")
        if os.path.exists(certfile):
            os.remove(certfile)
        script = GP_SCRIPT.format(n=n, m=m, certfile=certfile)
        with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
            f.write(script)
            path = f.name
        t = time.time()
        res = subprocess.run([GP, "-q", "-s", "1G", path], capture_output=True, text=True)
        os.remove(path)
        line = [l for l in res.stdout.splitlines() if l.startswith("RESULT")]
        if not line:
            print(f"n={n}: gp failed: {res.stdout[-300:]} {res.stderr[-300:]}", flush=True)
            continue
        _, ok_m, valid, digits = line[0].split()
        r = {"n": n, "witness": m, "witness_ok": ok_m == "1", "cert_valid": valid == "1",
             "digits": int(digits), "cert": f"certs/n{n}.primo", "secs": round(time.time() - t, 1)}
        with open(out, "a") as fo:
            fo.write(json.dumps(r) + "\n")
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
