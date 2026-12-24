// Formula machine: a postfix program over a coin x day panel -> score -> held weights -> daily gross and cost, plus the same weights on shuffled returns.
// Panels are [N][T] float, NaN = missing. Everything at column t uses columns <= t. Weights of day t earn net[t+1].
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; typedef long L;
// shortcut: scores and targets are made at every STEP-th hour only (trade at 00, 04, 08 ... UTC); set STEP 1, PH 0 for every hour
#define STEP 4
#define PH 3
#define SKIP(t) if ((t) % STEP != PH) continue;
typedef struct { L T, N, K; const f *X, *net, *state, *side, *vol, *znet; const int *off, *ui; const int *perm; L R; const f *buy, *sell, *bench; } P; // off[T+1], ui: members a day; perm[R][off[T]]: whose return a member gets
enum { TERM, MEAN, STD, DELTA, ZS, TSR, EWM, AMAX, AMIN, DELAY, SKEW, CORR, BETA, ADD, SUB, MUL, GATE, RANK, NEU, SOFF, SFLIP, SPICK, ABS, NEG, MAXR, MINR, NEUK };
static int cmpf(const void *a, const void *b) { f x = *(f *)a, y = *(f *)b; return (x > y) - (x < y); }
typedef struct { f v; int i; } VI;
static int cmpv(const void *a, const void *b) { f x = ((VI *)a)->v, y = ((VI *)b)->v; return x < y ? -1 : x > y ? 1 : ((VI *)a)->i - ((VI *)b)->i; }

static void ts1(int op, int d, L T, const f *x, f *o) {
  L t; int mn = (int)ceil(.7 * d); if (mn < 2) mn = 2;
  if (op == DELTA || op == DELAY) { for (t = 0; t < T; t++) o[t] = t < d ? NAN : op == DELTA ? x[t] - x[t - d] : x[t - d]; return; }
  if (op == EWM) { double a = 2. / (d + 1), n = 0, w = 0; int c = 0; for (t = 0; t < T; t++) { n *= 1 - a; w *= 1 - a; if (!isnan(x[t])) { n += a * x[t]; w += a; c++; } o[t] = (c >= mn && w > .3 && !isnan(x[t])) ? n / w : NAN; } return; }
  if (op == TSR || op == AMAX || op == AMIN || op == MAXR || op == MINR) {
    for (t = 0; t < T; t++) { o[t] = NAN; SKIP(t) if (isnan(x[t])) continue; int c = 0, lt = 0, eq = 0, ag = 0; f b = x[t], v = x[t];
      for (int k = 0; k < d && k <= t; k++) { f y = x[t - k]; if (isnan(y)) continue; c++; if (y < v) lt++; else if (y == v) eq++;
        if ((op == AMAX || op == MAXR) ? y > b : (op == AMIN || op == MINR) ? y < b : 0) { b = y; ag = k; } }
      if (c >= mn) o[t] = op == TSR ? (lt + .5f * eq) / c - .5f : (op == MAXR || op == MINR) ? v - b : -(f)ag / d; }
    return; }
  double s = 0, s2 = 0, s3 = 0; int c = 0;                       // MEAN STD ZS SKEW; re-summed every 256 days against drift
  for (t = 0; t < T; t++) {
    if (t % 256 == 0) { s = s2 = s3 = 0; c = 0; for (L k = t - d < 0 ? 0 : t - d; k < t; k++) if (!isnan(x[k])) { double y = x[k]; s += y; s2 += y * y; s3 += y * y * y; c++; } }
    if (!isnan(x[t])) { double y = x[t]; s += y; s2 += y * y; s3 += y * y * y; c++; }
    if (t >= d && !isnan(x[t - d])) { double y = x[t - d]; s -= y; s2 -= y * y; s3 -= y * y * y; c--; }
    o[t] = NAN; if (c < mn) continue; double m = s / c, v = s2 / c - m * m;
    if (op == MEAN) o[t] = m; else if (v > 1e-14 + 1e-9 * m * m) { double sd = sqrt(v); o[t] = op == STD ? sd : op == ZS ? (x[t] - m) / sd : (s3 / c - 3 * m * s2 / c + 2 * m * m * m) / (v * sd); } }
}
static void ts2(int op, int d, L T, const f *x, const f *y, f *o) {
  int mn = (int)ceil(.7 * d), c = 0; double a = 0, b = 0, aa = 0, bb = 0, ab = 0;
  for (L t = 0; t < T; t++) {
#define AD(k, g) { double p = x[k], q = y[k]; if (!isnan(p) && !isnan(q)) { a += g p; b += g q; aa += g p * p; bb += g q * q; ab += g p * q; c += g 1; } }
    if (t % 256 == 0) { a = b = aa = bb = ab = 0; c = 0; for (L k = t - d < 0 ? 0 : t - d; k < t; k++) AD(k, +) }
    AD(t, +) if (t >= d) AD(t - d, -)
    o[t] = NAN; if (c < mn) continue; double va = aa / c - a / c * a / c, vb = bb / c - b / c * b / c, cv = ab / c - a / c * b / c;
    if (vb > 1e-14 + 1e-9 * bb / c && va > 1e-14 + 1e-9 * aa / c) o[t] = op == CORR ? cv / sqrt(va * vb) : cv / vb; }
}
// centred rank of the members of day t; n = how many are not missing
static int rankday(const P *p, L t, const f *x, VI *v, f *r) {
  L T = p->T; int a = p->off[t], m = p->off[t + 1] - a, n = 0; for (int j = 0; j < m; j++) { r[j] = NAN; f y = x[(L)p->ui[a + j] * T + t]; if (!isnan(y)) { v[n].v = y; v[n++].i = j; } }
  if (n < 2) return 0;
  static const int gap[] = {57, 23, 10, 4, 1}; for (int q = 0; q < 5; q++) for (int g = gap[q], i = g; i < n; i++) { VI e = v[i]; int k = i; while (k >= g && (v[k - g].v > e.v || (v[k - g].v == e.v && v[k - g].i > e.i))) { v[k] = v[k - g]; k -= g; } v[k] = e; }
  for (int i = 0; i < n;) { int k = i; while (k + 1 < n && v[k + 1].v == v[i].v) k++; f q = (.5f * (i + k) + .5f) / n - .5f; for (; i <= k; i++) r[v[i].i] = q; }
  return n; }
