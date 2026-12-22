"""Reviewer's own rebuild of Flow Book v2 from the claim's wording. No lab code used."""
import os
import numpy as np, pandas as pd
R = "./"
D = R + "scripts/research/round19/review_flowbook/data/"
S = "/private/tmp/claude-501/s/212262796806/scratchpad/cells/"
P = {k: pd.read_parquet(D + k + ".parquet") for k in "open open1 close high low qv taker fsig fpnl oiv ls tta".split()}
bad = {"BTCSTUSDT"}; cols = [c for c in P["close"] if c not in bad]
P = {k: v.reindex(columns=cols).astype(float) for k, v in P.items()}
if os.environ.get("DEC"):      # December 1-21 bars, funding and Nov-Dec positioning, downloaded by the lab (checked in final.py)
    q_, ix = R + "scripts/research/round19/flowbook/data/", pd.date_range("2020-01-01", "2026-12-21", tz="UTC")
    b_ = pd.read_parquet(q_ + "dec_bars.parquet"); f_ = pd.read_parquet(q_ + "dec_fund.parquet").f.unstack(0); m_ = pd.read_parquet(q_ + "dec_metrics.parquet")
    f_.index = f_.index.round("min"); m_["d"] = pd.to_datetime(m_.d, utc=True)
    new = {k: b_[k].unstack(0) for k in ("open", "close", "high", "low", "qv", "taker")}
    new["fsig"] = f_.groupby(f_.index.floor("D")).sum(min_count=1); new["fpnl"] = f_.groupby((f_.index - pd.Timedelta(minutes=1)).floor("D")).sum(min_count=1)
    new |= {k: m_.pivot(index="d", columns="sym", values=v) for k, v in (("oiv", "oiv_last"), ("ls", "ls_mean"), ("tta", "tta_mean"))}
    for k, v in new.items():
        cut = "2026-11-01" if k in ("oiv", "ls", "tta") else "2026-12-01"; v = v[v.index >= cut]
        P[k] = pd.concat([P[k][P[k].index < v.index[0]], v]).reindex(index=ix, columns=cols).astype(float)
    P["open1"] = P["open1"].reindex(ix)
C, idx = P["close"], P["close"].index
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
SC = np.array([5e-4 + (2e-4 if c in MAJ else 1e-3) for c in cols])
med = P["qv"].rolling(30, min_periods=15).median(); age = C.notna().cumsum().where(C.notna())
RK = med.rank(axis=1, ascending=False)
vol = C.pct_change(fill_method=None).rolling(30, min_periods=20).std()
inv = 1 / vol.clip(lower=.01)
def px(kind="open"):
    """Price at the fill hour; a day with no bar keeps the last close, so a dead coin leaves at its last traded price."""
    last = C.ffill().shift(1)
    return P[kind].fillna(last).to_numpy()
def simulate(w, start="2020-09-01", band=0., cmult=1., kind="open", fund=True, detail=False):
    """w row d = target decided at the close of day d; traded at the next day's fill price; drift kept; funding paid."""
    W = w.to_numpy(float) if isinstance(w, pd.DataFrame) else w
    p = px(kind); F = np.nan_to_num(P["fpnl"].to_numpy()); alive = P["open"].notna().to_numpy()
    n = len(idx); held = np.zeros(W.shape[1]); i0 = idx.get_loc(pd.Timestamp(start, tz="UTC"))
    out = np.zeros(n); fu = np.zeros(n); co = np.zeros(n); gr = np.zeros(n); net = np.zeros(n); by = np.zeros((n, W.shape[1])) if detail else None
    for t in range(i0, n):
        tgt = np.nan_to_num(W[t - 1]) * alive[t]
        d = tgt - held
        if band: d = np.where(np.abs(d) > band, d, np.where(tgt == 0, d, 0))
        new = held + d; cost = np.abs(d) * SC * cmult
        nxt = p[t + 1] if t + 1 < n else C.ffill().to_numpy()[t]
        r = np.nan_to_num(nxt / p[t] - 1); f = new * F[t] * fund
        pnl = new * r - f - cost; out[t] = pnl.sum()
        fu[t], co[t], gr[t], net[t] = -f.sum(), cost.sum(), np.abs(new).sum(), new.sum()
        if detail: by[t] = pnl
        held = new * (1 + r) / (1 + out[t])
    f = pd.DataFrame(dict(ret=out, fund=fu, cost=co, gross=gr, net=net), index=idx).iloc[i0:]
    return (f, by[i0:]) if detail else f
