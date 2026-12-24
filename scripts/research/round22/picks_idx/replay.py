"""Replays the Screener's IDX swing scan on every past session with the app's own rule code (build_signals) and a vectorised copy of the six chart checks and the trade grade.
   replay.py run <part> <parts>   -> data/rows_<part>.parquet: one row per stock, session and rule file that the scan would have listed (70% or more of the conditions)
   replay.py check                compares 300 random rows with scan.evaluate, hunt.confirmations and tradegrade.grade_trade on bars cut at that session"""
import sys, time, warnings
warnings.filterwarnings("ignore")
from base import *
from lemma.data import breadth, foreign
from lemma.strategies.spec import build_signals
from lemma.screener import scan, tradegrade
from lemma.ta import indicators as ind, structure as st, zones, volatility as vol
B = pd.read_csv(D / "breadth.csv", index_col="date", parse_dates=["date"]); breadth.table = lambda market="idx": B
foreign.hold({"net": pd.read_parquet(D / "f_net.parquet"), "value": pd.read_parquet(D / "f_value.parquet")})
days = pd.DatetimeIndex(np.load(D / "days.npy")); names = np.load(D / "names.npy"); A = {q: np.load(D / f"{q}.npy", mmap_mode="r") for q in "OHLCRV"}
STR = scan.strategies("idx", "swing"); PTS = tradegrade.STRATEGY_POINTS; CUT = dict((g, n) for n, g in tradegrade.GRADE_CUTS)

def frame(j):
    """The bars the app would have had: filled flat, without volume, on a session the stock did not trade."""
    c = pd.Series(np.asarray(A["C"][j], "float64"), days); a, b = c.first_valid_index(), c.last_valid_index()
    if a is None: return None
    x = pd.DataFrame({k: np.asarray(A[q][j], "float64") for k, q in zip(("open", "high", "low", "close", "volume"), "OHLCV")}, index=days)[a:b]
    f = x.close.ffill()
    for k in ("open", "high", "low", "close"): x[k] = x[k].fillna(f)
    x["volume"] = x.volume.fillna(0.); x.attrs.update(symbol=f"IDX:{names[j]}", ppy=242); return x

def flags(df, bench):
    c, v = df.close, df.volume; e5, e2 = ind.ema(c, 50), ind.ema(c, 200); n = np.arange(len(c))
    trend = (n >= 209) & (c > e2) & (e5 > e2) & (e5 > e5.shift(10))
    def two(x, kind):
        p = st._pivots(x, 3, kind).dropna(); return p.reindex(df.index).ffill(), p.shift(1).reindex(df.index).ffill()
    (h1, h0), (l1, l0) = two(df.high, "high"), two(df.low, "low"); stru = (h1 > h0) & (l1 > l0)
    a20 = v.shift(1).rolling(20).mean(); a20 = a20.where(a20 != 0); volu = ((v / a20 >= 1.5) | (v.rolling(3).mean() / a20 >= 1.3)) & (n >= 21)
    lev = np.zeros(len(c), bool)
    for s in (zones.in_ob_bull(df), zones.in_demand(df), st.in_fvg_bull(df), zones.near_support(df), zones.golden_zone(df)): lev |= s.fillna(False).astype(bool).to_numpy()
    lev = lev | np.r_[False, lev[:-1]]
    rs = (c / c.shift(20) - 1 - bench.reindex(df.index)) > 0
    y = vol.yang_zhang(df, 20, 242.).to_numpy(); w = np.lib.stride_tricks.sliding_window_view(np.r_[np.full(249, np.nan), y], 250); m = np.isfinite(w).sum(1); q = 100 * (w < y[:, None]).sum(1) / np.maximum(m, 1)
    vola = (m >= 100) & np.isfinite(y) & (q >= 10) & (q <= 90)
    return np.column_stack([trend, stru, volu, lev, rs, vola]).astype(bool)

