"""Trade lists of the US books that can own the same thing: Leveraged Engine A and B (same funds), Discount Snapback, Winter Shield, Snapback Shield (same closed-end funds). x6_us.py <engine|cef>.
Writes data/U_<book>.parquet: day, sym, dw (signed share of the book's equity), rate (cost a side its own test charged), and UR_<book>.csv."""
import sys; sys.dont_write_bytecode = True
import os
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R0 = ME.parents[1]; OUT = ME / "data"; bk = sys.argv[1]; A0 = pd.Timestamp("2016-01-01")
def go(d): os.chdir(R0 / d); sys.path.insert(0, str(R0 / d))
def csvr(p): return pd.read_csv(R0 / p, index_col=0, parse_dates=True).iloc[:, 0]
def save(rows, ref, nm):
    e = pd.DataFrame(rows, columns=["day", "sym", "dw", "rate"]); e["day"] = pd.DatetimeIndex(e.day).astype("datetime64[s]"); e = e[(e.day >= A0) & (e.dw.abs() > 1e-6)]; e.to_parquet(OUT / f"U_{nm}.parquet"); ref[A0:].rename("ret").rename_axis("date").to_csv(OUT / f"UR_{nm}.csv")
    y = (e.day.max() - e.day.min()).days / 365; print(nm, len(e), "trades", e.day.min().date(), e.day.max().date(), "turnover a year", round(e.dw.abs().sum() / y, 1), "cost %/yr", round(100 * (e.dw.abs() * e.rate).sum() / y, 2), flush=True)
def wt(W, r, rate, ix):                                          # W[t] held through day t (bought at its open): trades = target less yesterday's drifted holding
    W = W.fillna(0).to_numpy(float); r = np.nan_to_num(r); g = (W * r).sum(1); T = W - np.vstack([np.zeros(W.shape[1]), W[:-1] * (1 + r[:-1]) / (1 + g[:-1])[:, None]]); T[np.abs(T) < 1e-5] = 0; t, j = np.nonzero(T); return t, j, T
if bk == "engine":
    go("round19/review_us_leverage"); from mine import *; import runb as RB
    lev = np.array([LEV[a] for a in A]); E = book(((parts()[0] + parts()[1]) / 2) * 3); H = (E / lev).shift(1); rr = ((1 + FO.fillna(0)) * (1 + FI.fillna(0)) - 1)[A].to_numpy(); t, j, T_ = wt(H, rr, None, idx); names = [FUND[a] for a in A]
    ref = csvr("round19/review_us_leverage/data/A_fixed_share.csv"); print("corr", run(E).reindex(ref.index).corr(ref)); save([(idx[a], names[b], T_[a, b], .0005) for a, b in zip(t, j)], ref, "engine_a")
    e, BR = RB.sleeve(); RB.BR = BR; r, pk, W = RB.chain(e); w = pd.concat([W[pk[2018]][:"2017"]] + [W[q].loc[str(y)] for y, q in pk.items()]).reindex(idx).fillna(0).shift(1); r2 = np.hstack([rr, np.nan_to_num(BR.reindex(idx).to_numpy())[:, None]]); t, j, T_ = wt(w, r2, None, idx); names = names + ["BTC"]
    save([(idx[a], names[b], T_[a, b], .0005) for a, b in zip(t, j) if idx[a].year >= 2018], r, "engine_b")
if bk == "cef":
    go("round19/review_wildcard"); sys.path.insert(0, str(R0 / "round20/review_us_arb")); import sim as Z
    import importlib.util as iu; sp = iu.spec_from_file_location("bk2", R0 / "round20/review_us_arb/book.py"); K2 = iu.module_from_spec(sp); sp.loader.exec_module(K2); o = K2.inputs(); q = pd.read_pickle(R0 / "round19/review_wildcard/data/pred.pkl"); G = pd.read_pickle(R0 / "round19/review_wildcard/data/grid.pkl")
    cost, r, ix, col = o["cost"], o["r"], o["r"].index, list(o["r"].columns); C = cost.fillna(.01).to_numpy(); rows, memo = [], {}
    def swaps(log, K, w=None):                                   # (t, slot, new) -> the sale of what the slot held and the purchase
        h = {}; out = []
        for t, k, j in log:
            x = (1 if w is None else w[t]) / K; h.get(k) is not None and out.append((t, h[k], -x)); out.append((t, j, x)); h[k] = j
        return out
    for y in range(2016, 2027):
        a = G[G.index.year < y]; b = (a.mean() / a.std()).idxmax()
        if b not in memo: memo[b] = swaps(Z.sim(q["P"][b[0]], r, cost, int(b[1]), float(b[2])).attrs["log"], int(b[1]))
        rows += [(ix[t], col[j], w, C[t - 1, j]) for t, j, w in memo[b] if ix[t].year == y]
    save(rows, csvr("round19/review_wildcard/returns_discount_snapback_corrected.csv"), "discount_snapback")
    Q = pd.read_pickle(R0 / "round20/review_us_arb/data/chain_1_1_past.pkl"); memo = {}; S_, W_ = [], []
    for y in range(2016, 2027):
        fc, K, tilt, wn, v = Q["pk"][y]; key = (fc, K, tilt, wn)
        if key not in memo: memo[key] = K2.slots(K2.score(o, tilt, wn, fc, zmode="past"), r, cost, K)
        b, hc, H, V, log = memo[key]; z = K2.size(b, v, 1).reindex(ix).ffill().fillna(0); (a, e, lv) = Q["wk"][y]; win = pd.Series(z.to_numpy(), ix); d = ix; on = np.zeros(len(ix), bool); md = list(zip(ix.month, ix.day)); s0, e0 = (12, a), e; on = np.array([m >= s0 or m <= e0 for m in md]); Lw = z * np.where(on, lv, 1.)
        for out, sz in ((S_, z), (W_, Lw)):
            s = sz.to_numpy(); out += [(ix[t], col[j], w, C[t - 1, j]) for t, j, w in swaps([(t, k, j) for t, k, _, j in log], K, s) if ix[t].year == y]
            dz = np.diff(s, prepend=0); h0 = len(ix) - len(H)
            for t in np.nonzero(np.abs(dz) > 1e-6)[0]:
                if ix[t].year == y and t >= h0: out += [(ix[t], col[j], dz[t] / K, C[t - 1, j]) for j in H[t - h0] if j >= 0]
    save(S_, csvr("round20/review_us_arb/returns_snapback_shield_rebuilt.csv"), "snapback_shield"); save(W_, csvr("round20/review_us_arb/returns_winter_shield_rebuilt.csv"), "winter_shield")
