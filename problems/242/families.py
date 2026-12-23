"""Parametric families for 4/n = 1/x + 1/y + 1/z (Erdős #242, Erdős–Straus).

All families come from the two Rosati-type equations used by Salez (arXiv:1406.6307, Prop. 1):
  (I)  4ABCD = A + B + nC   =>  4/n = 1/(ABD) + 1/(nACD) + 1/(nBCD)
  (II) 4ABCD = n(A + B) + C  =>  4/n = 1/(BCD) + 1/(ACD) + 1/(nABD)
(check: divide each equation by nABCD).  Each family below fixes some of A,B,C,D as constants
and solves for the rest; the integrality condition is a congruence n ≡ c (mod M).

An *entry* is (family, M, c, params, nmin): for every n ≡ c (mod M) with n >= nmin the family
gives positive integers x, y, z that are pairwise distinct (proof of distinctness is in the
docstring of each family; `solution()` also asserts it, so every use is checked).
"""
from math import gcd, isqrt

def divisors(n):
    small, large = [], []
    i = 1
    while i * i <= n:
        if n % i == 0:
            small.append(i)
            if i * i != n:
                large.append(n // i)
        i += 1
    return small + large[::-1]

# ---- solutions -------------------------------------------------------------------------------

def solution(fam, params, n):
    """Return (x, y, z) for n, or raise if n is not in the family's class / degenerate."""
    if fam == '14a':      # B,C,D const; M = 4BCD-1 | B + nC; A = (B+nC)/M; eq (I)
        B, C, D = params
        M = 4 * B * C * D - 1
        q, r = divmod(B + n * C, M); assert r == 0
        A = q
        x, y, z = A * B * D, n * A * C * D, n * B * C * D
    elif fam == '14b':    # A<B const, E | A+B, C=(A+B)/E; D = (n+E)/(4AB); eq (I)
        A, B, E = params
        C = (A + B) // E
        q, r = divmod(n + E, 4 * A * B); assert r == 0
        D = q
        x, y, z = A * B * D, n * A * C * D, n * B * C * D
    elif fam == '14c':    # B,D,E const; C = (n+E+4B^2 D)/(4BDE); A = CE - B; eq (I)
        B, D, E = params
        q, r = divmod(n + E + 4 * B * B * D, 4 * B * D * E); assert r == 0
        C = q
        A = C * E - B
        x, y, z = A * B * D, n * A * C * D, n * B * C * D
    elif fam == '15a':    # A<B const, K | A+B, C=(A+B)/K; D = (nK+1)/(4AB); eq (II)
        A, B, K = params
        C = (A + B) // K
        q, r = divmod(n * K + 1, 4 * A * B); assert r == 0
        D = q
        x, y, z = B * C * D, A * C * D, n * A * B * D
    elif fam == '15b':    # B,C,F const; D = (n+F)/(4BC); A = (nB+C)/F; eq (II)
        B, C, F = params
        q, r = divmod(n + F, 4 * B * C); assert r == 0
        D = q
        q, r = divmod(n * B + C, F); assert r == 0
        A = q
        x, y, z = B * C * D, A * C * D, n * A * B * D
    else:
        raise ValueError(fam)
    assert min(x, y, z) > 0
    assert len({x, y, z}) == 3, (fam, params, n)
    assert 4 * x * y * z == n * (x * y + y * z + z * x), (fam, params, n)
    return tuple(sorted((x, y, z)))

# ---- entries for a modulus Q -----------------------------------------------------------------

def entries_with_modulus(M):
    """All entries whose congruence modulus is exactly M (constants bounded by M).
    Yields (fam, params, c, nmin): covered n are n ≡ c (mod M), n >= nmin, n ≡ 1 (mod 24) not
    required here.  nmin bounds every degenerate / non-positive case (see derivations)."""
    out = []
    # 14a: M = 4BCD - 1.  A=(B+nC)/M grows with n.  y=z iff A=B iff n = 4B^2 D (even, never
    # n odd); x=y iff B=nC, x=z iff A=nC: impossible for n > B.
    if M % 4 == 3:
        for C in divisors((M + 1) // 4):
            for B in divisors((M + 1) // 4 // C):
                D = (M + 1) // 4 // C // B
                c = (-B * pow(C, -1, M)) % M
                out.append(('14a', (B, C, D), c, B + 1, 'odd'))
    if M % 4 == 0:
        AB = M // 4
        for A in divisors(AB):
            B = AB // A
            if A >= B:
                continue
            # 14b: x=z iff A=nC (n<=A); x=y iff B=nC; y=z iff A=B (excluded).
            for E in divisors(A + B):
                out.append(('14b', (A, B, E), (-E) % M, B + 1, None))
            # 15a: x=y iff A=B (excluded); x=z iff C=nA; y=z iff C=nB: n <= C.
            for K in divisors(A + B):
                if gcd(K, M) == 1:
                    C = (A + B) // K
                    out.append(('15a', (A, B, K), (-pow(K, -1, M)) % M, C + 1, None))
        # 14c: M = 4BDE.  y=z iff A=B iff n = 4B^2 D - E (excluded explicitly below);
        # x=y iff B=nC; x=z iff A=nC; A < nC since E < n.  nmin = E+B+1.
        for B in divisors(AB):
            for D in divisors(AB // B):
                E = AB // B // D
                c = (-(E + 4 * B * B * D)) % M
                out.append(('14c', (B, D, E), c, E + B + 1, 4 * B * B * D - E))
    return out

def entries_15b(Q):
    """15b entries whose combined modulus divides Q: 4BC | Q, F | Q, gcd(F,B)=1.
    n ≡ -F (mod 4BC) and n ≡ -C/B (mod F).  A = (nB+C)/F; A=B iff n=(BF-C)/B (excluded);
    y=z iff C=nB, x=z iff C=nA: n <= C."""
    out = []
    if Q % 4:
        return out
    for BC in divisors(Q // 4):
        for B in divisors(BC):
            C = BC // B
            for F in divisors(Q):
                if gcd(F, B) != 1:
                    continue
                c1, m1 = (-F) % (4 * BC), 4 * BC
                c2, m2 = (-C * pow(B, -1, F)) % F if F > 1 else 0, F
                g = gcd(m1, m2)
                if (c1 - c2) % g:
                    continue
                L = m1 // g * m2
                # CRT
                t = ((c2 - c1) // g * pow(m1 // g, -1, m2 // g)) % (m2 // g) if m2 // g > 1 else 0
                c = (c1 + m1 * t) % L
                exc = (B * F - C) // B if (B * F - C) % B == 0 else None
                out.append(('15b', (B, C, F), c, L, max(C, F) + 1, exc))
    return out