def bench():
    C = pd.DataFrame(np.load(D / "C.npy").T, days).ffill(limit=20); val = (pd.DataFrame(np.load(D / "R.npy").T, days) * pd.DataFrame(np.load(D / "V.npy").T, days)).fillna(0.)
    v20 = val.rolling(20).median(); np.save(D / "v20.npy", v20.to_numpy("float32")); return (C / C.shift(20) - 1).where(v20 >= scan.IDX_LIQUID).median(axis=1)

def grade(sg, share, agree, rr):
    """tradegrade.grade_trade on arrays: score and letter place (0 = A)."""
    s = PTS.get(sg, 0) + 30 * np.clip((share - .5) / .5, 0, 1) + 20 * agree / 6 + 20 * np.clip((rr - 1) / 2, 0, 1); s = np.round(s, 1)
    g = np.select([s >= 80, s >= 65, s >= 50, s >= 35], [0, 1, 2, 3], 4); cap = 3 if sg not in PTS else max(0, "ABCDF".index(sg) - 1); return s, np.maximum(g, cap)

def tk(p): return np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25)

def plans(df, ok, spec, g, rq):
    """Each row traded by its own plan, like backtest/engine.py: buy stop one tick over the bar's high for two sessions or the next open, stop, exit rule, time stop, break-even, part sold at 4R.
       Returns net R, net %, sessions held, best R before the exit (all after 0.15% + 0.25% and one tick a side); NaN when nothing was bought or the trade is still open. rq: quoted price over table price."""
    o, h, l, c, v = (df[q].to_numpy("float64") for q in ("open", "high", "low", "close", "volume")); n = len(c); dist = g.stop_dist.to_numpy("float64")[ok]; stp = (spec.raw.get("entry") or {}).get("stop"); m = spec.exit.get("manage") or {}
    H = int(spec.exit.get("time_stop_bars") or 60); xl = g.exit_long.fillna(False).to_numpy(bool); t = tk(np.nan_to_num(c * rq, nan=1.)) / rq                                    # one tick in table prices
    lock = np.zeros(n, bool); lock[1:] = (h[1:] == l[1:]) & (c[1:] >= 1.065 * c[:-1]); ld = np.zeros(n, bool); ld[1:] = (h[1:] == l[1:]) & (c[1:] <= .935 * c[:-1]); quiet = v <= 0
    e = np.full(len(ok), n); px = np.full(len(ok), np.nan)
    for q in range(2 if stp else 1):
        i = ok + 1 + q; w = (e == n) & (i < n); i = np.minimum(i, n - 1)
        if stp: sp = h[ok] + t[ok]; hit = w & (h[i] >= sp) & ~lock[i] & ~quiet[i]; px[hit] = np.maximum(o[i], sp)[hit]
        else: hit = w & ~lock[i] & ~quiet[i]; px[hit] = o[i][hit]
        e[hit] = i[hit]
    K = np.arange(H + 1); I = e[:, None] + K; inn = I < n; I = np.minimum(I, n - 1); ent = px + t[ok]; st0 = ent - dist; O, HH, L = o[I], h[I], l[I]
    best = np.maximum.accumulate(np.where(inn, HH, -np.inf), 1); reach = (best - ent[:, None]) / dist[:, None]; prev = np.column_stack([np.full(len(ok), -np.inf), reach[:, :-1]]); S = np.repeat(st0[:, None], H + 1, 1)
    if m.get("breakeven_at_r"): S = np.where(prev >= m["breakeven_at_r"], np.maximum(S, (ent * 1.004 + 2 * t[ok])[:, None]), S)
    op = O.copy(); op[:, 0] = px; hs = inn & ((L <= S) | (op <= S)) & ~ld[I] & ~quiet[I]                                                                                  # a locked or silent session has no buyer
    rule = np.column_stack([np.zeros(len(ok), bool), xl[I[:, :-1]]]); rule[:, H] = True; rule = np.logical_or.accumulate(rule, 1); hr = inn & rule & ~ld[I] & ~quiet[I]; hr[:, 0] = False
    a = np.where(hs.any(1), hs.argmax(1), 10**6); b = np.where(hr.any(1), hr.argmax(1), 10**6); r = np.arange(len(ok)); u = np.minimum(a, b); done = np.isfinite(px) & (u < 10**6); u = np.minimum(u, H)
    byrule = b <= a; ex = np.where(byrule, O[r, u], np.minimum(op[r, u], S[r, u])); ts = t[I[r, u]]; net = (ex - ts) * .9975
    if m.get("partials"): p0 = m["partials"][0]; four = (u >= 1) & (reach[r, np.maximum(u - 1, 0)] >= p0["at_r"]); net = np.where(four, p0["pct"] / 100 * (ent + p0["at_r"] * dist - ts) * .9975 + (1 - p0["pct"] / 100) * net, net)
    cost = ent * 1.0015; R = np.where(done, (net - cost) / dist, np.nan); mx = np.where(done, np.where(u > 0, reach[r, np.maximum(u - 1, 0)], 0), np.nan); return R, np.where(done, net / cost - 1, np.nan), np.where(done, u + 1, 0), np.maximum(mx, 0), np.where(e < n, e - ok, 0)

