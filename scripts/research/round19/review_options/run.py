"""Independent rebuild, step 3: signal x structures -> daily equity. Imported by the stress scripts."""
import pickle
from pathlib import Path
import numpy as np, pandas as pd
from extract import black
R = Path(__file__).resolve().parent; D = R.parent / "options/data"; Y = 365.0
OPEN = True; NL, NS = 7, 6; ISL = {"STR", "SG"}
O, SIG = pickle.load(open(R / "data/mine.pkl", "rb"))
PERP = {c: pd.read_parquet(D / f"perp_{c}.parquet").perp for c in O}
DAYS = pd.date_range("2019-06-28", "2026-12-22", tz="UTC"); 

def paths(cm=1.0, basis="model", spread=1.0):
    """daily P&L of each trade per 1 of notional: dict (c,k,T,fri) -> (day index array, pnl array). Marks 08:00."""
    out = []
    for c in O:
        dv = SIG[c][0]; S8 = PERP[c][PERP[c].index.hour == 8]; S8.index = S8.index.normalize()
        for r in O[c].itertuples():
            live = r.exp > DAYS[-1] + pd.Timedelta(hours=8)
            if live and not OPEN: continue
            days = pd.date_range(r.fri + pd.Timedelta(days=1), min(r.exp.normalize(), DAYS[-1])); n = len(days); S = S8.reindex(days).ffill().values
            iv0 = dv.asof(r.fri); q = (dv.reindex(days).ffill().values / iv0) if np.isfinite(iv0) else np.ones(n); val = np.zeros(n); cost = 0.; fin = 0.; ent = 0.; tot = (r.exp - r.t).total_seconds()
            for cp, K, sd, s, p, hs, fee, dvf, pay, ad in r.legs:
                tau = np.maximum((r.exp - (days + pd.Timedelta(hours=8))).total_seconds().values, 0) / 86400 / Y
                F = S * np.exp(r.b * tau * 86400 * Y / tot); m = np.where(tau > 0, black(F, K, np.maximum(tau, 1e-6), s * np.clip(q, .4, 2.5), cp), 0) * S / r.S0
                val += sd * m; ent += sd * p; cost += cm * (hs * spread + fee); fin += sd * pay - cm * dvf
            pnl_final = fin - ent - cost
            if basis == "print":
                if not np.isfinite(r.print_pnl): continue
                pnl_final = r.print_pnl; cost = fin - ent - pnl_final   # same marks, entry gap booked day one
            cum = val - ent - cost; pnl_final = cum[-1] if live else pnl_final; cum[-1] = pnl_final; out.append((c, r.k, r.T, r.fri, days, np.diff(cum, prepend=0.), pnl_final))
    return out

def book(P, w=None, expo=.5, drop=True, y0=2021, start="2019-07-01", sig=None, w_fun=None, coins=("BTC", "ETH")):
    """returns daily return series from y0, plus trade table"""
    sg = sig or {c: SIG[c][1] for c in O}; f0 = lambda p: (np.clip(2 * (.75 - p), 0, 1), np.clip(2 * (p - .25), 0, 1)); f = w_fun or f0
    ix = pd.Series(range(len(DAYS)), DAYS); tr = []
    for c, k, T, fri, days, pn, tot in P:
        if c not in coins: continue
        p = sg[c].get(fri, np.nan)
        if not np.isfinite(p) or fri < pd.Timestamp(start, tz="UTC"): continue
        L, S = f(p); x = (L / NL if k in ISL else S / NS) * expo * 7 / T
        if x > 0: tr.append((c, k, T, fri, ix[fri], ix[days[0]], pn * x, tot * x, p))
    # structure screen, each January, on weighted daily P&L of both coins to that date
    M = {}
    for c, k, T, fri, a, b, pn, tot, p in tr: M.setdefault((k, T), np.zeros(len(DAYS)))[b:b + len(pn)] += pn
    keep = {}
    for y in range(y0, 2027):
        e = ix.get(pd.Timestamp(f"{y}-01-01", tz="UTC"), 0); keep[y] = {s for s, v in M.items() if not drop or v[:e].mean() > 0}
    eq = np.ones(len(DAYS)); dp = np.zeros(len(DAYS) + 60); byday = {}
    for z in tr:
        if z[3].year >= y0 and (z[1], z[2]) in keep[z[3].year]: byday.setdefault(z[4], []).append(z)
    used = []
    for i in range(1, len(DAYS)):
        eq[i] = eq[i - 1] + dp[i]
        for z in byday.get(i, []): dp[z[5]:z[5] + len(z[6])] += z[6] * eq[i]; used.append((z[0], z[1], z[2], z[3], z[7], z[8]))
    e = pd.Series(eq, DAYS)[f"{y0-1}-12-31":]; return e.pct_change().dropna(), pd.DataFrame(used, columns="c k T fri pnl p".split()), keep

def stat(r):
    e = (1 + r).cumprod(); n = len(r) / 365; w = (1 + r).resample("W-FRI").prod() - 1
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 1), sh=round(r.mean() / r.std() * 365 ** .5, 2), shw=round(w.mean() / w.std() * 52 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                yr={y: round(100 * ((1 + g).prod() - 1), 1) for y, g in r.groupby(r.index.year)})

if __name__ == "__main__":
    P = paths(); r, t, keep = book(P); print("model fill", stat(r)); print({y: sorted({k + str(T) for k, T in ({(a, b) for a, b in LONGSHORT} - v)}) for y, v in keep.items()} if (LONGSHORT := {(a, b) for _, a, b, *_ in P}) else 0)
    r.rename("ret").rename_axis("date").to_csv(R / "data/mine_model.csv")
    print("no structure drop", stat(book(P, drop=False)[0]))
    P2 = paths(cm=2); print("2x costs", stat(book(P2)[0]))
    Q = paths(basis="print"); print("print coverage", round(len(Q) / len(P), 2)); r3, t3, _ = book(Q); print("real prints hi/lo", stat(r3))
    s = {(a[0], a[1], a[2], a[3]) for a in Q}; Pm = [a for a in P if a[:4] in s]; print("same trades, model fill", stat(book(Pm)[0]))
    L = pd.read_csv(R.parent / "options/returns_vol_regime_avg.csv", index_col=0, parse_dates=True).ret; L.index = L.index.tz_localize("UTC"); print("lab file", stat(L))
    j = pd.concat([r, L], axis=1).dropna(); wk = (1 + j).resample("W-FRI").prod() - 1; print("weekly corr", round(wk.corr().iloc[0, 1], 3))
