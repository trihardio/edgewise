"""One frozen law on other published numbers: quotes lean too far with the last move. law.py SERIES... ; event = one number, strikes are 'above X'."""
import glob, json, sys, pathlib, numpy as np, pandas as pd
import logit
D = pathlib.Path(__file__).parent; QC = ["t", "ts", "bid", "ask", "bidh", "bidl", "askh", "askl", "pl", "ph", "pm", "vol", "oi"]
fee = lambda P: .07 * P * (1 - P); lg = lambda x: np.log(x.clip(.01, .99) / (1 - x.clip(.01, .99)))


def load(s, since="2000"):
    m = pd.DataFrame([x for f in glob.glob(f"{D}/data/mk/{s}_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]]).drop_duplicates("t"); m = m[m.st.isin(["greater", "greater_or_equal"])].copy()
    m["f"] = pd.to_numeric(m.f, errors="coerce"); m["x"] = pd.to_numeric(m.x.astype(str).str.replace(",", "").str.replace("$", "").str.replace("%", ""), errors="coerce"); m["d"] = pd.to_datetime(m.c, utc=True, format="ISO8601").dt.tz_localize(None).astype("datetime64[s]")
    e = m.groupby("e").agg(d=("d", "max"), x=("x", "median")).dropna().sort_values("d"); e = e[~e.d.dt.date.duplicated(keep="last")]; dx = e.x.diff(); gap = e.d.diff().dt.days; dx[gap > 1.6 * gap.median()] = np.nan
    sd = np.sqrt((dx ** 2).rolling(40, min_periods=8).mean()); e["u1"] = (dx / sd).clip(-3, 3).shift(1); e["sd"] = sd.shift(1); e["y"] = dx; e["x0"] = e.x.shift(1)
    q = pd.read_csv(D / f"data/pk/{s}.tsv", sep="\t", names=QC).drop_duplicates(["t", "ts"]).merge(m[["t", "e", "f", "r"]], on="t").merge(e.drop(columns="x"), left_on="e", right_index=True); q["yes"] = (q.r == "yes") * 1.; q["k"] = ((q.d.astype("int64") - q.ts) / 3600).round().astype(int)
    q = q[q.d >= since].sort_values(["t", "ts"]); g = q.groupby("t"); q["bid1"] = g.bid.shift(-1); q["ask1"] = g.ask.shift(-1); q["vol1"] = g.vol.shift(-1); q["mid"] = (q.bid + q.ask) / 2; q["s"] = s
    print(s, "events", len(e), e.d.min().date(), e.d.max().date(), "quoted", q.e.nunique(), "autocorr of the change", round(e.y.autocorr(1), 2)); return q


def imp(z):
    z = z.sort_values("f"); p = np.minimum.accumulate(z.mid.to_numpy()); x = z.f.to_numpy()
    if len(x) < 3 or p[0] < .7 or p[-1] > .3: return np.nan
    w = -np.diff(p); return (w * (x[1:] + x[:-1]) / 2).sum() / w.sum()


def prep(q, k):
    z = q[(q.k == k) & (q.ask < 1) & (q.bid > 0) & (q.ask - q.bid < .3) & q.u1.notna()].copy(); z["pm"] = lg(z.mid); b = z.mid * (1 - z.mid) * 4; z["z1"] = z.u1 * b
    now, old = [pd.Series({e: imp(g) for e, g in q[(q.k == h) & (q.ask - q.bid < .3)].groupby("e")}, dtype=float) for h in (k, k + 24)]
    z["mv"] = z.e.map(((now - old))) / z.sd; z["mv"] = z.mv.clip(-3, 3); z["z2"] = z.mv.fillna(0) * b; z["im"] = z.e.map(now); return z


def tst(z, v):
    """Miss of the quotes on v: one slope an event, clustered by event, weight in logit units."""
    z = z[z[v].notna()]; w = z.mid * (1 - z.mid); g = pd.DataFrame({"n": (z.yes - z.mid) * z[v], "d": w * z[v] ** 2}).groupby(z.e).sum(); b = g.n.sum() / g.d.sum(); e = g.n - b * g.d; return f"{b:+.3f} t {b * g.d.sum() / np.sqrt((e ** 2).sum()):+.1f} ({len(g)})"


def book(z, P, ed, nxt=False, slip=0.):
    b, k = (z.bid1, z.ask1) if nxt else (z.bid, z.ask); k = k + slip; b = b - slip; C = ["d", "t", "s", "vol1", "mid"]
    ys = (P - z.ask - fee(z.ask) > ed) & (k < 1) & k.notna(); no = (z.bid - P - fee(z.bid) > ed) & (b > 0) & b.notna()
    return pd.concat([z.loc[ys, C].assign(side="yes", c=k[ys] + fee(k[ys]), pay=z.yes[ys]), z.loc[no, C].assign(side="no", c=1 - b[no] + fee(b[no]), pay=1 - z.yes[no])]).sort_values("d")


def walk(z, cols, start, step=4, lam=1.):
    days = np.sort(z.d.unique()); P = pd.Series(np.nan, z.index)
    for i in range(start, len(days), step):
        tr = z[z.d < days[i] - np.timedelta64(1, "D")]; te = z.d.isin(days[i:i + step]); P[te] = logit.prob(logit.fit(tr[cols], tr.yes, lam), z.loc[te, cols])
    return P


def show(n, t):
    if len(t) < 8: return print("   ", n, "few bets", len(t))
    pl = t.pay - t.c; g = pl.groupby(t.d).sum(); print(f"    {n:26s} bets {len(t):4d} events {len(g):3d} {100 * pl.mean():+5.1f}c {100 * pl.sum() / t.c.sum():+5.1f}% t {g.mean() / g.std() * len(g) ** .5:+.1f} win {100 * t.pay.mean():.0f} by year {(100 * pl.groupby(t.d.dt.year).mean()).round(1).to_dict()} yes {100 * pl[t.side == 'yes'].mean():+.1f} no {100 * pl[t.side == 'no'].mean():+.1f}")


if __name__ == "__main__":
    for s in sys.argv[1:]:
        q = load(s); n = q.e.nunique(); start = min(45, n // 3)
        for k in (40, 24, 12, 6, 3, 1):
            z = prep(q, k)
            if z.e.nunique() < 15: print("  ", k, "h: events", z.e.nunique()); continue
            h = z.d.quantile(.5); print(f"  {k} h: rows {len(z)} spread {100 * (z.ask - z.bid).mean():.1f}c | miss on last move {tst(z, 'u1')} halves {tst(z[z.d < h], 'u1')} / {tst(z[z.d >= h], 'u1')} | on the quotes' own last day {tst(z, 'mv')} | plain miss {100 * (z.yes - z.mid).mean():+.1f}c")
            show("blind NO", book(z, pd.Series(-1., z.index), 0.)); show("blind YES", book(z, pd.Series(2., z.index), 0.))
            for nm, c in (("quote only", ["pm"]), ("quote + last move", ["pm", "z1"]), ("quote + both", ["pm", "z1", "z2"])):
                P = walk(z, c, start)
                for ed in (.02,): show(f"{nm}, edge {ed}", book(z[P.notna()], P.dropna(), ed)); show(f"   an hour later", book(z[P.notna()], P.dropna(), ed, True)) if c[-1] == "z1" else None
