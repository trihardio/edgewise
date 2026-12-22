#include <math.h>
/* One short trade on hourly bars. b[n][7]: hour, open, high, low, close, quote volume, funding rate at the start of the hour.
   Entry at the open of bar i. Stop by touch, stop checked before target inside a bar, break-even stop from the next bar.
   k1/f1: first target in R and fraction off; k2: last target (0 = none); be: move stop to entry after the first target;
   trail: ATR-free trailing stop at trail*d above the lowest low so far (0 = none).
   tf 4: until the stop has moved it is judged on 4-hour closes and filled at the next open, with a hard touch stop at 3R.
   Per unit of entry notional: pnl[day] cash result that day, val[day] short value left at day end. Returns days used. */
int trade(const double *b, long n, long i, double d, double k1, double f1, double k2, int be, double trail, int maxd,
          double cost, double extra, int tf, double *pnl, double *val, double *out) {
  double E = b[i*7+1], stop = E*(1+d), left = 1, cash = 0, prev = 0, lo = E; int hit1 = (f1 <= 0), flag = 0, moved = 0, day0 = (int)floor(b[i*7]/24), last = 0;
  for (int k = 0; k <= maxd; k++) pnl[k] = val[k] = 0;
  cash = -cost; double px = E; long j;
  for (j = i; j < n; j++) {
    const double *r = b + j*7; int dd = (int)floor(r[0]/24) - day0;
    while (last < dd && last < maxd) { double eq = cash + left*(1 - px/E); pnl[last] = eq - prev; prev = eq; val[last] = left*px/E; last++; }
    if (j > i) cash += r[6]*left*r[1]/E;
    if (dd >= maxd) { cash += left*(1 - r[1]/E) - left*cost*r[1]/E; left = 0; px = r[1]; break; }
    if (flag) { cash += left*(1 - r[1]/E) - left*cost*r[1]/E; left = 0; px = r[1]; break; }
    double lv = (tf == 1 || moved) ? stop : E*(1+3*d);
    if (r[2] >= lv) { double x = (r[1] > lv ? r[1] : lv)*(1+extra); cash += left*(1 - x/E) - left*cost*x/E; left = 0; px = x; break; }
    if (!hit1 && r[3] <= E*(1 - k1*d)) { double x = E*(1-k1*d); if (r[1] < x && j > i) x = r[1]; cash += f1*(1 - x/E) - f1*cost*x/E; left -= f1; hit1 = 1; if (be) { stop = E; moved = 1; } }
    if (k2 > 0 && r[3] <= E*(1 - k2*d)) { double x = E*(1-k2*d); if (r[1] < x && j > i) x = r[1]; cash += left*(1 - x/E) - left*cost*x/E; left = 0; px = x; break; }
    if (left <= 1e-12) { px = r[4]; break; }
    if (r[3] < lo) lo = r[3];
    if (trail > 0 && lo*(1+trail*d) < stop) stop = lo*(1+trail*d);
    px = r[4];
    if (tf > 1 && !moved && ((long)r[0]%24+1)%tf == 0 && r[4] > stop) flag = 1;
  }
  if (last > maxd) last = maxd;
  double eq = cash + left*(1 - px/E); pnl[last] += eq - prev; val[last] = left*px/E;
  out[0] = eq; out[1] = eq/d; out[2] = (j < n ? b[j*7] : b[(n-1)*7]); out[3] = (left > 0);
  return last + 1;
}