static void xrank(const P *p, const f *x, f *o, VI *v, f *r) { L T = p->T; for (L i = 0; i < T * p->N; i++) o[i] = NAN;
  for (L t = 0; t < T; t++) { SKIP(t) int a = p->off[t], m = p->off[t + 1] - a; if (rankday(p, t, x, v, r)) for (int j = 0; j < m; j++) o[(L)p->ui[a + j] * T + t] = r[j]; } }

// prog: n triples (op, a, b). Returns a malloc'd score panel [N][T]
static f *evalp(const P *p, const int *g, int n) {
  L T = p->T, N = p->N, Z = T * N; const f *st[16]; f *own[16]; int s = 0; VI *v = malloc(sizeof(VI) * N); f *r = malloc(sizeof(f) * N), *r2 = malloc(sizeof(f) * N);
#define PUSH(q, w) { st[s] = q; own[s++] = w; }
#define DROP { s--; if (own[s]) free(own[s]); }
  for (int k = 0; k < n; k++) { int op = g[3 * k], a = g[3 * k + 1], b = g[3 * k + 2];
    if (op == TERM) { PUSH(p->X + (L)a * Z, NULL) continue; }
    f *o = malloc(sizeof(f) * Z);
    if (op <= SKEW || op == MAXR || op == MINR) { for (L i = 0; i < N; i++) ts1(op, a, T, st[s - 1] + i * T, o + i * T); DROP }
    else if (op == CORR || op == BETA) { for (L i = 0; i < N; i++) ts2(op, a, T, st[s - 2] + i * T, st[s - 1] + i * T, o + i * T); DROP DROP }
    else if (op == ADD || op == SUB || op == MUL || op == GATE) { const f *x = st[s - 2], *y = st[s - 1];
      if (op == ADD) for (L i = 0; i < Z; i++) o[i] = x[i] + y[i]; else if (op == SUB) for (L i = 0; i < Z; i++) o[i] = x[i] - y[i];
      else if (op == MUL) for (L i = 0; i < Z; i++) o[i] = x[i] * y[i]; else for (L i = 0; i < Z; i++) o[i] = isnan(y[i]) ? NAN : y[i] > 0 ? x[i] : 0; DROP DROP }
    else if (op == RANK) { xrank(p, st[s - 1], o, v, r); DROP }
    else if (op == NEU) { const f *x = st[s - 1], *y = p->X + (L)a * Z; for (L i = 0; i < Z; i++) o[i] = NAN;      // rank, less what the rank of factor a explains that day
      for (L t = 0; t < T; t++) { SKIP(t) int q = p->off[t], m = p->off[t + 1] - q; if (rankday(p, t, x, v, r) < 5) continue; rankday(p, t, y, v, r2); double sx = 0, sy = 0, xy = 0, yy = 0; int c = 0;
        for (int j = 0; j < m; j++) if (!isnan(r[j]) && !isnan(r2[j])) { sx += r[j]; sy += r2[j]; xy += r[j] * r2[j]; yy += r2[j] * r2[j]; c++; }
        double bb = c > 5 ? (xy - sx * sy / c) / (yy - sy * sy / c + 1e-9) : 0; for (int j = 0; j < m; j++) if (!isnan(r[j])) o[(L)p->ui[q + j] * T + t] = r[j] - (isnan(r2[j]) ? 0 : bb * r2[j]); } DROP }
    else if (op == NEUK) { const f *x = st[s - 1]; for (L i = 0; i < Z; i++) o[i] = NAN; f *q3 = malloc(sizeof(f) * N * b);          // the same against b factors at once (terminals a..a+b-1), missing factor = 0
      for (L t = 0; t < T; t++) { SKIP(t) int q = p->off[t], m = p->off[t + 1] - q; if (rankday(p, t, x, v, r) < 12) continue; double A[8][9] = {{0}}; int d = b + 1;
        for (int k2 = 0; k2 < b; k2++) { rankday(p, t, p->X + (L)(a + k2) * Z, v, q3 + k2 * N); for (int j = 0; j < m; j++) if (isnan(q3[k2 * N + j])) q3[k2 * N + j] = 0; }
        for (int j = 0; j < m; j++) if (!isnan(r[j])) { double h[8]; h[0] = 1; for (int k2 = 0; k2 < b; k2++) h[k2 + 1] = q3[k2 * N + j]; for (int y = 0; y < d; y++) { for (int w = 0; w < d; w++) A[y][w] += h[y] * h[w]; A[y][d] += h[y] * r[j]; } }
        for (int y = 0; y < d; y++) { A[y][y] += 1e-6; for (int w = y + 1; w < d; w++) { double e = A[w][y] / A[y][y]; for (int u = y; u <= d; u++) A[w][u] -= e * A[y][u]; } }
        double c[8]; for (int y = d - 1; y >= 0; y--) { c[y] = A[y][d]; for (int w = y + 1; w < d; w++) c[y] -= A[y][w] * c[w]; c[y] /= A[y][y]; }
        for (int j = 0; j < m; j++) if (!isnan(r[j])) { double e = r[j] - c[0]; for (int k2 = 0; k2 < b; k2++) e -= c[k2 + 1] * q3[k2 * N + j]; o[(L)p->ui[q + j] * T + t] = e; } }
      free(q3); DROP }
    else if (op == SOFF || op == SFLIP) { const f *x = st[s - 1], *q = p->state + (L)a * T; for (L i = 0; i < N; i++) for (L t = 0; t < T; t++) { f e = q[t]; if (b) e = 1 - e; o[i * T + t] = isnan(e) ? NAN : e > .5f ? x[i * T + t] : op == SOFF ? 0 * x[i * T + t] : -x[i * T + t]; } DROP }
    else if (op == SPICK) { const f *x = st[s - 2], *y = st[s - 1], *q = p->state + (L)a * T; for (L i = 0; i < N; i++) for (L t = 0; t < T; t++) o[i * T + t] = isnan(q[t]) ? NAN : q[t] > .5f ? x[i * T + t] : y[i * T + t]; DROP DROP }
    else { const f *x = st[s - 1]; for (L i = 0; i < Z; i++) o[i] = op == ABS ? fabsf(x[i]) : -x[i]; DROP }
    PUSH(o, o) }
  f *z = own[0]; if (!z) { z = malloc(sizeof(f) * Z); memcpy(z, st[0], sizeof(f) * Z); } free(v); free(r); free(r2); return z; }

