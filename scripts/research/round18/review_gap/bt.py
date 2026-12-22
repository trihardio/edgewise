"""My own dollar-ledger rebuild of the crash-gap pair rule (FREEZE.md A). No import from round17. run(D, **options) -> hourly frame, trades."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
WIN = {"sealed": ("2024-01-01", "2026-12-01"), "design": ("2020-09-01", "2024-01-01")}
SPAN = 24


class Data:
    def __init__(self, mode):
        a, _ = {"sealed": ("2023-11-01", 0), "design": ("2020-06-01", 0)}[mode]
        self.mode, self.syms = mode, pd.read_csv(H / f"cache/{mode}_syms.csv").sym.tolist()
        g = lambda k: np.load(H / f"cache/{mode}_{k}.npy")  # noqa: E731
        self.po, self.pc, self.ph, self.so, self.sc, self.fr = (g(k) for k in "po pc ph so sc fr".split())
        self.idx = pd.date_range(a, periods=len(self.po), freq="1h", tz="UTC")
        self.pv, self.sv = self.medvol(g("pq")), self.medvol(g("sq"))
        f = np.cumsum(np.nan_to_num(self.fr).astype(np.float64), 0)
        roll = lambda n: np.vstack([np.full((n, f.shape[1]), np.nan), f[n:] - f[:-n]]) / (n / 24)  # noqa: E731
        self.f7, self.f3 = roll(168), roll(72)
        self.slip = np.array([2e-4 if s in ("BTCUSDT", "ETHUSDT") else 1e-3 for s in self.syms])
        e = pd.read_parquet(H / f"cache/{mode}_ev.parquet")
        e["j"] = e.sym.map({s: j for j, s in enumerate(self.syms)}); e = e.dropna(subset=["j"]); e["j"] = e.j.astype(int)
        t0 = self.idx[0].value // 60_000_000_000
        e["u"] = (e.tmin + 1 - t0) // 60                       # hour that holds the fill minute
        e["born"] = e.tmin - t0 - e.u * 60                      # -1 = decided in the last minute of the hour before
        self.ev = {u: x for u, x in e.sort_values("tmin").groupby("u")}

    @staticmethod
    def medvol(q):
        """Median of the last 30 closed UTC days (7+ days with trades), known from the next midnight on."""
        d = np.nansum(q.reshape(-1, 24, q.shape[1]), 1); d[d == 0] = np.nan
        m = pd.DataFrame(d).rolling(30, min_periods=7).median().shift(1).to_numpy()
        return np.repeat(np.nan_to_num(m), 24, 0)


def run(D, k=1.0, slip=None, hair=.0035, lag=1, crash=True, skip=(), pvmin=5e6, svmin=1e6, eq0=1e5, steps=None, cap=1.35, slots=30, use=.75,
        sfee=.001, pfee=.0005, worst=False, xgap=.002, siglag=0, a=None, b=None, lagp=None, black=(), tick=None):
    """lag / lagp: minutes from the crash minute to the spot / perp fill. siglag: signals that many hours older. steps: sym -> (perp step, min notional).
    tick: (sym, minute of the fill) -> gap really traded (spread and size already in it): used instead of the minute mean, no haircut or slippage on that exit.
    black: UTC days on which no crash exit fills (exchange down). With adl-like cases use lag=6, lagp=1: the short is gone first."""
    slip = D.slip if slip is None else slip
    t0, t1 = D.idx.searchsorted(pd.Timestamp(a or WIN[D.mode][0], tz="UTC")), D.idx.searchsorted(pd.Timestamp(b or WIN[D.mode][1], tz="UTC"))
    t1 = min(t1, len(D.idx))
    can = np.isfinite(D.so) & np.isfinite(D.po)
    ban = np.isin(D.syms, list(skip))
    N = len(D.syms)
    q, s0, p0, sl, pl, cost0, fsum = (np.zeros(N) for _ in range(7)); born = np.zeros(N, int); seen = np.zeros(N, int)
    E, held, rows, tr = eq0, np.zeros(0, int), [], []
    def close(j, S, Pp, when, why, extra=0.0, sli=None):
        nonlocal E
        z = slip[j] if sli is None else sli
        c = k * q[j] * (S * (sfee + z) + Pp * (pfee + z)) + extra * q[j] * S
        E -= c
        n = q[j] * s0[j]
        tr.append((D.idx[born[j]], when, D.syms[j], why, n, p0[j] / s0[j] - 1, Pp / S - 1, fsum[j], q[j] * ((S - s0[j]) - (Pp - p0[j])), cost0[j] + c, Pp / p0[j]))
        q[j] = 0
        return c
    for u in range(t0, t1):
        F = G = C = 0.0
        if len(held):
            h = held; ok = can[u, h]
            fr = np.nan_to_num(D.fr[u, h]); pay = q[h] * fr * np.where(ok, np.nan_to_num(D.po[u, h]), pl[h])
            F += pay.sum(); fsum[h] += pay
            m = h[ok]; S, Pp = D.so[u, m].astype(float), D.po[u, m].astype(float)
            G += (q[m] * ((S - sl[m]) - (Pp - pl[m]))).sum(); sl[m], pl[m] = S, Pp; seen[m] = u
            E += F + G
            v = u - 1 - siglag
            for j in h:
                dead = u - seen[j] > 168
                if can[u, j]:
                    why = "funding" if D.f3[v, j] < -.001 else "120d" if u - born[j] >= 2880 else "cap" if D.pc[u - 1, j] > cap * p0[j] else "end" if u == t1 - 1 else None
                    if why: C += close(j, D.so[u, j] * 1.0, D.po[u, j] * 1.0, D.idx[u], why)
                elif dead or u == t1 - 1: C += close(j, sl[j], pl[j], D.idx[u], "dead")
            held = held[q[held] > 0]
        if len(held) < slots and u < t1 - 1:
            v = u - 1 - siglag
            with np.errstate(invalid="ignore"):
                w = (np.abs(D.pc[v] / D.sc[v] - 1) < xgap) & (D.f7[v] > 0) & (D.f3[v] > 0) & (D.pv[v] >= pvmin) & (D.sv[v] >= svmin) & can[u] & ~ban & (q == 0)
            for j in sorted(np.flatnonzero(w), key=lambda j: -D.f7[v, j])[: slots - len(held)]:
                S, Pp = float(D.so[u, j]), float(D.po[u, j]); n = E * use / slots / S
                if steps is not None:
                    st, mn = steps.get(D.syms[j], (0, 5)); n = np.floor(n / st) * st if st else n
                    if n * Pp < mn: continue
                q[j], s0[j], p0[j], sl[j], pl[j], fsum[j], born[j], seen[j] = n, S, Pp, S, Pp, 0, u, u
                cost0[j] = k * n * (S * (sfee + slip[j]) + Pp * (pfee + slip[j])); E -= cost0[j]; C += cost0[j]
                held = np.append(held, j)
        if crash and len(held) and u in D.ev and str(D.idx[u])[:10] not in black:
            z = D.ev[u]
            for r in z[z.j.isin(held)].itertuples():
                j = r.j
                if q[j] == 0 or (born[j] == u and r.born < 0): continue
                S, Pp = (r.ws, r.wp) if worst else (getattr(r, f"s{lag}"), getattr(r, f"p{lagp or lag}"))
                if not np.isfinite(S + Pp): S, Pp = r.s1, r.p1
                when = D.idx[u] + pd.Timedelta(minutes=r.born + lag); hc, sli = hair, None
                if tick is not None and (D.syms[j], when) in tick: Pp, hc, sli = S * (1 + tick[D.syms[j], when]), 0.0, 0.0
                x = q[j] * ((S - sl[j]) - (Pp - pl[j])); G += x; E += x
                C += close(j, S, Pp, when, "crash", hc, sli)
            held = held[q[held] > 0]
        sv = (q[held] * sl[held]).sum(); hi = np.fmax(np.nan_to_num(D.ph[u, held]), pl[held])
        rows.append((E, F, G, C, len(held), sv, E - sv - (q[held] * (hi - pl[held])).sum(), (q[held] * hi).sum()))
    d = pd.DataFrame(rows, D.idx[t0:t1], columns="E fund gap cost n spot margin_eq short".split())
    return d, pd.DataFrame(tr, columns="t out sym why n g_in g_out fund gap cost ratio".split())


def summ(d, tr, eq0=1e5):
    yrs = len(d) / 8766; dd = (d.E / d.E.cummax() - 1).min(); r = d.E.iloc[-1] / eq0
    day = d.E.resample("D").last().pct_change().dropna()
    prev = d.E.shift(1).fillna(eq0); p = {c: (d[c] / prev).sum() / yrs * 100 for c in ("fund", "gap", "cost")}
    return dict(yr=(r ** (1 / yrs) - 1) * 100, dd=dd * 100, green=(day > 0).mean() * 100, worst=day.min() * 100, fund=p["fund"], gap=p["gap"], cost=p["cost"], pairs=d.n.mean(), trades_yr=len(tr) / yrs,
                crash_yr=(tr.why == "crash").sum() / yrs, win=((tr.fund + tr.gap - tr.cost) > 0).mean() * 100)


def years(d, eq0=1e5):
    y = d.E.groupby(d.index.year).last(); return ((y / y.shift(1).fillna(eq0)) - 1) * 100
