"""Trade lists of the books that do not trade a plain daily matrix. x2_sparse.py <book>. Writes data/E_<book>.parquet: ts (UTC, naive), sym, dw (signed trade as a share of that book's equity),
rate (what its own test charged a side), and data/R_<book>.csv: the return file the trades belong to."""
import sys; sys.dont_write_bytecode = True
import os, pickle
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R = ME.parents[1]; OUT = ME / "data"; book_ = sys.argv[1]
def go(d): os.chdir(R / d); sys.path.insert(0, str(R / d))
def save(rows, ref, note=""):
    e = pd.DataFrame(rows, columns=["ts", "sym", "dw", "rate"]) if not isinstance(rows, pd.DataFrame) else rows
    e["ts"] = pd.DatetimeIndex(e.ts).tz_localize(None).astype("datetime64[s]") if pd.DatetimeIndex(e.ts).tz else pd.DatetimeIndex(e.ts).astype("datetime64[s]")
    e = e[(e.dw.abs() > 1e-7)].groupby(["ts", "sym"], as_index=False).agg(dw=("dw", "sum"), rate=("rate", "mean")); e.to_parquet(OUT / f"E_{book_}.parquet")
    r = ref.copy(); r.index = pd.DatetimeIndex(r.index).tz_localize(None) if pd.DatetimeIndex(r.index).tz else pd.DatetimeIndex(r.index); r.rename("ret").rename_axis("date").to_csv(OUT / f"R_{book_}.csv")
    yrs = (r.index[-1] - max(r.index[0], pd.Timestamp("2022-01-01"))).days / 365; z = e[e.ts >= "2022"]
    print(book_, len(e), "trades", e.ts.min(), e.ts.max(), "| turnover a year", round(z.dw.abs().sum() / yrs, 1), "cost %/yr", round((z.dw.abs() * z.rate).sum() / yrs * 100, 2), note, flush=True)
def csvr(p, R=R): return pd.read_csv(R / p, index_col=0, parse_dates=True).iloc[:, 0]          # R is fixed here: some labs import another R
def mat(dW, idx, cols, rate):                                    # daily matrix of trades -> rows
    t, j = np.nonzero(np.abs(dW) > 1e-7); return pd.DataFrame({"ts": idx[t], "sym": np.asarray(cols)[j], "dw": dW[t, j], "rate": np.broadcast_to(rate, dW.shape[1])[j]})
def drifted(W, ret, net=None):                                   # W[t] held from t to t+1; trade at t = target minus what is left of yesterday
    g = np.nansum(W * np.nan_to_num(ret if net is None else net), 1); prev = np.vstack([np.zeros(W.shape[1]), W[:-1] * (1 + np.nan_to_num(ret[:-1])) / (1 + g[:-1])[:, None]]); return W - prev

if book_ == "lean":
    go("round20/review_insider_crypto"); import r2_lean as L
    r, f, can = L.returns(); W = np.load(L.H / "data/my_weights.npz")["W"].astype(float); g, d = L.pnl(W, r, f, .0015); ix = L.days + pd.Timedelta(days=1)
    ref = csvr("round20/review_insider_crypto/returns_big_money_lean_average_rebuilt.csv"); x = pd.Series(g, ix); i = x.index.intersection(ref.index); print("corr with file", x[i].corr(ref[i]), x[i].mean() * 365, ref.mean() * 365)
    save(mat(drifted(W, r, r - f), ix + pd.Timedelta(hours=4), L.C, .0015), ref)