// score -> day targets w[t][coin]. mode 0: long and short halves by rank / vol. mode 1: each coin on its own sign, may be net long or short. mode 2: long-only top K. mode 3: top and bottom fifth. mode 4: best kk% equally, less every member equally (long-only stock picking against the pool)
static void target(const P *p, const f *z, int mode, int kk, f *w) {
  L T = p->T, N = p->N; memset(w, 0, sizeof(f) * T * N); VI *v = malloc(sizeof(VI) * N); f *r = malloc(sizeof(f) * N), *sd = NULL;
  if (mode == 1) { sd = malloc(sizeof(f) * T * N); f *q = malloc(sizeof(f) * T); for (L i = 0; i < N; i++) { for (L t = 0; t < T; t++) q[t] = z[i * T + t] * z[i * T + t]; ts1(MEAN, 720, T, q, sd + i * T); } free(q); }
  for (L t = 0; t < T; t++) { int a = p->off[t], m = p->off[t + 1] - a; f *o = w + t * N; if (t % STEP != PH) { if (t) memcpy(o, o - N, sizeof(f) * N); continue; } if (m < 15) continue;
    if (mode == 1) { double s = 0; for (int j = 0; j < m; j++) s += 1 / p->vol[(L)p->ui[a + j] * T + t]; for (int j = 0; j < m; j++) { L q = (L)p->ui[a + j] * T + t; f y = z[q] / sqrtf(sd[q]); if (isfinite(y)) o[p->ui[a + j]] = tanhf(y) / p->vol[q] / s; } continue; }
    int n = rankday(p, t, z, v, r); if (n < 12) continue; if (v[0].v == v[n - 1].v && mode != 5) continue;
    if (mode == 2) { int k = 0; for (int i = n - 1; i >= 0 && k < kk; i--, k++) if (v[i].v > 0 || kk > 0) o[p->ui[a + v[i].i]] = 1.f / kk; continue; }
    if (mode == 5) { int k = 0; for (int i = n - 1; i >= 0 && k < kk && v[i].v > 0; i--, k++) o[p->ui[a + v[i].i]] = 1.f / kk; continue; }   // long-only, cash where no score is above zero
    if (mode == 4) { int k = (int)(m * kk / 100.); if (k < 3) k = 3; for (int j = 0; j < m; j++) o[p->ui[a + j]] = -1.f / m; for (int i = n - 1; i >= 0 && i >= n - k; i--) o[p->ui[a + v[i].i]] += 1.f / k; continue; }
    double l = 0, s = 0; for (int j = 0; j < m; j++) { if (isnan(r[j])) continue; f y = r[j]; if (mode == 3) y = y > .3f ? 1 : y < -.3f ? -1 : 0; y /= p->vol[(L)p->ui[a + j] * T + t]; r[j] = y; if (y > 0) l += y; else s -= y; }
    if (l > 0 && s > 0) for (int j = 0; j < m; j++) if (!isnan(r[j])) o[p->ui[a + j]] = r[j] > 0 ? .5 * r[j] / l : .5 * r[j] / s; }
  free(v); free(r); if (sd) free(sd); }
