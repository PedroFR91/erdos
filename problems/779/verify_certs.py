"""One-command check of every ECPP certificate in certs/ (Erdos #779, small n).

    python verify_certs.py                 # PARI/GP primecertisvalid on all certificates (minutes)
    python verify_certs.py --independent   # also the independent Python verifier (hours)
    python verify_certs.py --python        # only the independent Python verifier

Options: --workers=K (default 4); --resume skips certificates already marked valid in the
output file of the same mode (useful for the long --independent run).

For each certs/n<N>.primo it checks:
  (a) the certified number is exactly P + w, with P = p_1 * ... * p_N and w = a(N) from the
      OEIS b-file, w prime and p_N < w < P  =>  w is a witness for #779 at N;
  (b) [--python] the certificate is a valid ECPP chain (Goldwasser-Kilian / Atkin-Morain),
      re-implemented here in ~60 lines with gmpy2, no PARI involved;
  (c) [--pari]  the same chain, converted to PARI's format, passes primecertisvalid.

Primo "Format=4" ECPP steps, as written by PARI's primecertexport(c, 1). For the current N:
  S, W          m = N + 1 - W points, next N is R = m / S (must be an integer);
  A, B or J     curve coefficients (a, b) = (A, B), or from J:
                a = 3J(1728 - J), b = 2J(1728 - J)^2;
  T             L = T^3 + aT + b; curve y^2 = x^3 + aL^2 x + bL^3; point Q = (TL, L^2).
Step is valid if R > (N^(1/4) + 1)^2, S*Q != O and R*(S*Q) = O (all mod N, with every
inversion mod N succeeding). The last R must be < 2^64 and prime (BPSW is exact there).
If every step is valid, every N in the chain is prime (Goldwasser-Kilian), including P + w.
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from multiprocessing import Pool

import gmpy2
from gmpy2 import mpz

HERE = os.path.dirname(os.path.abspath(__file__))
GP = os.environ.get("GP", "gp")


class Invalid(Exception):
    pass


# ---------------------------------------------------------------- parsing
def parse_primo(path):
    text = open(path, encoding="utf-8").read()
    blocks = re.split(r"^\[(.+?)\]\s*$", text, flags=re.M)
    sections = {}
    for name, body in zip(blocks[1::2], blocks[2::2]):
        kv = {}
        for line in body.strip().splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                kv[k.strip()] = v.strip()
        sections[name.strip()] = kv
    N = mpz(int(sections["Candidate"]["N"], 0))
    count = int(sections["PRIMO - Primality Certificate"]["TestCount"])
    steps = []
    for i in range(1, count + 1):
        s = sections[str(i)]
        steps.append({k: mpz(int(v, 0)) for k, v in s.items()})
    return N, steps


def curve_and_point(N, st):
    if "J" in st:
        J = st["J"] % N
        a = 3 * J * (1728 - J) % N
        b = 2 * J * (1728 - J) ** 2 % N
    else:
        a, b = st["A"] % N, st["B"] % N
    T = st["T"] % N
    L = (T * T * T + a * T + b) % N
    return a * L * L % N, (T * L % N, L * L % N)


# ---------------------------------------------------------------- independent check
def _inv(x, N):
    g = gmpy2.gcd(x, N)
    if g != 1:
        raise Invalid("non-invertible element mod N")
    return gmpy2.invert(x, N)


def _add(P, Q, a, N):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2:
        if (y1 + y2) % N == 0:
            return None  # point at infinity
        lam = (3 * x1 * x1 + a) * _inv(2 * y1 % N, N) % N
    else:
        lam = (y2 - y1) * _inv((x2 - x1) % N, N) % N
    x3 = (lam * lam - x1 - x2) % N
    return x3, (lam * (x1 - x3) - y1) % N


def _mul(k, P, a, N):
    R = None
    for bit in bin(k)[2:]:
        R = _add(R, R, a, N)
        if bit == "1":
            R = _add(R, P, a, N)
    return R


def check_chain_python(N, steps):
    for i, st in enumerate(steps, 1):
        m = N + 1 - st["W"]
        if m <= 0 or m % st["S"] != 0:
            raise Invalid(f"step {i}: S does not divide N + 1 - W")
        R = m // st["S"]
        if R <= (gmpy2.iroot(N, 4)[0] + 2) ** 2:  # (N^(1/4) + 1)^2 < (floor(N^(1/4)) + 2)^2
            raise Invalid(f"step {i}: R too small")
        a4, Q = curve_and_point(N, st)
        U = _mul(int(st["S"]), Q, a4, N)
        if U is None:
            raise Invalid(f"step {i}: S*Q is the point at infinity")
        if _mul(int(R), U, a4, N) is not None:
            raise Invalid(f"step {i}: R*(S*Q) is not the point at infinity")
        N = R
    if not (N < 2**64 and gmpy2.is_bpsw_prp(N)):
        raise Invalid("final R is not a small prime")
    return True


# ---------------------------------------------------------------- PARI check
def check_chain_pari(N, steps):
    rows = []
    for st in steps:
        a4, (x, y) = curve_and_point(N, st)
        rows.append(f"[{N},{st['W']},{st['S']},{a4},[{x},{y}]]")
        N = (N + 1 - st["W"]) // st["S"]
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write("c=[" + ",".join(rows) + "];\nprint(primecertisvalid(c));\nquit\n")
        path = f.name
    try:
        out = subprocess.run([GP, "-q", "-s", "512M", path], capture_output=True, text=True).stdout
    finally:
        os.remove(path)
    if out.strip() != "1":
        raise Invalid(f"PARI primecertisvalid returned {out.strip()!r}")
    return True


# ---------------------------------------------------------------- driver
def load_a():
    a = {}
    for line in open(os.path.join(HERE, "data", "b005235.txt")):
        line = line.strip()
        if line and not line.startswith("#"):
            k, v = map(int, line.split())
            a[k] = v
    return a


A = load_a()


def check_file(args):
    path, do_py, do_pari = args
    n = int(re.search(r"n(\d+)\.primo$", path).group(1))
    t = time.time()
    res = {"n": n, "file": os.path.relpath(path, HERE).replace("\\", "/")}
    try:
        N, steps = parse_primo(path)
        w = A[n]
        P, q, pn = mpz(1), 2, 1
        for _ in range(n):
            P *= q
            pn = q
            q = int(gmpy2.next_prime(q))
        if not (gmpy2.is_bpsw_prp(w) and w < 2**64 and pn < w < P):
            raise Invalid("witness is not a prime in (p_n, P)")
        if N != P + w:
            raise Invalid("certified number is not P + a(n)")
        if N < 2**64:  # tiny cases: no ECPP steps needed
            if steps or not gmpy2.is_bpsw_prp(N):
                raise Invalid("small case not prime")
        else:
            if do_py:
                check_chain_python(N, steps)
            if do_pari:
                check_chain_pari(N, steps)
        res.update(ok=True, digits=int(gmpy2.num_digits(N)), steps=len(steps))
    except (Invalid, KeyError, ValueError) as e:
        res.update(ok=False, error=str(e))
    res["secs"] = round(time.time() - t, 2)
    return res


def main():
    if "--python" in sys.argv:
        do_py, do_pari, tag = True, False, "python"
    elif "--independent" in sys.argv:
        do_py, do_pari, tag = True, True, "independent"
    else:
        do_py, do_pari, tag = False, True, "pari"
    workers = 4
    for arg in sys.argv[1:]:
        if arg.startswith("--workers="):
            workers = int(arg.split("=")[1])
    out = os.path.join(HERE, "results", "verify_certs.jsonl" if tag == "pari"
                       else f"verify_certs_{tag}.jsonl")
    previous = {}
    if "--resume" in sys.argv and os.path.exists(out):
        for line in open(out):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r["ok"]:
                previous[r["n"]] = r
    files = sorted(glob.glob(os.path.join(HERE, "certs", "n*.primo")),
                   key=lambda p: -int(re.search(r"n(\d+)", os.path.basename(p)).group(1)))
    todo = [f for f in files if int(re.search(r"n(\d+)", os.path.basename(f)).group(1)) not in previous]
    mode = " + ".join(m for m, on in (("independent Python", do_py), ("PARI", do_pari)) if on)
    print(f"Checking {len(todo)} certificates ({mode}), {workers} workers"
          + (f"; {len(previous)} already valid from an earlier run" if previous else "") + " ...", flush=True)
    t = time.time()
    results = list(previous.values())
    with Pool(workers) as pool, open(out, "a" if previous else "w") as fo:
        for i, r in enumerate(pool.imap_unordered(check_file, [(f, do_py, do_pari) for f in todo]), 1):
            results.append(r)
            fo.write(json.dumps(r) + "\n")
            fo.flush()
            if not r["ok"] or i % 50 == 0 or i == len(todo):
                print(f"  [{i}/{len(todo)}] n={r['n']} {'valid' if r['ok'] else 'INVALID: ' + r['error']}"
                      f" ({time.time() - t:.0f} s)", flush=True)
    bad = [r for r in results if not r["ok"]]
    ok_ns = {r["n"] for r in results if r["ok"]}
    m = 1
    while m + 1 in ok_ns:
        m += 1
    print(f"{len(results) - len(bad)} valid, {len(bad)} invalid, {time.time() - t:.0f} s.")
    if m >= 2:
        print(f"=> Erdos #779 holds (proved) for every 2 <= n <= {m}.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