def one(j, bn):
    df = frame(j)
    if df is None or len(df) < 60: return []
    rq = (pd.Series(np.asarray(A["R"][j], "float64") / np.asarray(A["C"][j], "float64"), days)[df.index[0]:df.index[-1]].ffill()).to_numpy(); F = None; out = []; a0 = days.get_loc(df.index[0]); n = np.arange(len(df))
    for k, s in enumerate(STR):
        sp = s["parsed"]
        try: g = build_signals(sp, df)
        except Exception as e: print(names[j], s["name"], type(e).__name__, str(e)[:80]); continue
        cols = [c for c in g.columns if c.startswith("long_rule::") or c.startswith("long_conf::")]; M = g[cols].fillna(False).to_numpy(bool)
        sh = M.mean(1); dist = g.stop_dist.to_numpy("float64"); c = df.close.to_numpy()
        ok = np.flatnonzero((sh >= scan.MIN_SHARE) & (n >= 59) & (df.volume.to_numpy() > 0) & np.isfinite(dist) & (dist > 0) & (dist < c))
        if not len(ok): continue
        if F is None: F = flags(df, bn)
        ag = F[ok].sum(1); sc, le = grade(s["grade"], sh[ok].round(3), ag, 2.0); miss = (~M[ok] * (1 << np.arange(M.shape[1]))).sum(1)
        out.append(pd.DataFrame(dict(i=a0 + ok, j=j, k=k, share=sh[ok].round(3), fired=g.long_entry.to_numpy()[ok].astype(bool), dist=dist[ok] / c[ok], flags=(F[ok] * (1 << np.arange(6))).sum(1), agree=ag, score=sc, grade=le, miss=miss)).assign(**dict(zip(("pr", "ppct", "pbars", "best", "bought"), plans(df, ok, sp, g, rq)))))
    return out

