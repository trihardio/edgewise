"""Reviewer's signals: one row per (session, linked name) with a leader. -> data/sig.parquet (pm = signal from 09:24 prices, dg = signal from the leaders' opening prices on the daily table)"""
import numpy as np, pandas as pd
from pathlib import Path
W = Path(__file__).parent / "data"; z = np.load(W / "base.npz"); b = {k: z[k] for k in z.files}; days = b["days"]; T, N = b["R"].shape
X = pd.read_parquet(W / "m.parquet")
U = Path(__file__).resolve().parents[2] / "round19/us_factory/data"; tk = pd.read_parquet(U / "tk.parquet"); tk["cik"] = tk.cik.astype(str).str.zfill(10); cx = {str(c): i for i, c in enumerate(b["cik"])}; tk["i"] = tk.cik.map(cx); tk = tk.dropna(subset=["i"]); tk["i"] = tk.i.astype(int); tk["tk"] = tk.tk.str.upper().str.replace(".", "-", regex=False)
tk = tk[b["sym"][tk.i] == ""].sort_values("n").drop_duplicates(["i"], keep="last")
rows = [(s, i) for i, s in enumerate(b["sym"]) if s] + list(zip(tk.tk, tk.i)); M = pd.DataFrame(rows, columns=["s", "i"]); M["last"] = b["last"][M.i]; ok = np.isfinite(b["P"]); M["first"] = np.where(ok.any(0), ok.argmax(0), 10**6)[M.i]
print("companies with a ticker", M.i.nunique(), "of", N, "of which from Form 4s", len(tk))
PC = b["P"] / (1 + b["R"])   # yesterday's close on today's share count, less today's dividend
q = X[X.s == "QQQ"].set_index("t"); qpc = b["qc"] / (1 + b["qr"]); qm = (q.p924 / qpc[q.index]) - 1; qpm = np.full(T, np.nan); qpm[q.index] = qm
qg = b["qo"] / qpc - 1; months = sorted(X.f.unique()); have = np.zeros(T, bool); have[X.t.unique()] = True
X = X.merge(M, on="s"); X = X[(X.t >= X["first"]) & (X.t <= X["last"])].sort_values("last").drop_duplicates(["s", "t"], keep="last").drop_duplicates(["i", "t"]); X["err"] = np.abs(X.p1600.fillna(X.p1559) / b["P"][X.t, X.i] - 1); X = X[~(X.err > .2)]; print("stock-days", len(X), "dead share", (b["last"][X.i] < T - 15).mean()); X["pc"] = PC[X.t, X.i]
E = pd.read_parquet(W / "ev.parquet"); lead = E[E.pre & (E.gap > 20)][["t", "i"]].copy()
g = (b["P"] * b["O"] / PC)[lead.t, lead.i] - 1; lead["dg"] = np.clip((g - b["beta"][lead.t, lead.i] * qg[lead.t]) / b["sd"][lead.t, lead.i], -10, 10)
lead = lead.merge(X[["t", "i", "p924", "npre", "k924"]], on=["t", "i"], how="left"); mv = lead.p924 / PC[lead.t, lead.i] - 1
lead["bad"] = mv.abs() > 1.5; lead["pm"] = np.where((lead.npre >= 3) & ~lead.bad, np.clip((mv - b["beta"][lead.t, lead.i] * qpm[lead.t]) / b["sd"][lead.t, lead.i], -10, 10), np.nan)
lead["have"] = have[lead.t]; print("leaders", len(lead), "on sessions with minutes", lead.have.sum(), "with a pre-market price", lead.pm.notna()[lead.have].mean(), "corr of 09:24 move and opening gap", lead[["pm", "dg"]].corr().iloc[0, 1])
print("leaders among them that have DV20 (Yahoo):", np.isfinite(b["DV20"][lead.t, lead.i]).mean(), "no minute row at all:", lead.npre.isna()[lead.have].mean())
lead.to_parquet(W / "lead3.parquet")
L = pd.read_parquet(W / "links2.parquet"); firsts = np.sort(L.t0.unique()); lead["t0"] = firsts[np.searchsorted(firsts, lead.t, side="right") - 1]
own = np.zeros((T, N), bool); own[E.t[E.pre], E.i[E.pre]] = True; mid = np.zeros((T, N), bool); mid[E.t, E.i] = True
since = np.full((T, N), 9999, "i2"); cur = np.full(N, -9999)
for t in range(T): cur[mid[t]] = t; since[t] = np.minimum(t - cur, 9999)
out = []
for t0, a in L.groupby("t0"):
    l = lead[lead.t0 == t0]
    if len(l): x = a.merge(l[["t", "i", "pm", "dg"]].rename(columns=dict(i="j")), on="j"); x["wp"] = x.w * x.pm; x["wd"] = x.w * x.dg; x["wmax"] = x.w; out.append(x.groupby(["t", "i"], as_index=False).agg(pm=("wp", "sum"), dg=("wd", "sum"), n=("pm", "count"), nd=("dg", "count"), wmax=("w", "max")))
S = pd.concat(out); S = S[~own[S.t, S.i]]; t, i = S.t.values, S.i.values
S["since"] = since[t - 1, i]; S["dv"] = b["DV20"][t - 1, i]; S["mc"] = b["MC"][t - 1, i]; S["pp"] = b["P"][t - 1, i]; S["pc"] = PC[t, i]; S["beta"] = b["beta"][t, i]; S["sd"] = b["sd"][t, i]; S["O"] = b["O"][t, i]; S["P"] = b["P"][t, i]; S["ry"] = b["R"][t - 1, i]; S["nas"] = b["nas"][i]; S["dead"] = b["last"][i] < T - 5
S["have"] = have[t]; S["qoc"] = (b["qc"] / b["qo"])[t] - 1
S = S.merge(X[["t", "i", "o1", "ko", "p931", "k931", "p935", "p1000", "p1559", "p1600", "p924", "npre"]].rename(columns=dict(p924="ownpre", npre="ownn")), on=["t", "i"], how="left")
for k in ("o1", "p931", "p935", "p1000", "p1559", "p1600"): S["q" + k] = S.t.map(q[k])
S["yr"] = days[S.t].astype("datetime64[Y]").astype(int) + 1970; S.to_parquet(W / "sig3.parquet"); print(len(S), "rows"); print(len(months), months[0], months[-1])
