# ERDOS

Work on open Erdős problems ([erdosproblems.com](https://www.erdosproblems.com)), submitted to
[erdosproblemaday.com](https://erdosproblemaday.com/submit) and tracked by
[MathMining](https://mathmining.xyz/). Submissions signed as **PedroFR91**.

## Problems

| # | Topic | State | Folder |
|---|---|---|---|
| 779 | Deaconescu: p_n# + p prime for some prime p_n < p < p_n# | in progress | [problems/779](problems/779) |

## Rules for this repo

- Every claim in a submission must be reproducible from the code and data here.
- "Probable prime" (PRP) and "proved prime" are reported separately. A PRP is never called proved.
- Notes, dead ends and timings go in each problem's `RESEARCH.md`.

## Tools

- Python 3.13 + gmpy2 2.3.2
- [OpenPFGW](https://sourceforge.net/projects/openpfgw/) 4.1.9 (Fermat PRP tests on large numbers)
- [PARI/GP](https://pari.math.u-bordeaux.fr/) 2.19.1 (`primecert` ECPP certificates, exported in Primo format)

OEIS data (A005235) is used under CC BY-SA 4.0, see `problems/779/data/`.