if __name__ == "__main__":
    if sys.argv[1] == "bench": bench().to_csv(D / "bench.csv", header=["b"], index_label="date"); sys.exit()
    bn = pd.read_csv(D / "bench.csv", index_col="date", parse_dates=["date"]).b
    if sys.argv[1] == "run":
        p, n = int(sys.argv[2]), int(sys.argv[3]); t = time.time(); out = []
        J = range(p, len(names), n)
        if len(sys.argv) > 4: J = list(J)[:int(sys.argv[4])]
        for j in J: out += one(j, bn)
        r = pd.concat(out, ignore_index=True).astype({"i": "int32", "j": "int16", "k": "int8", "share": "float32", "dist": "float32", "flags": "int8", "agree": "int8", "score": "float32", "grade": "int8", "miss": "int32", "pr": "float32", "ppct": "float32", "pbars": "int16", "best": "float32", "bought": "int8"})
        f = D / f"rows_{p}.parquet"; r.to_parquet(D / f"rows_{p}.tmp"); (D / f"rows_{p}.tmp").rename(f); print(p, len(list(J)), "stocks", len(r), "rows", "fired", int(r.fired.sum()), round(time.time() - t), "s")
    if sys.argv[1] == "engine":                                                             # fired rows against the official engine, trade by trade
        from lemma.backtest import engine
        r = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("rows_?.parquet"))]); r = r[r.fired]; dr = []; mis = 0; tot = 0
        for j in np.random.default_rng(3).choice(r.j.unique(), 60, replace=False):
            df = frame(j)
            for k, s in enumerate(STR):
                q = r[(r.j == j) & (r.k == k)]
                if not len(q): continue
                t = engine.run(s["parsed"], df, f"IDX:{names[j]}").trades
                if tot == 0: print(list(t.columns))
                for x in t.to_dict("records"):
                    if x.get("reason") == "end_of_data" or x.get("exit_reason") == "end_of_data": continue
                    tot += 1; d0 = days.get_loc(pd.Timestamp(x["entry_time"])); y = q[(q.i + q.bought == d0) & (q.bought > 0)][::-1]
                    if not len(y): mis += 1; continue
                    y = y.iloc[0]; dr.append((names[j], s["name"][:18], str(days[y.i])[:10], x["r"], y.pr, x.get("reason") or x.get("exit_reason")))
        z = pd.DataFrame(dr, columns=["n", "s", "d", "eng", "mine", "why"]); z["diff"] = z.mine - z.eng; print("engine trades", tot, "without a row", mis, "mean R engine", z.eng.mean().round(3), "mine", z.mine.mean().round(3), "median abs diff", z["diff"].abs().median().round(3), "share over 0.25R apart", (z["diff"].abs() > .25).mean().round(3)); z = z.sort_values("diff"); print(pd.concat([z.head(9), z.tail(9)]).round(2).to_string())
    if sys.argv[1] == "check":
        from lemma.screener import hunt
        cfg = hunt.config(); r = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("rows_?.parquet"))]); q = pd.concat([r[r.i > 2000].sample(200, random_state=1), r[r.fired & (r.i > 2000)].sample(100, random_state=2)]); bad = {}; mx = 0
        for x in q.itertuples():
            df = frame(x.j); df = df[:days[x.i]]; df.attrs.update(symbol=f"IDX:{names[x.j]}", ppy=242); s = STR[x.k]
            e = scan.evaluate(s["parsed"], df, ("long",), scan.MIN_SHARE); cf = hunt.confirmations(df, "long", cfg, float(bn.iloc[x.i]))["flags"]; fl = [cf[k] for k in ("trend", "structure", "volume", "level", "relative_strength", "volatility")]
            if not e: bad["none"] = bad.get("none", 0) + 1; continue
            e = e[0]; g = tradegrade.grade_trade({**e["plan"], "value_traded": 1e10, "market": "idx"}, s["grade"], e["share"], cf); mine = [bool(x.flags >> b & 1) for b in range(6)]
            for nm, a, b in [("share", e["share"], round(float(x.share), 3)), ("fired", e["fired"], x.fired), ("score", g["score"], round(float(x.score), 1)), ("grade", g["grade"], "ABCDF"[x.grade])] + [(f"flag{b}", fl[b], mine[b]) for b in range(6)]:
                if a != b: bad[nm] = bad.get(nm, 0) + 1
            pl = e["plan"]; mx = max(mx, abs((pl["entry"] - pl["stop"]) / df.close.iloc[-1] - x.dist))
        print("rows checked", len(q), "differences", bad, "largest stop difference", mx)
