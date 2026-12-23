"""Do shares of the firms that ship, dig or burn a commodity move before it? Dry-bulk owners and oil (found at 0.6-0.9), then miners, producers, farm suppliers. Is it only the commodity's own trend, or the stock market?"""
import numpy as np, pandas as pd, base as B, net
y = pd.read_parquet(net.D / "yf.parquet"); C = y[[c for c in y if c.endswith("|Close")]]; C.columns = [c[:-6] for c in C]; r = C.pct_change(fill_method=None).clip(-.5, .5)
g = lambda T, k=2: (lambda x: x.mean(axis=1).where(x.notna().sum(axis=1) >= min(k, len(x.columns))))(r[[t for t in T if t in r]])
G = dict(dry=g(["SBLK", "GNK", "DSX", "PANL", "SB", "NMM"]), oilco=g(["XOP", "XLE"], 1), gasco=g(["EQT", "AR", "RRC", "CTRA", "CNX", "EXE"]), cuco=g(["FCX", "SCCO", "TECK"]), goldco=g(["NEM", "AEM", "GDX"]), farm=g(["DE", "MOS", "CF", "NTR", "AGCO"]), spy=r.SPY)
MK = dict(oil=["CRUDE_W", "HEATOIL", "GASOILINE"], gas=["GAS_US"], copper=["COPPER"], prec=["GOLD", "SILVER", "PLAT"], grain=["CORN", "SOYBEAN", "WHEAT"]); L = [x for v in MK.values() for x in v]; b = B.book(L, "2002"); L = list(b.z); MK = {k: [x for x in v if x in L] for k, v in MK.items()}; days = b.z.index
nz = lambda d: (d / d.abs().rolling(500, min_periods=200).mean()).clip(-2, 2); PAIR = [("dry", "oil"), ("oilco", "oil"), ("spy", "oil"), ("gasco", "gas"), ("cuco", "copper"), ("dry", "copper"), ("goldco", "prec"), ("farm", "grain"), ("dry", "grain")]
own = {k: b.z[v].mean(axis=1).cumsum() for k, v in MK.items()}; rows = []; Y = {}
for a, m in PAIR:
    c = G[a].cumsum().reindex(days).ffill(limit=5)
    for n in (10, 21, 63, 126):
        s = nz(c.diff(n)); o = nz(own[m].diff(n)); x, w = G[a].reindex(days).fillna(0) / G[a].reindex(days).rolling(250, min_periods=100).std().shift(1), b.z[MK[m]].mean(axis=1); be = x.rolling(250, min_periods=120).cov(w) / w.rolling(250, min_periods=120).var(); res = nz((x - be.shift(1) * w).where(c.notna()).rolling(n, min_periods=n // 2).sum())
        for nm, f in (("raw", s), ("own trend", o.where(s.notna())), ("less the commodity's own move", res)):
            f = pd.DataFrame({q: f for q in MK[m]}).where(b.live[MK[m]]); f = f.reindex(columns=L); z = B.single(b, f)[MK[m]].mean(axis=1)[s.first_valid_index():]["2007":]
            if nm != "own trend": B.log("lead_shares", f"{a} to {m} {n}d {nm}", z)
            Y[a, m, n, nm] = z; rows.append([a, m, n, nm, B.sr(z), B.sr(z[:"2012"]), B.sr(z["2013":"2019"]), B.sr(z["2020":])])
o = pd.DataFrame(rows, columns="shares market days kind SR to12 13-19 20-26".split()); print(o[o.kind == "raw"].merge(o[o.kind == "own trend"][["shares", "market", "days", "SR"]], on=["shares", "market", "days"], suffixes=("", "_trend")).merge(o[o.kind.str.startswith("less")][["shares", "market", "days", "SR"]], on=["shares", "market", "days"], suffixes=("", "_resid")).drop(columns="kind").round(2).to_string(index=False))
q = pd.DataFrame({"dry": Y["dry", "oil", 63, "raw"], "trend": Y["dry", "oil", 63, "own trend"], "spy": Y["spy", "oil", 63, "raw"]}).dropna(); X = np.c_[q[["trend", "spy"]], np.ones(len(q))]; co, *_ = np.linalg.lstsq(X, q.dry, rcond=None); e = q.dry - X @ co; print("dry to oil 63d: corr", q.corr().iloc[0].round(2).to_dict(), "alpha t", round(co[2] / (e.std() / np.sqrt(len(q))), 2)); print("by year", (q.dry.groupby(q.index.year).sum() / q.dry.std() / np.sqrt(252)).round(1).to_dict())
