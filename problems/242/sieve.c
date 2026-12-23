/* Erdős #242 (Erdős–Straus): sieve over n = r + k*G, r in the base residues, n <= NMAX.
 *
 * A candidate n is removed as soon as n mod m lies in a covered class for some modulus m
 * (tables built by gen_tables.py from the families in families.py).  What is left is
 * classified as: perfect square (composite), Fermat-composite (2^(n-1) != 1 mod n, which proves
 * n composite), or a base-2 probable prime, which is written out and later given an explicit
 * decomposition by solve_survivors.py.  Only primes need a decomposition: if 4/p = 1/x+1/y+1/z
 * then 4/(pk) = 1/(kx)+1/(ky)+1/(kz).
 *
 * Usage: sieve tables.bin NMAX chunk_size outdir [first_chunk last_chunk]
 * Output: outdir/chunk_XXXXX.txt per chunk of residues (resumable: existing files are skipped).
 * Build (MSVC): cl /O2 /openmp sieve.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <intrin.h>
#include <omp.h>
#include <sys/stat.h>

typedef uint64_t u64;
typedef uint32_t u32;

#define NMIN_DIRECT 100000000ULL /* n below this are verified directly by small.py */
#define BW 16384                 /* words per block (1,048,576 values of k) */

static u64 G, NR, NMAX;
static u32 NMOD, NBIT;
static u64 *RES;
static u32 *MODV;          /* modulus values in order */
static uint8_t **ALLOW;    /* ALLOW[i][s] = 1 if class s mod MODV[i] is NOT covered */
static u64 **WPAT;         /* for bit moduli: WPAT[i][s] = 64 allowed bits starting at s */
static u32 *GM;            /* G mod m */
static u64 *FM;            /* fastmod constants */

static inline u32 fastmod(u32 a, u64 M, u32 d) { return (u32)__umulh(M * a, d); }

static inline u64 mulmod(u64 a, u64 b, u64 n) {
    u64 hi, lo = _umul128(a, b, &hi), rem;
    _udiv128(hi, lo, n, &rem);
    return rem;
}
static int fermat2(u64 n) { /* 1 if 2^(n-1) == 1 mod n */
    u64 e = n - 1, b = 2 % n, r = 1;
    while (e) { if (e & 1) r = mulmod(r, b, n); b = mulmod(b, b, n); e >>= 1; }
    return r == 1;
}
static int is_square(u64 n) {
    u64 s = (u64)sqrt((double)n);
    while (s * s > n) s--;
    while ((s + 1) * (s + 1) <= n) s++;
    return s * s == n;
}

static void load(const char *fn) {
    FILE *f = fopen(fn, "rb");
    if (!f) { perror(fn); exit(1); }
    u32 h32[2];
    if (fread(&G, 8, 1, f) != 1 || fread(&NR, 8, 1, f) != 1 || fread(h32, 4, 2, f) != 2) exit(2);
    NMOD = h32[0]; NBIT = h32[1];
    RES = malloc(NR * 8);
    if (fread(RES, 8, NR, f) != NR) exit(3);
    MODV = malloc(NMOD * 4); ALLOW = malloc(NMOD * sizeof(void *));
    WPAT = calloc(NMOD, sizeof(void *)); GM = malloc(NMOD * 4); FM = malloc(NMOD * 8);
    for (u32 i = 0; i < NMOD; i++) {
        u32 m;
        if (fread(&m, 4, 1, f) != 1) exit(4);
        MODV[i] = m;
        ALLOW[i] = malloc(m);
        if (fread(ALLOW[i], 1, m, f) != m) exit(5);
        GM[i] = (u32)(G % m);
        FM[i] = UINT64_MAX / m + 1;
        if (i < NBIT) {
            WPAT[i] = malloc((u64)m * 8);
            for (u32 s = 0; s < m; s++) {
                u64 w = 0; u64 t = s;
                for (int j = 0; j < 64; j++) { if (ALLOW[i][t]) w |= 1ULL << j; t = (t + GM[i]) % m; }
                WPAT[i][s] = w;
            }
        }
    }
    fclose(f);
}

typedef struct { u64 cand, after_bits, squares, fermat_comp, prp, below_direct; } stats_t;

