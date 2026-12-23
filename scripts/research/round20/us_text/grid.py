"""Rebalance grid: every 21 sessions, all stocks with cap >= $300m, price >= $3, $2m+ a day (when volume is known), dead ones included. -> data/grid.parquet
Filing counts by form over 21, 63 and 252 sessions, known before the open of session t; the trade is at the close of t. -> data/fcat.npz"""
from base import *
STEP = 21; G0 = int(np.searchsorted(days, np.datetime64("2011-06-01"))); GR = np.arange(G0, T, STEP)
FORMS = {"8-K": ["8-K"], "8-K/A": ["8-K/A"], "10-K/A": ["10-K/A"], "10-Q/A": ["10-Q/A"], "NT": ["NT 10-K", "NT 10-Q", "NT 20-F"], "UPLOAD": ["UPLOAD"], "CORRESP": ["CORRESP"], "S-1": ["S-1", "S-1/A", "F-1", "F-1/A"], "S-3": ["S-3", "S-3/A"], "S-3ASR": ["S-3ASR"], "S-4": ["S-4", "S-4/A"], "S-8": ["S-8"],
         "424B5": ["424B5"], "424B3": ["424B3"], "424B2": ["424B2"], "424B4": ["424B4", "424B1"], "424B7": ["424B7"], "EFFECT": ["EFFECT"], "FWP": ["FWP"], "13D": ["SC 13D", "SCHEDULE 13D"], "13D/A": ["SC 13D/A", "SCHEDULE 13D/A"], "13G": ["SC 13G", "SCHEDULE 13G"], "13G/A": ["SC 13G/A", "SCHEDULE 13G/A"], "DEFA14A": ["DEFA14A"], "PRE 14A": ["PRE 14A"],
         "DFAN14A": ["DFAN14A", "PREC14A", "DEFC14A"], "SC TO-I": ["SC TO-I", "SC TO-I/A"], "425": ["425"], "POS AM": ["POS AM"], "SD": ["SD"], "D": ["D", "D/A"], "PX14A6G": ["PX14A6G"], "CT": ["CT ORDER"], "RW": ["RW", "RW WD"], "6-K": ["6-K"], "144": ["144"], "25": ["25", "25-NSE"], "8-A": ["8-A12B", "8-A12B/A"], "S-8POS": ["S-8 POS"], "ARS": ["ARS"]}
if __name__ == "__main__":
    out = []
    for t in GR:
        m = np.array(MC[t - 1]); p = np.array(P[t - 1]); al = (LAST >= t); p2 = np.where(np.isfinite(p), p, np.array(P[t - 2])); d = np.array(DV20[t - 1]); ok = al & (m >= 3e8) & (p2 >= 3) & ~(d < 2e6)
        j = np.flatnonzero(ok); c = {h: (np.array(CL[t + 1, j]) - np.array(CL[t + 1 - h, j])) if t + 1 - h >= 0 else np.full(len(j), np.nan) for h in (5, 21, 126, 252)}
        f = {}
        for h in (21, 63, 126):
            x = min(t + 1 + h, T); f[f"l{h}"] = np.expm1(np.array(CL[x, j]) - np.array(CL[t + 1, j])); f[f"s{h}"] = np.expm1(np.array(CS[x, j]) - np.array(CS[t + 1, j]))
        w = np.array(R[max(0, t - 62):t + 1, j]) if False else np.array(R[max(0, t - 62):t + 1])[:, j]
        out.append(pd.DataFrame(dict(t=t, j=j, mc=m[j], p=p2[j], dv=d[j], sd=w.std(0), **{f"m{h}": v for h, v in c.items()}, **f)).astype({"t": "i4", "j": "i4"}))
    g = pd.concat(out, ignore_index=True); g["y"] = yr[g.t]; g.to_parquet(W / "grid.parquet"); print(g.groupby("y").agg(n=("j", "size"), names=("j", "nunique"), l21=("l21", "mean")).T.round(3).to_string()[:1500])
    c = duckdb.connect(); c.execute("set memory_limit='700MB'; set threads=2"); X = np.zeros((len(g), len(FORMS) * 3), "f4"); pos = {(a, b): i for i, (a, b) in enumerate(zip(g.t.values, g.j.values))}; key = g.t.values.astype("i8") * N + g.j.values
    for i, (nm, fs) in enumerate(FORMS.items()):
        q = ",".join(f"'{x}'" for x in fs); f = c.execute(f"select distinct cik, fd, an from '{F}/cat.parquet' where form in ({q})").df(); j = f.cik.map(JX).values.astype(int); k = after_date(f.fd) + (126 if nm in ("UPLOAD", "CORRESP") else 0)   # letters come out weeks after their date
        for w_, W_ in enumerate((21, 63, 252)):
            M = np.zeros((len(GR) + 1, N), "f4"); a = np.searchsorted(GR, k); b = np.searchsorted(GR, k + W_); ok = a < len(GR); np.add.at(M, (a[ok], j[ok]), 1); ok &= b < len(GR); np.add.at(M, (b[ok], j[ok]), -1); M = np.cumsum(M, 0); X[:, i * 3 + w_] = M[(g.t.values - G0) // STEP, g.j.values]
    np.savez(W / "fcat.npz", X=X, names=np.array([f"{nm}_{w}" for nm in FORMS for w in (21, 63, 252)])); print(X.shape, X.mean(0)[:12].round(2))
