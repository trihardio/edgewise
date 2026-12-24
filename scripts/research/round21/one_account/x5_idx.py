"""Trade lists of the nine IDX paper books, from the reviewers' own simulators. x5_idx.py <book>. Writes data/I_<book>.parquet: day (of the fill), code, dw (signed share of the book's equity), and data/IR_<book>.csv."""
import sys; sys.dont_write_bytecode = True
import os
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R = ME.parents[1]; OUT = ME / "data"; bk = sys.argv[1]; A0 = pd.Timestamp("2019-01-01")
def go(d): os.chdir(R / d); sys.path.insert(0, str(R / d))
def csvr(p, R=R): return pd.read_csv(R / p, index_col=0, parse_dates=True).iloc[:, 0]          # R is fixed here: some labs import another R
def save(rows, ref, nm=None):
    e = pd.DataFrame(rows, columns=["day", "code", "dw"]); e["day"] = pd.DatetimeIndex(e.day).astype("datetime64[s]"); e["code"] = e.code.astype(str).str.replace("IDX:", "").str.replace(".JK", ""); e = e[(e.day >= A0) & (e.dw.abs() > 1e-6)]
    e = pd.concat([e[e.dw > 0].groupby(["day", "code"], as_index=False).dw.sum(), e[e.dw < 0].groupby(["day", "code"], as_index=False).dw.sum()]); nm = nm or bk; e.to_parquet(OUT / f"I_{nm}.parquet"); ref[A0:].rename("ret").rename_axis("date").to_csv(OUT / f"IR_{nm}.csv")
    y = (e.day.max() - e.day.min()).days / 365; print(nm, len(e), "trades", e.day.min().date(), e.day.max().date(), "turnover a year", round(e.dw.abs().sum() / y, 1), "bought", round(e.dw[e.dw > 0].sum() / y, 1), "sold", round(-e.dw[e.dw < 0].sum() / y, 1), flush=True)
if bk == "leaders":
    go("round19/review_idx52w"); from chain import roll; import mysim as m
    r = pd.read_parquet(m.ME / "data/m4.parquet")[:"2026-12-21"]["2006":]; inv = pd.read_csv(m.ME / "data/m4_inv.csv", index_col=0).iloc[:, 0]; yr = r.index.year; N = np.array([c.split("|") for c in r.columns]); picks = {"leaders_rolling": {}, "leaders_five": {}}
    f5 = [i for i, c in enumerate(r.columns) if "|N5|py|" in c]; X = r.to_numpy(float)
    for y in range(2019, 2027):
        p = X[yr < y]; s = p.mean(0) / (p.std(0) + 1e-9); picks["leaders_rolling"][y] = [r.columns[k] for k in np.argsort(-s, kind="stable")[:40]]; q = s[f5]; q = sum(pd.Series(q).groupby(N[f5][:, i]).transform("mean") for i in range(N.shape[1])).to_numpy(); picks["leaders_five"][y] = [r.columns[f5[int(np.argsort(-q, kind="stable")[0])]]]
    need = sorted({v for d in picks.values() for y in d for v in d[y]}); print(len(need), "versions to run", flush=True)
    x = pd.read_csv(m.ME.parent / "idx52w/data/jkse.csv", index_col=0, parse_dates=True).close; I = x.reindex(m.days, method="ffill"); i50, i200 = I.rolling(50).mean(), I.rolling(200).mean(); G = {"none": np.ones(m.nd, bool), "br3": m.breadth > .3, "br4": m.breadth > .4, "x50": (I > i50).to_numpy(), "bull": ((I > i200) & (i50 > i200)).to_numpy()}
    base = m.uni & (m.s50 > m.s200) & (m.C > m.s50) & (m.C >= .95 * m.hc250); rows = {k: [] for k in picks}
    for v in need:
        q, g, n, py, ch, st, tm = v.split("|"); e = base & (m.prk >= float(q)) & G[g][:, None]; e = e & (m.r5 < .2) if ch == "nc" else e; n = int(n[1:]); log = []; m.run(slots=n, pyr=py == "py", cap=2 / n, stopk=int(st[1:]), trail=float(tm[1:]), sel=e, start="2018-06-29", trades=log)
        for b in picks:
            on = {y for y in picks[b] if v in picks[b][y]}; k = len(picks[b][2019])
            for a, z, c, ret, _, w in log:
                if a.year in on: rows[b].append((a, c, w / k))
                if z.year in on: rows[b].append((z, c, -w * (1 + ret) / k))
    save(rows["leaders_rolling"], csvr("round19/review_idx52w/returns_rebuilt_best_40.csv"), "leaders_rolling"); save(rows["leaders_five"], csvr("round19/review_idx52w/returns_rebuilt_five_pyramid.csv"), "leaders_five")