if book_ == "team":
    go("round20/review_insider_crypto"); src = (R / "round20/review_insider_crypto/r6_team.py").read_text().split('if __name__ == "__main__"')[0]
    a, b = "                U[a] -= u\n", "                    U[a] += x\n"; assert src.count(a) == 1 and src.count(b) == 1
    src = src.replace(a, a + "                LOG.append((i, a, -u * P[i, a] / eq))\n").replace(b, b + "                    LOG.append((i, a, x * P[i, a] / eq))\n"); LOG = []
    ns = {"__file__": str(R / "round20/review_insider_crypto/r6_team.py"), "LOG": LOG, "__name__": "team"}; exec(compile(src, "r6", "exec"), ns)
    T = ns["prep"](pd.read_parquet(ns["H"] / "data/lab_events_hash_fixed.parquet")); c, p, V = ns["chain"](T, stop=.5); ref = csvr("round20/review_insider_crypto/returns_team_fund_exit_corrected.csv"); print("corr", c.corr(ref), len(c), len(ref))
    rows = []
    for a in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        q = V[V.index < a - pd.Timedelta(days=1)]; top = (q.mean() / q.std()).nlargest(5).index
        for g, z, hold, kind, side in top:
            x = T if g == "all" else T[T.team == (g == "team")]; x = x[x.usd >= z] if z else x; LOG.clear(); ns["run"](x, (hold,), kind, side, stop=.5)
            rows += [(ns["G"][i], ns["name"][ns["use"][j]], w / 5, .0007 if j in ns["BE"] else .0015) for i, j, w in LOG if a <= ns["G"][i] < a + pd.DateOffset(months=6)]
    nm = {n: str(ns["Z"]["coins"][i]) for n, i in zip(ns["C"], ns["use"])}; save([(t, nm[s], w, k) for t, s, w, k in rows], ref)
if book_ == "bounce":
    go("round19/review_rescue_crypto"); from eng import *; import a5_chain as C5
    C5.sp = pickle.load(open(H / "data/grid_spot_borrow.pkl", "rb")); _, pick = C5.chain(C5.panel(True)); D = load("data/raw.npz"); rsi, E = indicators(D["C4"]); rk = ranks(D["QV"], skip=D["b"]); rows, sg = [], {}
    for y in range(2022, 2027):
        for lv, em, top, hold in pick[y]:
            k = (lv, em, top)
            if k not in sg: sg[k] = signals(D["C4"], rsi, E[em], rk, lv or 0, top, lv is not None)
            r, t, _ = run(D, sg[k], hold=int(hold), btc_fund=True, start=((y - 2020) * 365 - 30) * 24); t = t[t.h0 >= 0]; B = D["O"][:, D["b"]]; T_ = lambda h: T0 + pd.to_timedelta(h, unit="h")  # noqa
            for h, s, sgn, x in ((t.h0, t.sym, -1, 1.), (t.h1, t.sym, 1, t.x1 / t.x0)):
                ts = T_(h); on = (ts.dt.year == y).to_numpy(); bx = B[t.h1] / B[t.h0] if sgn > 0 else 1.
                rows.append(pd.DataFrame({"ts": ts, "sym": s, "dw": sgn * .0025 * x, "rate": .0015})[on]); rows.append(pd.DataFrame({"ts": ts, "sym": "BTCUSDT", "dw": -sgn * .0025 * bx, "rate": .0007})[on])
        print(y, flush=True)
    save(pd.concat(rows), csvr("round19/review_rescue_crypto/returns_failed_bounce_corrected.csv")["2022":])
