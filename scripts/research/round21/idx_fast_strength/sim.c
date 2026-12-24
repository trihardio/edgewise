// One long-only IDX cash account shared by several sleeves (rule books). Decide at the close of t, trade at the open of t+1 (+lag).
// Prices are total return; R is the quoted price for lots; tick is one tick as a share of price; z = equity / cap keeps lots and the volume
// limit at a constant account size, so growth in the past does not shrink today's result.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
typedef struct { int s, j, tin, seen, sell, left, tcap; double sh, paid, got, stop, hi, trail, slot, e0, w0; } Pos;
typedef struct { int s, j, rk, t; float v; double slot; } Ord;
typedef struct { // same order as FIELDS in lib.py
  long T, N, S, t0, lag, tr_n, uniq, trim, seed;
  double cap, k, adv, sadv, smax, gmax, cmax, imp, pskip, bdd, bmul, pband, pc, minfill, wcap, maxnew;
  const float *O, *H, *L, *C, *R, *tick, *v20, *a14, *r; const u8 *ara, *nosell, *tr; const short *grp;
  const float *const *score; const u8 *const *ex; const float *const *mult; // per sleeve, mult may be NULL
  const int *K; const double *wt, *stop, *trail, *tcap;                     // S x T
  const double *rate, *pshare, *pret, *expo;                                // T; expo: most of equity that may be invested
  double *eq, *inv, *turn, *npos, *gold; double *trades; long maxtr; float *wout; const double *wscale; const float *W; double band, minw;
} A;
static int cmp(const void *a, const void *b) { const Ord *x = a, *y = b; if (x->rk != y->rk) return x->rk - y->rk; return x->s - y->s; }
static double hsh(unsigned long x) { x ^= x >> 33; x *= 0xff51afd7ed558ccdUL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53UL; x ^= x >> 33; return (x >> 11) * (1.0 / 9007199254740992.0); }
#define AT(x, t, j) (q->x[(long)(t) * q->N + (j)])
// market impact as a share of price: imp x daily range x square root of the share of a day's value traded
static double slip(const A *q, int t, int j, double v) { double a = AT(a14, t - 1, j) / AT(C, t - 1, j), d = AT(v20, t - 1, j); if (!(a == a)) a = .05; if (!(d > 0)) d = 1e8; double x = q->imp * a * sqrt(v / d); return x > .2 ? .2 : x; }
static double corr(const A *q, int t, int a, int b) { double sa = 0, sb = 0, saa = 0, sbb = 0, sab = 0; int n = 60; if (t < n) return 0;
  for (int u = t - n + 1; u <= t; u++) { double x = AT(r, u, a), y = AT(r, u, b); sa += x; sb += y; saa += x * x; sbb += y * y; sab += x * y; }
  double va = saa - sa * sa / n, vb = sbb - sb * sb / n; return va > 0 && vb > 0 ? (sab - sa * sb / n) / sqrt(va * vb) : 0; }

