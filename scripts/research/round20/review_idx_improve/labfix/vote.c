// Included by sim.c. The vote book: one account that follows target weights W (T x N, set at the close), trading at the next open only where the
// holding is more than `band` of equity away from its target, or the target has gone to nil. Same costs, lots, volume limit and price-limit locks.
long runw(const A *q) {
  int N = q->N; double *sh = calloc(N, 8), *last = calloc(N, 8), *paid = calloc(N, 8), *got = calloc(N, 8), *ep = calloc(N, 8); int *seen = calloc(N, sizeof(int)), *tin = calloc(N, sizeof(int)); static Ord cand[8192];
  double cash = q->cap, gold = 0, e0 = q->cap, sf = 1 - q->k * .0025, bf = 1 + q->k * .0015; long nt = 0;
#define BOOKW(j, why, t) if (nt < q->maxtr) { double *o = q->trades + nt * 8; o[0] = 0; o[1] = j; o[2] = tin[j]; o[3] = t; o[4] = paid[j]; o[5] = got[j]; o[6] = ep[j]; o[7] = why; nt++; }
  for (int t = q->t0; t < q->T; t++) {
    double z = e0 / q->cap, turn = 0; cash *= 1 + q->rate[t]; gold *= 1 + q->pret[t]; int d = t - 1 - q->lag; if (d < 0) d = 0; const float *w = q->W + (long)d * N; int nc = 0;
    for (int j = 0; j < N; j++) {
      if (sh[j] <= 0 && !(w[j] > 0)) continue;
      double c = AT(C, t - 1, j); if (!(c == c)) c = last[j];
      double cur = sh[j] * c / e0, g = w[j]; if (g < q->minw && !(sh[j] > 0 && g > .5 * q->minw)) g = 0; if (q->smax < 1 && g > q->smax) g = q->smax;
      if (sh[j] > 0 && (g <= 0 || cur - g > q->band)) {
        double o = AT(O, t, j); if (!(o > 0) || AT(nosell, t, j)) continue;
        double f = g <= 0 ? 1 : 1 - g / cur, val = sh[j] * f * o; if (q->sadv > 0) { double lim = q->sadv * z * AT(v20, t - 1, j); if (val > lim && lim > 0) f *= lim / val; }
        double im = q->imp > 0 ? slip(q, t, j, (sh[j] * f * o) / z) : 0, x = sh[j] * f * o * (1 - q->k * AT(tick, t, j) - im) * sf;
        cash += x; got[j] += x; turn += x; sh[j] *= 1 - f; if (f > .999999) { sh[j] = 0; BOOKW(j, 1, t); } }
      else if (g - cur > q->band && nc < 8192) { cand[nc].j = j; cand[nc].v = g - cur; cand[nc].slot = g - cur; nc++; } }
    double mv = 0; for (int j = 0; j < N; j++) if (sh[j] > 0) { double c = AT(C, t - 1, j); mv += sh[j] * (c == c ? c : last[j]); }
    for (int a = 0; a < nc; a++) { // widest gap first
      int b = a; for (int c = a + 1; c < nc; c++) if (cand[c].v > cand[b].v) b = c; Ord x = cand[b]; cand[b] = cand[a]; cand[a] = x; int j = x.j;
      if (q->pskip > 0 && hsh((unsigned long)(t / 5) * 1000003UL + j * 7919UL + q->seed * 15485863UL) < q->pskip) continue; // a miss lasts up to a week, else the next day repairs it
      double o = AT(O, t, j); if (!(o > 0) || AT(ara, t, j)) continue;
      double part = x.slot * e0, room = q->expo[t - 1] * e0 - mv; if (part > room) part = room; if (part > cash + gold) part = cash + gold; double vl = q->adv * z * AT(v20, t - 1, j); if (part > vl) part = vl;
      double R = AT(R, t - 1, j); if (!(R > 0)) R = AT(R, t, j); double lot = 100 * z * R; part = floor(part / lot) * lot; if (!(part > .2 * q->band * e0) || !(part > 0)) continue;
      double im = q->imp > 0 ? slip(q, t, j, (part) / z) : 0, n = part / (o * (1 + q->k * AT(tick, t, j) + im) * bf);
      if (part > cash) { double y = part - cash; gold -= y; cash += y * (1 - q->pc * q->k); if (part > cash) { n *= cash / part; part = cash; } }
      if (sh[j] <= 0) { tin[j] = t; paid[j] = got[j] = 0; ep[j] = e0; seen[j] = t; } cash -= part; turn += part; paid[j] += part; sh[j] += n; mv += part; }
    mv = 0; int np = 0;
    for (int j = 0; j < N; j++) if (sh[j] > 0) {
      if (AT(tr, t, j)) seen[j] = t; double c = AT(C, t, j); if (c == c) last[j] = c;
      if (t - seen[j] >= 60) { double x = .5 * sh[j] * last[j]; cash += x; got[j] += x; sh[j] = 0; BOOKW(j, 3, t); continue; }
      mv += sh[j] * last[j]; np++; }
    double idle = cash + gold, want = q->pshare[t] * idle; if (fabs(want - gold) > q->pband * e0 || (q->pshare[t] == 0 && gold > 0)) { double x = want - gold; cash -= x + fabs(x) * q->pc * q->k; gold = want; }
    e0 = cash + gold + mv; q->eq[t] = e0; q->inv[t] = mv / e0; q->turn[t] = turn / e0; q->npos[t] = np; q->gold[t] = gold / e0;
    if (q->wout) for (int j = 0; j < N; j++) if (sh[j] > 0) q->wout[(long)t * N + j] = sh[j] * last[j] / e0; }
  for (int j = 0; j < N; j++) if (sh[j] > 0) { got[j] += sh[j] * last[j]; BOOKW(j, 9, q->T - 1); }
  free(sh); free(last); free(paid); free(got); free(ep); free(seen); free(tin); return nt; }