if bk == "neural":
    go("round19/review_ml_idx"); sys.argv = ["rolling", "fin"]; from sim import *; import rolling as RL
    S, g = RL.scores("fin"); r_ = pd.read_parquet(RL.ME / "data/grid_fin.parquet"); y = r_.index.year
    for how, lab, nm, f in (("sharpe", "WIN", "neural_rank", "neural_rank_book"), ("growth", "MOON", "neural_three", "neural_three")):
        pk = {Y: RL.pick(r_, y, Y, how) for Y in range(2011, 2027)}; plan = {Y: RL.SH[pk[Y].split("|", 1)[1]] for Y in pk}; plan[2010] = plan[2011]; SS = np.vstack([S[pk.get(Y, pk[2011]).split("|")[0]][days.year == Y] for Y in sorted(set(days.year))]); log = []
        r = sim(SS, g, plan=plan, log=log, start="2018-01-02"); eq = (1 + r).cumprod().shift().fillna(1); ref = csvr(f"round19/review_ml_idx/returns_rebuilt_{f}.csv"); print("corr", r["2019":].corr(ref["2019":])); rows = []
        for a, z, c, ret, w in log: w0 = w / eq.asof(a); rows += [(a, c, w0), (z, c, -w * (1 + ret) / eq.asof(z))]
        save(rows, ref, nm)
if bk == "state":
    go("round19/review_rescue_stocks"); from book import *
    D = load("splice"); F = features(D); days = pd.DatetimeIndex(D["days"]); t1 = days.searchsorted(pd.Timestamp("2003-01-01")); nm_ = np.load(ME / "data/splice.npz", allow_pickle=True); key = [k for k in nm_.files if nm_[k].shape == (D["C"].shape[1],) and nm_[k].dtype.kind in "UO"]; print("names in", key); names = nm_[key[0]]
    def rowsof(R, F, ref, out):
        x, P = chain(R); print("corr", x.reindex(ref.index).corr(ref)); rows = []; runs = {}
        for y in range(2019, 2027):
            for v in P[y]:
                v = tuple(v) if not isinstance(v, str) else (v.split("|")[0], *map(int, v.split("|")[1:]))
                if v not in runs: eq, _, tr = run(D, F, v, t1); runs[v] = (eq, tr.copy())
                eq, tr = runs[v]
                for j, a, z, ret, pn in tr:
                    j, a, z = int(j), int(a), int(z); c = pn / ret if abs(ret) > 1e-12 else 0
                    if days[a].year == y: rows.append((days[a], names[j], c / eq[a - 1] / 5))
                    if days[z].year == y: rows.append((days[z], names[j], -c * (1 + ret) / eq[z - 1] / 5))
        save(rows, ref, out)
    R1 = pd.read_parquet(ME / "data/grid_splice.parquet"); rowsof(R1, F, csvr("round19/review_rescue_stocks/returns_trend_splice.csv"), "trend_state")
    F = features(D, state=False, breadth=0); fire = np.load(ME / "data/sig.npz")["S"].any(0); liq = F["cand"].copy(); base = {q: np.where(fire & liq, F[q], np.nan).astype(np.float32) for q in ("mom", "calm")}; pr = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(np.float32)  # noqa
    base["sum"] = pr(base["mom"]) + pr(base["calm"]); F.update(base); F["cand"] = fire & liq; rowsof(pd.read_parquet(ME / "data/grid_rescue.parquet"), F, csvr("round19/review_rescue_stocks/returns_rescue_splice.csv"), "rescue")