// running mean over H days, in place on [T][N]
static void hold(L T, L N, int H, f *w) { if (H < 2) return; double *s = calloc(N, 8); f *b = calloc(N * H, sizeof(f));
  for (L t = 0; t < T; t++) { f *q = b + (t % H) * N, *o = w + t * N; for (L i = 0; i < N; i++) { s[i] += (double)o[i] - q[i]; q[i] = o[i]; o[i] = fabs(s[i]) < 1e-9 ? 0 : s[i] / H; } } free(s); free(b); }

// one formula: gross[T], cost[T], and rnd[R][T/5+1] = weekly gross on shuffled returns
void score(const P *p, const int *g, int n, int mode, int kk, int H, f *gross, f *cost, f *rnd) {
  L T = p->T, N = p->N; f *z = evalp(p, g, n), *w = malloc(sizeof(f) * T * N); target(p, z, mode, kk, w); free(z); hold(T, N, H, w); gross[0] = cost[0] = 0;
  for (L t = 0; t + 1 < T; t++) { const f *o = w + t * N, *q = t ? o - N : NULL; double a = 0, c = 0; for (L i = 0; i < N; i++) { if (o[i] != 0) a += o[i] * p->net[i * T + t + 1]; f e = o[i] - (q ? q[i] : 0); if (e != 0) c += p->buy ? (e > 0 ? e * p->buy[i * T + t] : -e * p->sell[i * T + t]) : fabsf(e) * p->side[i]; }
    gross[t + 1] = a; cost[t + 1] = c;
    if (rnd) for (L r = 0; r < p->R; r++) { const int *pm = p->perm + r * N * (T / 91 + 1) + (t / 91) * N; double b = 0; for (L i = 0; i < N; i++) if (o[i] != 0 && pm[i] >= 0) b += o[i] * p->vol[i * T + t] * p->znet[(L)pm[i] * T + t + 1]; rnd[r * (T / 5 + 1) + (t + 1) / 5] += b; } }
  free(w); }