if book_ in ("listing", "unlock"):
    go("round19/review_shorts"); from eng import *
    def basket():
        c, q, f = (pd.read_parquet(P / f"{n}.parquet") for n in ("close", "qv", "fund")); f = f.reindex_like(c).fillna(0); ret = c / c.shift() - 1 - f; old = c.notna().cumsum().shift() > 180
        liq = q.rolling(30, min_periods=20).mean().shift().where(old & c.shift().notna()); nob = [x for x in c if lib.coin_class(x.split(":")[1]) != "major"]; top = liq[nob].rank(axis=1, ascending=False) <= 60
        w = top.div(top.sum(axis=1).clip(lower=1), axis=0); return w, ret[nob].where(top).fillna(0)
    wb, rb = basket(); h = hedge(); SN = lambda k: k.split(":")[1] if k.startswith("binance") else k; sym = [SN(k) for k in wb]; idx = wb.index.tz_localize(None); print("basket check", float(((wb * rb).sum(axis=1) - h.alt.reindex(wb.index)).abs().max()))
    W0 = wb.to_numpy(); RB = rb.to_numpy(); btc = h.btc.reindex(wb.index).fillna(0).to_numpy(); B = sym + ["BTCUSDT"]
    def hedge_rows(gs, sb, sa, rate):                             # hedge of gs (share of equity) held through day d, reset at each 00:00
        W = np.hstack([W0 * (gs * sa)[:, None], (gs * sb)[:, None]]); return mat(drifted(W, np.hstack([RB, btc[:, None]]), np.zeros_like(W)), idx, B, rate)
    if book_ == "listing":
        from a2 import *
        res = pickle.load(open(H / "data/grid.pkl", "rb")); _, pk = roll(res); c = candidates(); mix = mixh(); rows, memo, EXITS = [], {}, {}; import eng as EN; raw = EN.run_trade; GS = np.zeros(len(idx)); d0 = D0.tz_localize(None)
        for Y, g in pk:
            if g not in memo:
                seen = {}
                def spy(i, k, d, **kw): q = raw(i, k, d, **kw); seen[(int(X[int(i), 0] // 24) - E0, int(k))] = (q[2][2], q[2][0]); return q
                EN.run_trade = spy; memo[g] = trades(pick(c, g[0], g[1], g[2], g[4]), **EX[g[3]]); EN.run_trade = raw; EXITS[g] = seen
            t = memo[g]; r_, gr = book(t, mix); eq = (1 + r_).cumprod().shift().fillna(1).to_numpy(); val = np.zeros(NDAY + 200); EXIT = EXITS[g]
            for d, q in t.groupby("day"):
                w = np.minimum(.01 / q.d.to_numpy(), .10); opn = val[d - 1] / eq[min(d, NDAY - 1)] if d else 0; w = w * min(1, max(1 - opn, 0) / w.sum())
                for wi, k, v, o in zip(w, q.k, q.val, q.itertuples()):
                    val[d:d + len(v)] += wi * eq[d] * v; s = SN(M.key[k]); day = d0 + pd.Timedelta(days=int(d)); rt = .0005 + (.01 if M.cls[k] == "meme" else .0002 if M.cls[k] == "major" else .001)
                    if day.year == Y: rows.append((day, s, -wi, rt))
                    x = X[M.i0[k]:M.i1[k]]; dd = np.array(x[:, 0] // 24, int) - E0; cl = pd.Series(x[:, 4], dd).groupby(level=0).last().reindex(range(d, d + len(v))).ffill().to_numpy(); p0 = x[np.searchsorted(dd, d), 1]
                    u = np.r_[1., v / (cl / p0)]; ch = np.maximum(u[:-1] - u[1:], 0)
                    hx = EXIT[(int(d), int(k))]; be = x[min(np.searchsorted(x[:, 0], hx[0]), len(x) - 1)]; pe = min(max(be[1], p0 * (1 + o.d)), be[2]) if hx[1] < 0 else be[1]
                    for j in np.nonzero(ch > 1e-3)[0]:
                        fin = u[j + 1] < 1e-6; dy = d0 + pd.Timedelta(hours=int(hx[0] - E0 * 24)) if fin else day + pd.Timedelta(days=int(j), hours=12); pq = pe if fin else min(cl[j], p0)          # the last exit at its real hour and price, a first target at noon
                        if dy.year == Y: rows.append((dy, s, wi * ch[j] * pq / p0, rt))
            on = np.arange(NDAY)[(d0 + pd.to_timedelta(np.arange(NDAY), unit="D")).year == Y]; ii = idx.get_indexer(d0 + pd.to_timedelta(on, unit="D")); GS[ii[ii >= 0]] = gr[on][ii >= 0]
        e = pd.concat([pd.DataFrame(rows, columns=["ts", "sym", "dw", "rate"]), hedge_rows(GS, .5, .5, .00105)]); save(e[e.ts >= "2022"], csvr("round19/review_shorts/returns_listing_short_review.csv"), "gross %.2f" % GS[GS > 0].mean())
    else:
        import itertools, unl as U; from b2 import Gd, roll
        res = {g: U.run(*g[:3], hedge_=g[3]) for g in Gd}; r, pk = roll(res); r.index = pd.DatetimeIndex(r.index); ref = csvr("round19/review_shorts/returns_unlock_short_review.csv"); print("corr", r.reindex(ref.index).corr(ref), pk); parts = []; mean_g = []
        for y, g in zip(range(2022, 2027), pk):
            _, w, _ = U.run(*g[:3], hedge_=g[3], detail=True); w = w.fillna(0); ii = idx.get_indexer(pd.DatetimeIndex(w.index).tz_localize(None)); cc = U.c[w.columns]; ret = (cc / cc.shift() - 1).fillna(0).to_numpy(); rt = np.array([{"meme": .01, "alt": .001, "major": .0002}[lib.coin_class(k.split(":")[1])] + .0005 for k in w])
            gs = np.zeros(len(idx)); gs[ii] = w.sum(axis=1).to_numpy(); e = pd.concat([mat(drifted(-w.to_numpy(), ret, np.zeros_like(ret)), idx[ii], [SN(k) for k in w], rt), hedge_rows(gs, float(g[3] == "btc"), float(g[3] == "alt"), .0015)]); parts.append(e[e.ts.dt.year == y]); mean_g.append(round(float(gs[idx.year == y].mean()), 2))
        save(pd.concat(parts), ref, f"gross by year {mean_g}")
if book_ == "venue":
    go("round19/review_events"); import load; load.D = OUT; load.mm = lambda k: np.load(OUT / f"h_{k}.npy", mmap_mode="r").T; from venue import *; import venue as VN
    E_ = events(); c, pk, tr, G = roll(E_); ref = csvr("round19/review_events/returns_venue_fade_corrected.csv"); c.index = pd.DatetimeIndex(c.index).tz_localize(None); print("corr", c.reindex(ref.index).corr(ref), pk); rows = []; by = {(T0[int(e.i)], e.sym): e for e in E_.itertuples()}
    for t in tr.itertuples():
        e = by[(t.t, t.sym)]; i, j, n = int(e.i), int(e.j), int(t.hrs); hed = pk[t.t.year][2]; o = pd.Series(np.asarray(op[i:i + n + 1, j], float)).ffill().to_numpy(); x = T0[min(i + n, N - 1)]
        rows += [(t.t, t.sym, -.1, .0015), (x, t.sym, .1 * o[-1] / o[0], .0015)]
        if hed:
            m = members(i, 41, 100); p0 = np.asarray(op[i, m], float); m = m[np.isfinite(p0)]; p0 = p0[np.isfinite(p0)]; q = pd.DataFrame(np.asarray(op[i:min(i + n, N - 1) + 1, m], float)).ffill().to_numpy()[-1] / p0
            rows += [(t.t, S[a], .1 / len(m), .001) for a in m] + [(x, S[a], -.1 * b / len(m), .001) for a, b in zip(m, q)]
    save(rows, ref)
if book_ == "rotation":
    go("round19/trend"); os.environ["KIND"] = "spotx"; from combo import *
    W = bookr(picks()["sharpe"]); a, to, g = exact(W); ref = csvr("round19/trend/returns_rotation.csv"); a.index = a.index.tz_localize(None); print("corr", a.reindex(ref.index).corr(ref), "side", np.unique(SIDE))
    ix = M.idx.tz_localize(None); G0 = np.nan_to_num(W); Dc = pd.read_parquet("data/sw_core.parquet"); _, p = rolling(Dc, 2020, k=20, how="sharpe")
    w0 = pd.concat([sum(core.weights(**core.G[int(i)]) for i in b)[lambda x: x.index.year == y] / len(b) for y, b in p.items()]).reindex(core.r.index).fillna(0); w0.index = w0.index.tz_localize(None); w0 = w0.reindex(ix).fillna(0)
    held = np.vstack([np.zeros(W.shape[1]), np.where(np.isnan(OP[1:]), 0, G0[:-1])]); RT = np.nan_to_num(RET if isinstance(RET, np.ndarray) else RET.to_numpy()); col = [k.split(":")[-1] for k in M.cols]
    e = mat(drifted(held, RT), ix, col, SIDE); save(e[e.ts >= "2022"], ref["2022":])
    book_ = "rotation_trend"; ch = np.vstack([np.zeros(2), w0.to_numpy()[:-1]]); C2 = held.copy(); jb = [col.index("BTCUSDT"), col.index("ETHUSDT")]
    t = held.sum(1) + np.abs(ch).sum(1); s = np.minimum(1, 1 / np.maximum(t, 1e-9)); C2[:, jb] += ch; C2 *= s[:, None]; e = mat(drifted(C2, RT), ix, col, SIDE); save(e[e.ts >= "2022"], csvr("round19/trend/returns_rotation_plus_core.csv")["2022":])