static void do_residue(u64 r, stats_t *st, FILE *out, u64 *words, u32 *rm) {
    if (r > NMAX) return;
    u64 K = (NMAX - r) / G + 1;          /* k = 0..K-1 */
    for (u32 i = NBIT; i < NMOD; i++) rm[i] = (u32)(r % MODV[i]);
    for (u64 k0 = 0; k0 < K; k0 += 64ULL * BW) {
        u64 nk = K - k0; if (nk > 64ULL * BW) nk = 64ULL * BW;
        u64 nw = (nk + 63) / 64;
        for (u64 i = 0; i < nw; i++) words[i] = ~0ULL;
        if (nk % 64) words[nw - 1] = (1ULL << (nk % 64)) - 1;
        st->cand += nk;
        for (u32 b = 0; b < NBIT; b++) {
            u32 m = MODV[b];
            u64 s = (r + (k0 % m) * GM[b]) % m;
            u32 step = (u32)((64ULL * GM[b]) % m);
            const u64 *W = WPAT[b];
            u32 ss = (u32)s;
            for (u64 i = 0; i < nw; i++) {
                words[i] &= W[ss];
                ss += step; if (ss >= m) ss -= m;
            }
        }
        for (u64 i = 0; i < nw; i++) {
            u64 w = words[i];
            while (w) {
                unsigned long bit; _BitScanForward64(&bit, w); w &= w - 1;
                u64 k = k0 + 64 * i + bit;
                st->after_bits++;
                int covered = 0;
                for (u32 j = NBIT; j < NMOD; j++) {
                    u32 m = MODV[j];
                    u32 km = fastmod((u32)k, FM[j], m);
                    u32 s = fastmod(rm[j] + km * GM[j], FM[j], m);
                    if (!ALLOW[j][s]) { covered = 1; break; }
                }
                if (covered) continue;
                u64 n = r + k * G;
                if (n < NMIN_DIRECT) { st->below_direct++; continue; }
                if (is_square(n)) { st->squares++; continue; }
                if (!fermat2(n)) { st->fermat_comp++; continue; }
                st->prp++;
#pragma omp critical
                fprintf(out, "P %llu\n", (unsigned long long)n);
            }
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: sieve tables.bin NMAX chunk outdir [c0 c1]\n"); return 1; }
    load(argv[1]);
    NMAX = strtoull(argv[2], 0, 10);
    u64 chunk = strtoull(argv[3], 0, 10);
    const char *outdir = argv[4];
    u64 nchunks = (NR + chunk - 1) / chunk;
    u64 c0 = argc > 5 ? strtoull(argv[5], 0, 10) : 0, c1 = argc > 6 ? strtoull(argv[6], 0, 10) : nchunks;
    if (c1 > nchunks) c1 = nchunks;
    fprintf(stderr, "G=%llu residues=%llu moduli=%u (bit %u, max %u) NMAX=%llu chunks %llu..%llu of %llu threads=%d\n",
            G, NR, NMOD, NBIT, MODV[NMOD - 1], NMAX, c0, c1, nchunks, omp_get_max_threads());
    for (u64 c = c0; c < c1; c++) {
        char fn[512], tmp[520];
        snprintf(fn, sizeof fn, "%s/chunk_%05llu.txt", outdir, c);
        struct stat sb;
        if (stat(fn, &sb) == 0) continue;
        snprintf(tmp, sizeof tmp, "%s.part", fn);
        FILE *out = fopen(tmp, "w");
        u64 i0 = c * chunk, i1 = i0 + chunk; if (i1 > NR) i1 = NR;
        stats_t tot = {0};
        int li0 = (int)i0, li1 = (int)i1, i;
        double t0 = omp_get_wtime();
#pragma omp parallel
        {
            stats_t st = {0};
            u64 *words = malloc(BW * 8);
            u32 *rm = malloc(NMOD * 4);
#pragma omp for schedule(dynamic, 1)
            for (i = li0; i < li1; i++) do_residue(RES[i], &st, out, words, rm);
#pragma omp critical
            {
                tot.cand += st.cand; tot.after_bits += st.after_bits; tot.squares += st.squares;
                tot.fermat_comp += st.fermat_comp; tot.prp += st.prp; tot.below_direct += st.below_direct;
            }
            free(words); free(rm);
        }
        fprintf(out, "S chunk=%llu residues=%llu..%llu NMAX=%llu cand=%llu after_bits=%llu below_direct=%llu squares=%llu fermat_composite=%llu prp=%llu secs=%.1f\n",
                c, i0, i1, NMAX, tot.cand, tot.after_bits, tot.below_direct, tot.squares, tot.fermat_comp, tot.prp, omp_get_wtime() - t0);
        fclose(out);
        rename(tmp, fn);
        fprintf(stderr, "chunk %llu done: cand=%llu after_bits=%llu squares=%llu fermat=%llu prp=%llu %.1fs\n",
                c, tot.cand, tot.after_bits, tot.squares, tot.fermat_comp, tot.prp, omp_get_wtime() - t0);
    }
    return 0;
}
