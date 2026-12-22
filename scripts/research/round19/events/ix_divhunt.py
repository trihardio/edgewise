"""Dividend anticipation: a stock that went ex with a big dividend about a year ago is bought weeks before the anniversary and sold at the last cum-date close
(the ex-date is public by then) or after `cap` sessions. Only last year's payment and today's price are used."""
import ix, numpy as np, pandas as pd
DV = pd.read_parquet(ix.ROOT / "scripts/research/round14/w1_idx_bear/cache/divs.parquet", columns=["day", "sym", "dividend", "close_raw"]); DV = DV[DV.dividend > 0].copy(); DV["code"] = DV.sym.str.replace("IDX:", ""); DV["day"] = pd.to_datetime(DV.day).astype("datetime64[ns]")
def events(m, before, ymin, minval=1e9, ymax=.6):
    D = m["C"].index; cols = {c: j for j, c in enumerate(m["C"].columns)}; R = m["close"].ffill().values; V = m["val20"].values; out = []
    for c, g in DV.groupby("code"):
        if c not in cols: continue
        j = cols[c]; ex = g.day.values
        for d, a in zip(g.day, g.dividend):
            t = d + pd.Timedelta(days=364 - before); i = D.searchsorted(t, "left")
            if i >= len(D) - 1 or i < 25 or D[i] - t > pd.Timedelta("20D"): continue
            f = m["facc"][i, j] / m["facc"][min(max(D.searchsorted(d), 0), len(D) - 1), j] if "facc" in m else 1.0
            y = a * f / R[i - 1, j] if R[i - 1, j] > 0 else 0
            if not (ymin <= y <= ymax) or not V[i - 1, j] >= minval: continue
            nx = ex[(ex > D[i].to_datetime64()) & (ex < (D[i] + pd.Timedelta("120D")).to_datetime64())]; e = D.searchsorted(pd.Timestamp(nx[0])) if len(nx) else 10 ** 6
            out.append((c, i, e, y))
    z = pd.DataFrame(out, columns=["code", "i", "ex", "y"]).sort_values(["code", "i"]); return z[~((z.code == z.code.shift()) & (z.i - z.i.shift() < 30))]
def trades(m, z, cap=60, stay=0):
    D = m["C"].index; cols = {c: j for j, c in enumerate(m["C"].columns)}; O, C, tr, lu, A = (m[k].values for k in ("O", "C", "traded", "lock_up", "adj")); mk = np.concatenate([[1], np.cumprod(1 + m["mkt"].values)]); R = []
    for r in z.itertuples():
        i, j = r.i, cols[r.code]
        if not tr[i, j] or lu[i, j] or not np.isfinite(O[i, j]): continue
        o = min(r.ex - 1 + stay, i + cap, len(D) - 1)
        if o <= i: continue
        while o < len(D) - 1 and not tr[o, j]: o += 1
        tk = lambda p, k: ix.tick(p / A[k, j]) * A[k, j]; b = (O[i, j] + tk(O[i, j], i)) * 1.0015; s = (C[o, j] - tk(C[o, j], o)) * .9975; R.append((r.code, D[i], D[o], o - i, r.y, r.ex < 10 ** 6, s / b - 1, mk[o + 1] / mk[i] - 1))
    return pd.DataFrame(R, columns=["code", "d", "out", "held", "y", "paid", "ret", "mkt"])
def prep(m):
    if "fac" in m: m["facc"] = m["fac"].cumprod().values
    return m
def line(n, t):
    a = t.ret - t.mkt; g = a.groupby(t.d.dt.to_period("W")).mean(); print(f"{n} n{len(t)} weeks{len(g)} held {t.held.mean():.0f} paid {t.paid.mean()*100:.0f}% ret {t.ret.mean()*100:+.1f} med {t.ret.median()*100:+.1f} win {(t.ret>0).mean()*100:.0f}% excess {a.mean()*100:+.1f} t{g.mean()/g.std()*len(g)**.5:.1f}", (t.ret.groupby(t.d.dt.year).mean() * 100).round(1).to_dict())
if __name__ == "__main__":
    for tag, m in (("2020+", prep(ix.load())), ("2006-19", ix.load_long("2020-01-02"))):
        for ymin in (.05, .08, .1):
            for b in (60, 45, 30, 20): line(f"{tag} yield>{ymin} {b}d before", trades(m, events(m, b, ymin)))
