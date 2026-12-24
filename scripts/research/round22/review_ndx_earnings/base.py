"""Reviewer's own rebuild, step 1: panel of names ever worth $700m, monthly links, report events, betas. Written from the claim's text only.
-> data/base.npz, data/links.parquet (t0, i, j, w), data/ev.parquet (t, j)"""
import duckdb, numpy as np, pandas as pd
from pathlib import Path
B = Path(__file__).resolve().parents[2]; U = B / "round19/us_factory/data"; W = Path(__file__).parent / "data"
z = np.load(U / "meta.npz", allow_pickle=True); days = z["days"]; T = len(days); mm = {k: np.load(U / f"{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC", "DV20")}
MC = np.asarray(mm["MC"]); cols = np.flatnonzero(np.nanmax(np.where(np.isfinite(MC), MC, 0), 0) >= 7e8); MC = MC[:, cols]
g = {k: np.asarray(mm[k][:, cols]) for k in ("R", "P", "O", "DV", "DV20")}; N = len(cols); print("names", N, "days", T)
def etf(s):
    y = duckdb.sql(f"select d,c,o from '{U}/yh.parquet' where sym='{s}' order by d").df(); y["d"] = y.d.values.astype("datetime64[D]"); y = y.drop_duplicates("d").set_index("d")
    dv = duckdb.sql(f"select report_date::date d, amount::double a from '{U}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol='{s}'").df(); dv = pd.Series(dv.a.values, dv.d.values.astype("datetime64[D]"))
    r = (y.c + dv.reindex(y.index).fillna(0)) / y.c.shift(1) - 1; return [x.reindex(days).values for x in (r, y.c, y.o)]
qr, qc, qo = etf("QQQ"); sr, _, _ = etf("SPY"); qr, sr = np.nan_to_num(qr), np.nan_to_num(sr)
R = np.nan_to_num(g["R"]); live = np.isfinite(g["P"]); big = MC >= 7e8
# share of $700m name-days with no Yahoo volume (they can never be traded in the test)
yr = days.astype("datetime64[Y]").astype(int) + 1970
print("share of $700m+ name-days without dollar volume, by year:", {int(y): round(float((big & ~np.isfinite(g["DV20"]))[yr == y].sum() / big[yr == y].sum()), 3) for y in range(2012, 2027)})
print("share of $700m+ name-days without an open:", {int(y): round(float((big & live & ~np.isfinite(g["O"]))[yr == y].sum() / (big & live)[yr == y].sum()), 3) for y in range(2012, 2027)})
def rollbeta(n):
    b = np.full((T, N), np.nan, "f4"); m = qr
    for t in range(n, T): w = slice(t - n, t); x = m[w] - m[w].mean(); b[t] = x @ (R[w] - R[w].mean(0)) / (x @ x)
    return b
beta = np.clip(.3 + .7 * rollbeta(250), 0, 3); c1 = np.cumsum(R, 0, dtype="f8"); c2 = np.cumsum(R.astype("f8") ** 2, 0)
sd = np.full((T, N), np.nan, "f4"); n = 60; m = (c1[n - 1:-1] - np.vstack([np.zeros((1, N)), c1[:-n - 1]])) / n; sd[n:] = np.sqrt(np.maximum((c2[n - 1:-1] - np.vstack([np.zeros((1, N)), c2[:-n - 1]])) / n - m * m, 0))
sd = np.maximum(sd, .008)   # known the evening before: window ends at t-1
mo = days.astype("datetime64[M]"); firsts = np.flatnonzero(np.r_[False, mo[1:] != mo[:-1]]); out = []
for t0 in firsts[(firsts >= 253)]:
    if days[t0] < np.datetime64("2012-01-01"): continue
    w = slice(t0 - 252, t0); ok = np.flatnonzero((np.nan_to_num(MC[t0 - 1]) >= 7e8) & ((R[w] != 0).sum(0) >= 200) & live[t0 - 5:t0].any(0))
    x = R[w][:, ok].astype("f8"); F = np.c_[np.ones(252), qr[w], sr[w], x.mean(1)]; e = x - F @ np.linalg.lstsq(F, x, rcond=None)[0]; e /= np.sqrt((e * e).sum(0)) + 1e-12
    C = e.T @ e; np.fill_diagonal(C, -1); C[C > .97] = -1; k = np.argpartition(-C, 25, axis=0)[:25]
    ii = np.repeat(np.arange(len(ok))[None], 25, 0); v = C[k, ii]; s = v >= .2; out.append(pd.DataFrame(dict(t0=t0, i=ok[ii[s]], j=ok[k[s]], w=v[s].astype("f4"))))
L = pd.concat(out); L.to_parquet(W / "links.parquet"); print("links", len(L), "a name-month", len(L) / L.groupby(["t0", "i"]).ngroups)
k8 = duckdb.sql(f"select j,et from '{B}/round20/us_text/data/k8.parquet' where items like '%2.02%' and et>='2011-06-01'").df(); inv = np.full(int(z["ciks"].shape[0]), -1); inv[cols] = np.arange(N); k8["i"] = inv[k8.j]; k8 = k8[k8.i >= 0]
# session t takes filings from 15:50 of session t-1 to 09:25 of session t
sess0 = np.r_[np.datetime64("1990-01-01T00:00"), days[:-1].astype("datetime64[m]") + np.timedelta64(15 * 60 + 50, "m")]; cut = days.astype("datetime64[m]") + np.timedelta64(9 * 60 + 25, "m")
et = k8.et.values.astype("datetime64[s]"); t = np.searchsorted(sess0.astype("datetime64[s]"), et, side="right") - 1; k8["t"] = t; k8["pre"] = et < cut.astype("datetime64[s]")[t]
k8["et"] = et; k8 = k8.sort_values(["i", "et"]); E = k8.groupby(["i", "t"], as_index=False).agg(pre=("pre", "max"), et=("et", "min")).sort_values(["i", "t"])
E["gap"] = E.groupby("i").t.diff().fillna(999); E.to_parquet(W / "ev.parquet"); print("events", len(E), "before the open", E.pre.mean(), "none in 20 sessions before", (E.gap > 20).mean())
nas = {str(c): bool(n) for c, n in zip(np.load(B / "round22/ndx_earnings/data/pan.npz", allow_pickle=True)["cik"], np.load(B / "round22/ndx_earnings/data/pan.npz", allow_pickle=True)["nas"])}
np.savez(W / "base.npz", days=days, cols=cols, sym=z["YS"][cols], cik=z["ciks"][cols], src=z["SRC"][cols], last=z["LAST"][cols], end=z["END"][cols], nas=np.array([nas.get(str(c), False) for c in z["ciks"][cols]]), R=R, P=g["P"], O=g["O"], DV=g["DV"], DV20=g["DV20"], MC=MC, beta=beta, sd=sd, qr=qr, qc=qc, qo=qo)
