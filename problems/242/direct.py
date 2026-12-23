"""Explicit decompositions 4/n = 1/x + 1/y + 1/z with distinct x < y < z, for individual n.

Method: for m ≡ -n (mod 4), x = (n+m)/4 gives 4/n - 1/x = m/(nx).  For any divisor d of
(nx)^2 with m | nx + d and m | nx + (nx)^2/d, 1/y + 1/z = m/(nx) with y = (nx+d)/m,
z = (nx + (nx)^2/d)/m.  We try divisors d of x^2 (cheap to enumerate)."""
from sympy import factorint

def _divisors_of_square(x):
    divs = [1]
    for p, e in factorint(x).items():
        divs = [d * p**k for d in divs for k in range(2 * e + 1)]
    return divs

def decompose(n, mmax=2000):
    for m in range(1, mmax + 1):
        if (n + m) % 4:
            continue
        x = (n + m) // 4
        N = n * x
        for d in _divisors_of_square(x):
            if (N + d) % m or (N + N * N // d) % m:
                continue
            y, z = (N + d) // m, (N + N * N // d) // m
            if len({x, y, z}) == 3:
                return check(n, (x, y, z))
    return None

def check(n, sol):
    x, y, z = sorted(sol)
    assert 0 < x < y < z
    assert 4 * x * y * z == n * (x * y + y * z + z * x), (n, sol)
    return (x, y, z)
