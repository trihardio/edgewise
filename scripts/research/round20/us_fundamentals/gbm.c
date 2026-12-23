/* Small histogram gradient boosting, squared loss. X is column-major uint8 (n x p), bins < NB. Complete trees of depth D, leaf-wise L2. */
#include <stdlib.h>
#include <string.h>
#define NB 32
static unsigned long long S = 88172645463325252ULL;
static double rnd(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return (S >> 11) * (1.0 / 9007199254740992.0); }
/* trees: per tree (1<<D)-1 splits: feat[], thr[] (go left if bin <= thr); (1<<D) leaf values */
void fit(const unsigned char *X, const float *y, int n, int p, int ntree, int D, double lr, double lam, int minleaf, double colf, double rowf, unsigned long long seed, int *feat, int *thr, float *leaf) {
    S = seed * 2654435761ULL + 88172645463325252ULL; float *r = malloc(n * sizeof(float)); memcpy(r, y, n * sizeof(float)); int *node = malloc(n * sizeof(int)); int *use = malloc(n * sizeof(int)); int NI = (1 << D) - 1, NL = 1 << D;
    double *g = malloc((size_t)NL * NB * sizeof(double)); int *c = malloc((size_t)NL * NB * sizeof(int)); double *bg = malloc(NL * sizeof(double));
    for (int t = 0; t < ntree; t++) {
        int *F = feat + t * NI, *H = thr + t * NI; float *V = leaf + t * NL; int m = 0;
        for (int i = 0; i < n; i++) if (rnd() < rowf) use[m++] = i;
        for (int i = 0; i < m; i++) node[i] = 0;
        for (int d = 0; d < D; d++) {
            int k = 1 << d, o = k - 1; for (int a = 0; a < k; a++) { bg[a] = 1e-12; F[o + a] = -1; H[o + a] = NB; }
            for (int f = 0; f < p; f++) {
                if (rnd() > colf) continue;
                memset(g, 0, (size_t)k * NB * sizeof(double)); memset(c, 0, (size_t)k * NB * sizeof(int)); const unsigned char *x = X + (size_t)f * n;
                for (int i = 0; i < m; i++) { int q = node[i] * NB + x[use[i]]; g[q] += r[use[i]]; c[q]++; }
                for (int a = 0; a < k; a++) {
                    double G = 0, gl = 0; long N = 0, nl = 0; for (int b = 0; b < NB; b++) { G += g[a * NB + b]; N += c[a * NB + b]; }
                    if (N < 2 * minleaf) continue;
                    double base = G * G / (N + lam);
                    for (int b = 0; b < NB - 1; b++) { gl += g[a * NB + b]; nl += c[a * NB + b]; if (nl < minleaf || N - nl < minleaf) continue; double s = gl * gl / (nl + lam) + (G - gl) * (G - gl) / (N - nl + lam) - base; if (s > bg[a]) { bg[a] = s; F[o + a] = f; H[o + a] = b; } }
                }
            }
            for (int i = 0; i < m; i++) { int a = node[i], f = F[o + a]; node[i] = 2 * a + (f >= 0 && X[(size_t)f * n + use[i]] > H[o + a]); }
        }
        memset(g, 0, NL * sizeof(double)); memset(c, 0, NL * sizeof(int));
        for (int i = 0; i < m; i++) { g[node[i]] += r[use[i]]; c[node[i]]++; }
        for (int a = 0; a < NL; a++) V[a] = (float)(lr * g[a] / (c[a] + lam));
        for (int i = 0; i < n; i++) { int a = 0; for (int d = 0; d < D; d++) { int q = (1 << d) - 1 + a, f = F[q]; a = 2 * a + (f >= 0 && X[(size_t)f * n + i] > H[q]); } r[i] -= V[a]; }
    }
    free(r); free(node); free(use); free(g); free(c); free(bg);
}
void predict(const unsigned char *X, int n, int ntree, int D, const int *feat, const int *thr, const float *leaf, float *out) {
    int NI = (1 << D) - 1, NL = 1 << D; memset(out, 0, n * sizeof(float));
    for (int t = 0; t < ntree; t++) { const int *F = feat + t * NI, *H = thr + t * NI; for (int i = 0; i < n; i++) { int a = 0; for (int d = 0; d < D; d++) { int q = (1 << d) - 1 + a, f = F[q]; a = 2 * a + (f >= 0 && X[(size_t)f * n + i] > H[q]); } out[i] += leaf[t * NL + a]; } }
}