// add coef[t] * weights of one formula to acc[T][N]
void addw(const P *p, const int *g, int n, int mode, int kk, int H, const f *coef, f *acc) {
  L T = p->T, N = p->N; f *z = evalp(p, g, n), *w = malloc(sizeof(f) * T * N); target(p, z, mode, kk, w); free(z); hold(T, N, H, w);
  for (L t = 0; t < T; t++) if (coef[t] != 0) { f c = coef[t], *o = acc + t * N; const f *q = w + t * N; for (L i = 0; i < N; i++) o[i] += c * q[i]; } free(w); }
void raw(const P *p, const int *g, int n, f *out) { f *z = evalp(p, g, n); memcpy(out, z, sizeof(f) * p->T * p->N); free(z); }
// one formula into B books at once: coef[B][T], acc[B][T][N]
void addmany(const P *p, const int *g, int n, int mode, int kk, int H, L B, const f *coef, f *acc) {
  L T = p->T, N = p->N; f *z = evalp(p, g, n), *w = malloc(sizeof(f) * T * N); target(p, z, mode, kk, w); free(z); hold(T, N, H, w);
  for (L b = 0; b < B; b++) for (L t = 0; t < T; t++) { f c = coef[b * T + t]; if (c == 0) continue; f *o = acc + (b * T + t) * N; const f *q = w + t * N; for (L i = 0; i < N; i++) o[i] += c * q[i]; } free(w); }
// a real account: hold positions, trade toward the target of row t-1-lag at the open of t every `every` hours, only what is outside the band, pay for each trade, let positions drift
void sim(L T, L N, const f *W, const f *ret, const f *net, const f *side, double band, int edge, int every, int phase, double k, int lag, L a, L b, f *out, f *turn) {
  double *p = calloc(N, 8);
  for (L t = a; t < b; t++) { double c = 0, tr = 0, g = 0, q = 0;
    if (t - 1 - lag >= 0 && (t % every) == phase) { const f *w = W + (t - 1 - lag) * N;
      for (L i = 0; i < N; i++) { double d = w[i] - p[i], e = fabs(d); if (e < 1e-9) continue; if (fabsf(w[i]) > 1e-7) { if (e <= band) continue; if (edge) d -= d > 0 ? band : -band; } p[i] += d; c += k * fabs(d) * side[i]; tr += fabs(d); } }
    for (L i = 0; i < N; i++) if (p[i] != 0) { g += p[i] * net[i * T + t]; q += p[i] * ret[i * T + t]; }
    out[t] = g - c; turn[t] = tr; double e = 1 + g - c; for (L i = 0; i < N; i++) if (p[i] != 0) p[i] *= (1 + ret[i * T + t]) / e; (void)q; }
  free(p); }