long run(const A *q) {
  static Pos P[512]; static Ord Q[8][2048]; int nq[8] = {0}; long np = 0, nt = 0; double cash = q->cap, gold = 0, e0 = q->cap, peak = q->cap; double sf = 1 - q->k * .0025, bf = 1 + q->k * .0015;
  int S = q->S; double *day = calloc(q->N, sizeof(double)); int cnt[64];
#define BOOK(p, why, t) if (nt < q->maxtr) { double *o = q->trades + nt * 8; o[0] = p.s; o[1] = p.j; o[2] = p.tin; o[3] = t; o[4] = p.paid; o[5] = p.got; o[6] = p.e0; o[7] = why; nt++; }
  for (int t = q->t0; t < q->T; t++) {
    double z = e0 / q->cap, turn = 0; cash *= 1 + q->rate[t]; gold *= 1 + q->pret[t];
    for (int i = 0; i < np; i++) { // sells decided earlier
      Pos *p = &P[i]; if (!p->sell) continue; int j = p->j; double o = AT(O, t, j); if (!(o > 0) || AT(nosell, t, j)) continue;
      double sh = p->sh, val = sh * o; if (q->sadv > 0) { double lim = q->sadv * z * AT(v20, t - 1, j); if (val > lim && lim > 0) sh = p->sh * lim / val; }
      double im = q->imp > 0 ? slip(q, t, j, (sh * o) / z) : 0; double g = sh * o * (1 - q->k * AT(tick, t, j) - im) * sf; cash += g; p->got += g; turn += g; p->sh -= sh;
      if (p->sh * o < 1e-6 * e0) { BOOK((*p), p->sell, t); P[i] = P[--np]; i--; } }
    if (q->trim) { double mv = 0; for (int i = 0; i < np; i++) mv += P[i].sh * AT(C, t - 1, P[i].j); double ex = q->expo[t - 1]; if (mv > (ex + .05) * e0) { double f = 1 - ex * e0 / mv; for (int i = 0; i < np; i++) { Pos *p = &P[i]; int j = p->j; double o = AT(O, t, j); if (!(o > 0) || AT(nosell, t, j)) continue; double g = p->sh * f * o * (1 - q->k * AT(tick, t, j)) * sf; cash += g; p->got += g; turn += g; p->sh *= 1 - f; } } }
    if (q->wcap < 1) for (int i = 0; i < np; i++) { int j = P[i].j; double x = 0, o = AT(O, t, j), c = AT(C, t - 1, j); for (int h = 0; h < np; h++) if (P[h].j == j) x += P[h].sh * c; if (!(x > q->wcap * e0 * 1.1) || !(o > 0) || AT(nosell, t, j)) continue;
      double f = 1 - q->wcap * e0 / x; if (q->sadv > 0) { double lim = q->sadv * z * AT(v20, t - 1, j) / (x * f); if (lim < 1) f *= lim; } for (int h = 0; h < np; h++) if (P[h].j == j) { double g = P[h].sh * f * o * (1 - q->k * AT(tick, t, j)) * sf; cash += g; P[h].got += g; turn += g; P[h].sh *= 1 - f; } }
    int d = t - 1 - q->lag, b = ((d % 8) + 8) % 8; memset(day, 0, q->N * sizeof(double)); memset(cnt, 0, sizeof cnt); double mv = 0;
    for (int i = 0; i < np; i++) { cnt[P[i].s]++; mv += P[i].sh * AT(C, t - 1, P[i].j); }
    for (int pass = 0; pass < 2; pass++) { // later slices of holdings first, then new names
      int n = pass ? nq[b] : np;
      for (int i = 0; i < n; i++) {
        int j, s; double slot; Pos *p = 0;
        if (!pass) { p = &P[i]; if (p->left <= 0 || p->sell || p->tin == t) continue; if (AT(ex[p->s], t - 1, p->j)) continue; j = p->j; s = p->s; slot = p->slot * e0; }
        else { Ord *o = &Q[b][i]; j = o->j; s = o->s; slot = o->slot * e0; if (cnt[s] >= q->K[(long)s * q->T + t - 1]) continue; int have = 0; for (int h = 0; h < np; h++) if (P[h].j == j && (P[h].s == s || q->uniq)) have = 1; if (have) continue;
          if (q->pskip > 0 && hsh((unsigned long)d * 1000003UL + j * 7919UL + s * 104729UL + q->seed * 15485863UL) < q->pskip) continue; }
        double o = AT(O, t, j); if (!(o > 0) || AT(ara, t, j)) continue; double part = slot / q->tr_n;
        double room = q->expo[t - 1] * e0 - mv; if (part > room) part = room; if (part > cash + gold) part = cash + gold;
        double vl = q->adv * z * AT(v20, t - 1, j) - day[j]; if (part > vl) part = vl;
        if (q->smax < 1) { double x = 0; for (int h = 0; h < np; h++) if (P[h].j == j) x += P[h].sh * AT(C, t - 1, j); if (part > q->smax * e0 - x) part = q->smax * e0 - x; }
        double R = AT(R, t - 1, j); if (!(R > 0)) R = AT(R, t, j); double lot = 100 * z * R; part = floor(part / lot) * lot; if (!(part > q->minfill * slot / q->tr_n)) continue;
        double im = q->imp > 0 ? slip(q, t, j, (part) / z) : 0; double sh = part / (o * (1 + q->k * AT(tick, t, j) + im) * bf);
        if (part > cash) { double x = part - cash; gold -= x; cash += x * (1 - q->pc * q->k); if (part > cash) { sh *= cash / part; part = cash; } }
        cash -= part; turn += part; day[j] += part; mv += part;
        if (pass) { if (np >= 512) continue; long y = (long)s * q->T + d; p = &P[np++]; memset(p, 0, sizeof *p); p->s = s; p->j = j; p->tin = t; p->seen = t; p->slot = slot / e0; p->left = q->tr_n - 1; p->stop = q->stop[y] > 0 ? o - q->stop[y] * AT(a14, d, j) : 0; p->trail = q->trail[y]; p->tcap = (int)q->tcap[y]; p->hi = 0; p->e0 = e0; cnt[s]++; }
        else p->left--;
        p->sh += sh; p->paid += part; } }
    mv = 0;
    for (int i = 0; i < np; i++) { // stops in the day, dead names, marks
      Pos *p = &P[i]; int j = p->j;
      if (AT(tr, t, j)) { p->seen = t;
        if (p->stop > 0 && AT(L, t, j) <= p->stop && !p->sell) { if (AT(nosell, t, j)) p->sell = 2; else { double o = AT(O, t, j), x = p->stop; if (p->tin < t && o > 0 && o < x) x = o; double g = p->sh * x * (1 - q->k * AT(tick, t, j)) * sf; cash += g; turn += g; p->got += g; BOOK((*p), 2, t); P[i] = P[--np]; i--; continue; } } }
      else if (t - p->seen >= 60) { double g = .5 * p->sh * AT(C, t - 60 > 0 ? t : t, j); if (!(g == g)) g = 0; cash += g; p->got += g; BOOK((*p), 3, t); P[i] = P[--np]; i--; continue; }
      double c = AT(C, t, j); if (c == c) { p->w0 = c; if (c > p->hi) p->hi = c; } mv += p->sh * p->w0; }
    double idle = cash + gold, want = q->pshare[t] * idle; if (fabs(want - gold) > q->pband * e0 || (q->pshare[t] == 0 && gold > 0)) { double x = want - gold; cash -= x + fabs(x) * q->pc * q->k; gold = want; }
    e0 = cash + gold + mv; q->eq[t] = e0; q->inv[t] = mv / e0; q->turn[t] = turn / e0; q->npos[t] = np; q->gold[t] = gold / e0; if (e0 > peak) peak = e0;
    if (q->wout) for (int i = 0; i < np; i++) q->wout[(long)t * q->N + P[i].j] += (float)(q->wscale[t] * P[i].sh * P[i].w0 / e0);
    // decisions at this close
    memset(cnt, 0, sizeof cnt);
    for (int i = 0; i < np; i++) { Pos *p = &P[i]; int j = p->j; double c = p->w0; if (!p->sell) { if (AT(ex[p->s], t, j)) p->sell = 1; else if (p->trail > 0 && c < p->hi * (1 - p->trail)) p->sell = 4; else if (p->tcap > 0 && t - p->tin >= p->tcap - 1) p->sell = 5; } if (!p->sell) cnt[p->s]++; }
    int me = t % 8; nq[me] = 0; double br = q->bdd > 0 && e0 < peak * (1 - q->bdd) ? q->bmul : 1;
    double *gw = q->grp && q->gmax < 1 ? calloc(4096, sizeof(double)) : 0; if (gw) for (int i = 0; i < np; i++) if (!P[i].sell) gw[AT(grp, t, P[i].j)] += P[i].sh * P[i].w0 / e0;
    for (int s = 0; s < S; s++) {
      long y = (long)s * q->T + t; int room = q->K[y] - cnt[s], full = room; if (q->maxnew > 0 && room > q->maxnew) room = q->maxnew; int r0 = room; if (room <= 0 || q->wt[y] <= 0) continue; const float *sc = q->score[s] + (long)t * q->N; static Ord cand[4096]; int nc = 0;
      for (int j = 0; j < q->N; j++) if (sc[j] == sc[j] && !AT(ex[s], t, j)) { int have = 0; for (int i = 0; i < np; i++) if (P[i].j == j && (P[i].s == s || (q->uniq && !P[i].sell))) have = 1; if (!have) { cand[nc].j = j; cand[nc].v = sc[j]; nc++; } }
      for (int a = 0; a < nc && a < 400 && room > 0; a++) { int m = a; for (int c = a + 1; c < nc; c++) if (cand[c].v > cand[m].v) m = c; Ord x = cand[m]; cand[m] = cand[a]; cand[a] = x; int j = x.j;
        double slot = q->wt[y] / q->K[y] * br * (q->mult[s] ? q->mult[s][(long)t * q->N + j] : 1); if (!(slot > 0)) continue; int dup = 0; if (q->uniq) for (int h = 0; h < nq[me]; h++) if (Q[me][h].j == j) dup = 1; if (dup) continue;
        if (gw && gw[AT(grp, t, j)] + slot > q->gmax + 1e-9) continue;
        if (q->cmax < 1) { double c = 0; int n = 0; for (int i = 0; i < np; i++) if (!P[i].sell && P[i].j != j) { double w = corr(q, t, j, P[i].j); c = w > c ? w : c; n++; } for (int h = 0; h < nq[me]; h++) if (Q[me][h].j != j) { double w = corr(q, t, j, Q[me][h].j); c = w > c ? w : c; } if (c > q->cmax) continue; }
        if (nq[me] < 2048) { Ord *o = &Q[me][nq[me]++]; o->s = s; o->j = j; o->rk = r0 - room; (void)full; o->t = t; o->slot = slot; if (gw) gw[AT(grp, t, j)] += slot; room--; } } }
    qsort(Q[me], nq[me], sizeof(Ord), cmp); if (gw) free(gw); }
  for (int i = 0; i < np; i++) { P[i].got += P[i].sh * P[i].w0; BOOK(P[i], 9, q->T - 1); }
  free(day); return nt; }
#include "vote.c"