if bk == "events":
    go("round19/review_events"); import itertools; from idx import *
    m = load(); a = feed(); S = sigS(m, a); score = lambda r: r.mean() / r.std() if r.std() > 0 else -9; RP = {}  # noqa
    for ma, tr, h, g in itertools.product((0, .05), (.15, .25, 9), (60, 90, 120), (False, True)): RP[ma, tr, h, g] = (sigP(m, a, ma=ma, gate=g), tr, h)
    RH = {(y, b): sigH(m, y, b) for y in (.05, .08, .1) for b in (60, 45)}; one = {k: book(m, s, trail=t, hold={"P": h, "S": 60, "H": 60})[0] for k, (s, t, h) in RP.items()}; oh = {k: book(m, s)[0] for k, s in RH.items()}; rows, ch = [], []; ix = m["close"].index
    for y in range(2024, 2027):
        p = max(one, key=lambda k: score(one[k]["2023-07":str(y - 1)])); q = max(oh, key=lambda k: score(oh[k]["2022":str(y - 1)])); s, t, h = RP[p]; B = {n: book(m, s + S + RH[q], slots=n, trail=t, hold={"P": h, "S": 60, "H": 60}) for n in (10, 20, 30)}; n = max(B, key=lambda n: score(B[n][0]["2023-07":str(y - 1)])); ch.append(B[n][0][str(y)])
        for w in B[n][1].itertuples():
            if ix[w.i].year == y: rows.append((ix[w.i], w.code, 1 / n))
            if ix[w.o].year == y: rows.append((ix[w.o], w.code, -(1 + w.ret) / n))
    ref = csvr("round19/review_events/returns_idx_event_book_rebuilt.csv"); c = pd.concat(ch); print("corr", c.reindex(ref.index).corr(ref)); save(rows, ref, "events")
if bk == "vote":
    go("round20/review_idx_improve"); import run2 as K
    D = K.load(); d = D["days"]; B = K.Book(D, np.load(K.ME / "data/net_lab.npy")); W = np.load(K.ME / "data/final_W.npz")["W"].astype(float); q = B.run(W); ref = csvr("round20/review_idx_improve/returns_rebuilt_idx_vote_book.csv"); print("corr", pd.Series(q["ret"], d).reindex(ref.index).corr(ref))
    H = q["H"].astype(float); nm = np.load(K.ME / "data/panel.npz", allow_pickle=True)["names"]; Cf = pd.DataFrame(D["C"]).ffill().to_numpy(); r = np.nan_to_num(Cf[1:] / Cf[:-1] - 1); g = 1 + q["ret"][1:]; T = H[1:] - H[:-1] * (1 + r) / g[:, None]; T = np.vstack([H[:1], T]); T[np.abs(T) < 2e-4] = 0
    t, j = np.nonzero(T); save([(d[a], nm[b], T[a, b]) for a, b in zip(t, j)], ref, "vote"); print("turnover in its own engine", round(float(q["turn"][d >= A0].mean() * 243), 1))
if bk == "quarter":
    go("round20/review_idx_ownership"); src = (R / "round20/review_idx_ownership/r11.py").read_text().split("print(\"claimed picks")[0].replace(".to_csv(D.parent / \"returns_quarter_opener_rebuilt.csv\")", ""); ns = {"__name__": "r11"}; exec(compile(src, "r11", "exec"), ns); t = ns["t"]
    save([x for q in t.itertuples() for x in ((q.buy, q.code, q.w), (q.sell, q.code, -q.w * (1 + q.ret)))], csvr("round20/review_idx_ownership/returns_quarter_opener_rebuilt.csv"), "quarter_opener")
