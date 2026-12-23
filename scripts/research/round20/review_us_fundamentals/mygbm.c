// Own histogram boosting, squared loss, depth-wise trees. X is column-major uint8 (F columns of N rows).
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static uint64_t s; static double U(void){ s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 11) * (1.0 / 9007199254740992.0); }
void fit(const uint8_t *X, const float *y, int N, int F, const uint8_t *Z, int M, float *out, float *imp, int trees, int depth, double lr, double rs, double fs, int minleaf, double l2, uint64_t seed) {
    s = seed * 2654435761u + 88172645463325252ull; float *g = malloc(4L * N); int *id = malloc(4L * N), *node = malloc(4L * N), *zn = malloc(4L * M); double *G = malloc(sizeof(double) * 64 * 256); int *C = malloc(sizeof(int) * 64 * 256);
    for (int i = 0; i < N; i++) g[i] = y[i];
    memset(out, 0, 4L * M);
    for (int t = 0; t < trees; t++) {
        int feat[127], cut[127], leaf[127]; double val[127], sg[127]; int cn[127]; memset(leaf, 1, sizeof leaf);
        uint8_t use[1024]; for (int f = 0; f < F; f++) use[f] = U() < fs;
        int n = 0; for (int i = 0; i < N; i++) { node[i] = 0; if (U() < rs) id[n++] = i; }
        double a = 0; for (int k = 0; k < n; k++) a += g[id[k]]; sg[0] = a; cn[0] = n; val[0] = a / (n + l2); int lo = 0, hi = 1;
        for (int d = 0; d < depth; d++) {
            double best[64]; for (int q = lo; q < hi; q++) { best[q - lo] = 1e-9; leaf[q] = 1; }
            for (int f = 0; f < F; f++) if (use[f]) {
                memset(G, 0, sizeof(double) * 256 * (hi - lo)); memset(C, 0, sizeof(int) * 256 * (hi - lo)); const uint8_t *x = X + (long)f * N;
                for (int k = 0; k < n; k++) { int i = id[k], q = node[i]; if (q >= lo) { G[(q - lo) * 256 + x[i]] += g[i]; C[(q - lo) * 256 + x[i]]++; } }
                for (int q = lo; q < hi; q++) { if (cn[q] < 2 * minleaf) continue; double L = 0; int c = 0; double base = sg[q] * sg[q] / (cn[q] + l2);
                    for (int b = 0; b < 255; b++) { L += G[(q - lo) * 256 + b]; c += C[(q - lo) * 256 + b]; int r = cn[q] - c; if (c < minleaf) continue; if (r < minleaf) break;
                        double gain = L * L / (c + l2) + (sg[q] - L) * (sg[q] - L) / (r + l2) - base; if (gain > best[q - lo]) { best[q - lo] = gain; feat[q] = f; cut[q] = b; leaf[q] = 0; sg[2 * q + 1] = L; cn[2 * q + 1] = c; } } } }
            for (int q = lo; q < hi; q++) if (!leaf[q]) { imp[feat[q]] += best[q - lo]; sg[2 * q + 2] = sg[q] - sg[2 * q + 1]; cn[2 * q + 2] = cn[q] - cn[2 * q + 1]; for (int e = 1; e < 3; e++) { val[2 * q + e] = sg[2 * q + e] / (cn[2 * q + e] + l2); leaf[2 * q + e] = 1; } } else { cn[2 * q + 1] = cn[2 * q + 2] = 0; leaf[2 * q + 1] = leaf[2 * q + 2] = 1; }
            for (int i = 0; i < N; i++) { int q = node[i]; if (q >= lo && !leaf[q]) node[i] = 2 * q + 1 + (X[(long)feat[q] * N + i] > cut[q]); }
            lo = 2 * lo + 1; hi = 2 * hi + 1; }
        for (int i = 0; i < N; i++) g[i] -= lr * val[node[i]];
        for (int i = 0; i < M; i++) { int q = 0; while (!leaf[q]) q = 2 * q + 1 + (Z[(long)feat[q] * M + i] > cut[q]); out[i] += lr * val[q]; }
    }
    free(g); free(id); free(node); free(zn); free(G); free(C);
}
