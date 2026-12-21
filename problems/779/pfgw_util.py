"""Thin wrapper around OpenPFGW (pfgw64.exe) for numbers of the form p_n# + m.

PFGW's `x#` is the primorial of x: the product of all primes <= x.
Each worker process gets its own working directory because PFGW writes
pfgw.log / pfgw.ini / pfgw-prime.log into the current directory.
"""
import os
import re
import subprocess
import tempfile

PFGW = os.environ.get("PFGW", r"C:\tmp\tools\pfgw\distribution\pfgw64.exe")
_WORKDIR = None


def _workdir():
    global _WORKDIR
    if _WORKDIR is None:
        _WORKDIR = tempfile.mkdtemp(prefix="pfgw_")
    return _WORKDIR


def prp(expr, base=3):
    """Fermat PRP test of `expr` in the given base. Returns True (PRP) or False (composite).

    Raises RuntimeError if PFGW's output cannot be parsed.
    """
    args = [PFGW, "-f0", "-k", f"-b{base}", f"-q{expr}"]
    out = subprocess.run(args, cwd=_workdir(), capture_output=True, text=True).stdout
    last = out.replace("\r", "\n").strip().splitlines()
    text = " ".join(last[-3:]) if last else ""
    if "composite" in text:
        return False
    if re.search(r"PRP!|is prime|trivially prime", text):
        return True
    raise RuntimeError(f"unexpected pfgw output for {expr!r}: {text!r}")