def stats(r):
    e = (1 + r).cumprod(); y = len(r) / 365
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * 365 ** .5, 2),
                dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                years={int(k): float(round(100 * ((1 + v).prod() - 1), 1)) for k, v in r.groupby(r.index.year)})
# ---------- facts ----------
tk = P["taker"]; roll = lambda x, n: x.rolling(n, min_periods=max(2, int(.7 * n)) if n > 1 else 1).mean()
flowusd = (2 * tk - 1) * P["qv"]
oig = lambda n: P["oiv"] / P["oiv"].shift(n) - 1
G = {"flow7": [roll(tk, 7)], "flowM": [roll(tk, n) for n in (3, 7, 14, 28)], "carry3": [-roll(P["fsig"], 3)],
     "carryM": [-roll(P["fsig"], n) for n in (1, 3, 7, 14)], "flowOI": [roll(flowusd, n) / roll(P["oiv"], n) for n in (7, 28)],
     "crowd": [-roll(P["ls"], 7), -roll(P["ls"], 7) / roll(P["ls"], 30), -oig(7), -oig(30), -roll(P["tta"], 7)]}
SETS = [("flow7", "carry3"), ("flowM",), ("flowM", "carryM"), ("flowM", "carryM", "flowOI"), ("flowM", "crowd"),
        ("flowM", "carryM", "crowd"), ("flowM", "carryM", "crowd", "flowOI")]
def uni(top): return (RK <= top) & (med >= 2e6) & (age >= 30) & C.notna()
def rank(x): return x.rank(axis=1, pct=True) - .5
def groups(u): return {g: rank(sum(rank(f.where(u)).fillna(0) for f in fs).where(u & fs[0 if g != "flowM" else 1].notna())) for g, fs in G.items()}
def day(score, q):
    k = score.rank(axis=1, pct=True); a, b = inv.where(k > 1 - q), inv.where(k <= q)
    w = .5 * a.div(a.sum(axis=1), axis=0).fillna(0) - .5 * b.div(b.sum(axis=1), axis=0).fillna(0)
    return w.mul((score.notna().sum(axis=1) >= 15).astype(float), axis=0)
UN, QS, HS = {"a": (40, 80), "b": (80,), "c": (40, 80, 150)}, (.1, .2, .3), {"x": (7, 14), "y": (5, 10, 20)}
def trend():
    import sys; sys.path.insert(0, R + "src")
    from edgewise.forwardtest import trend_book as tb
    return tb.weights(C, RK, age).fillna(0)
Oret = pd.DataFrame(px()[1:] / px()[:-1] - 1, index=idx[:-1], columns=cols).fillna(0)
def voltarget(w, tgt=.15, n=60):
    """Today's weights over the last n known days (close to close), so nothing after the decision is used."""
    r = C.ffill().pct_change(fill_method=None).fillna(0).to_numpy(); W = w.to_numpy(); s = np.zeros(len(idx))
    for t in range(n, len(idx)): s[t] = (r[t - n + 1:t + 1] @ W[t]).std(ddof=1) * 365 ** .5
    k = pd.Series(np.minimum(tgt / np.maximum(s, .05), 3), idx); k[:n] = 0
    k = k.ewm(span=5).mean(); return w.mul(k, axis=0), k
