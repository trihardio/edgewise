"""Everything the paper books Winter Shield and Snapback Shield take from the research (src/lemma/forwardtest/us_shield.py). From the project root:

    .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore scripts/research/round20/wire_us_shield.py <step>

fit      the four forecasts for 2026 and 2027, with the code of round 19's reviewer (review_wildcard/rebuild.py) -> config/round20/us_shield_<year>.npz
pick     the lab's January picks for 2026 and 2027 and its fund book on the last day -> config/round20/us_shield.json (run after fit)
check    the live module on the lab's own panel, day by day, against the lab's scores, sizes and weights
fixture  tests/fixtures/round20/us_shield.npz
"""
import json, pathlib, sys
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; CFG = ROOT / "config/round20"; REV = HERE.parent / "round19/review_wildcard"; LAB = HERE / "us_arb"
STEP = sys.argv[1]; sys.argv = ["x"]


def reviewer():
    """round 19's reviewer: his loader, features and stack. Both folders have a stress.py, so his comes in here only."""
    sys.path.insert(0, str(REV)); import rebuild
    return rebuild


def flat(b):
    """LightGBM's trees as one list of nodes; a leaf points at itself."""
    n = [[] for _ in range(5)]; roots = []
    for tree in b.dump_model()["tree_info"]:
        roots.append(len(n[0])); todo = [(tree["tree_structure"], None, 0)]
        while todo:
            x, up, side = todo.pop(); i = len(n[0])
            if up is not None: n[2 + side][up] = i
            leaf = "leaf_value" in x; assert leaf or x["decision_type"] == "<="
            for a, v in zip(n, (0 if leaf else x["split_feature"], np.inf if leaf else x["threshold"], i, i, x["leaf_value"] if leaf else 0.)): a.append(v)
            if not leaf: todo += [(x["left_child"], i, 0), (x["right_child"], i, 1)]
    return dict(feature=np.array(n[0], "i2"), cut=np.array(n[1]), left=np.array(n[2], "i4"), right=np.array(n[3], "i4"), value=np.array(n[4]), roots=np.array(roots, "i4"))


def fit():
    rb = reviewer(); lgb = rb.lgb; d = rb.load(); F, elig, cost, r, disc = rb.features(d); X = rb.stack(F, elig).fillna(0); saved = pd.read_pickle(REV / "data/pred.pkl")["P"]
    clip = {k: 5 * float(np.nanstd((x.where(elig).sub(x.where(elig).mean(axis=1), axis=0)).to_numpy())) for k, x in F.items()}
    ii, jj = np.nonzero(elig.to_numpy()); dates = elig.index; adj = d["adj"].ffill(); yr = dates.year.to_numpy()[ii]; out = {2026: {}, 2027: {}}
    for H_ in (5, 10):
        fut = (adj.shift(-1 - H_) / adj.shift(-1) - 1).clip(-.3, .3); ex = fut.sub(fut.where(elig).mean(axis=1), axis=0).to_numpy()[ii, jj]
        for y in out:
            tr = (ii + 1 + H_ < np.searchsorted(dates, pd.Timestamp(y, 1, 1))) & np.isfinite(ex); A = X[tr]; mu, sd = A.mean(), A.std() + 1e-9
            Z = ((A - mu) / sd).to_numpy("float64"); t = ex[tr]; k = 100.0 * len(Z) / 1e3; w = np.linalg.solve(Z.T @ Z + k * np.eye(Z.shape[1]), Z.T @ (t - t.mean())); del Z
            g = lgb.train(dict(objective="l2", learning_rate=.03, num_leaves=15, min_data_in_leaf=500, bagging_fraction=.7, bagging_freq=1, feature_fraction=.6, lambda_l2=10, num_threads=2, verbose=-1, seed=0), lgb.Dataset(A, t), 200)
            out[y] |= {f"lin{H_}_mean": mu.to_numpy(), f"lin{H_}_sd": sd.to_numpy(), f"lin{H_}_w": w} | {f"lgb{H_}_{a}": v for a, v in flat(g).items()}
            print(y, H_, "rows", int(tr.sum()), "last label day", dates[ii[tr].max()].date(), flush=True)
            if y == 2026:
                te = yr == y
                for n, p in ((f"lin{H_}", ((X[te] - mu) / sd).to_numpy() @ w), (f"lgb{H_}", g.predict(X[te]))): print("  2026", n, "largest gap to the reviewer's forecasts", np.abs(p - saved[n].to_numpy()[ii[te], jj[te]]).max())
    for y, m in out.items():
        np.savez_compressed(CFG / f"us_shield_{y}.npz", facts=np.array(list(F)), clip=np.array(list(clip.values())), **m); print(y, (CFG / f"us_shield_{y}.npz").stat().st_size, "bytes")


def lab():
    """the lab's modules: tilt (scores), chain (the yearly choice), rebal (the book with equal slots each quarter)"""
    sys.path.insert(0, str(LAB)); import tilt, chain, rebal
    return tilt, chain, rebal


def book():
    """the lab's fund book in the version of its picks (mean of three, 10 funds, 1% tilt, five warnings)"""
    T, ch, rb = lab(); sig = T.ens - np.nan_to_num(T.Bf - 1) * (T.gm.to_numpy()[:, None] * .01); C = T.p["C"].astype("f8")
    x, W, _ = rb.bookq(sig, T.R, C, 10, 2, T.s0); s = T.sized(pd.Series(x, T.ix), W, [], None, None, .20, 40, 1.0)[1]
    return T, ch, sig, C, x, W, s


def pick():
    T, ch, sig, C, x, W, s = book(); A = pd.read_pickle(T.D / "famq_c1_d1.pkl"); _, pk = ch.chain(A[[c for c in A if c[5] > 0]])
    import winter; from itertools import product                 # fam_w and gr of winter2.py, not imported: that file writes the lab's return files
    B = pd.DataFrame({k: winter.lev(*k) for k in product((1205, 1210, 1215, 1220), (110, 120, 131, 215), (1.5, 2.))}); B[(0, 0, 1.)] = winter.x
    wk = {y: np.log1p(B[B.index.year < y]).mean().idxmax() for y in (2026, 2027)}
    print("shield", {y: pk[y] for y in wk}, "window", wk, "last day", T.ix[-1].date())
    sd = [float(v) for v in T.sd]; i = np.flatnonzero(W[-1] > 0); syms = T.p["syms"]; last = len(T.ix) - 1 - np.isfinite(T.p["px"][::-1]).argmax(0)
    funds = [str(k) for k, n in zip(syms, last) if n > len(T.ix) - 30]; print("funds without a price in the last 30 sessions, left out:", [str(k) for k in syms if str(k) not in funds])
    (CFG / "us_shield.json").write_text(json.dumps(dict(
        about="Winter Shield and Snapback Shield, round 20 (scripts/research/round20/wire_us_shield.py pick). picks: the lab's January choice for each year, on the years before it (2027: data to 21 December 2026). "
              "scale: the lab's spreads of the four-model mix, the 5-day ridge and the halved gap. seed: the lab's own fund book on its last day; it gives a new account the book's recent volatility.",
        picks={str(y): dict(forecast=pk[y][0], funds=int(pk[y][1]), tilt=float(pk[y][2]), warnings=pk[y][3], volatility=float(pk[y][5]), start=int(wk[y][0]), end=int(wk[y][1]), times=float(wk[y][2])) for y in wk},
        scale=sd, seed=dict(day=str(T.ix[-1].date()), size=float(s.iloc[-1]), returns=[round(float(v), 8) for v in x[-160:]], hold={str(syms[k]): round(float(W[-1][k]), 6) for k in i}), funds=funds)), encoding="utf-8")


def raw():
    """the panel of round 19's reviewer as Yahoo gave it, in the live module's names, with SPY and HYG"""
    d = reviewer().load(fix=False); y = lambda s: pd.read_parquet(LAB / f"data/yh/{s}.parquet").adj
    return {k: d[k] for k in ("high", "low", "close", "volume", "div", "nav")}, y("SPY"), y("HYG")


def live():
    sys.path.insert(0, str(ROOT / "src")); from lemma.forwardtest import us_shield
    return us_shield


DAYS = ["2024-03-15", "2024-12-31", "2025-01-02", "2025-04-08", "2025-08-20", "2025-12-12", "2025-12-15", "2026-01-02", "2026-02-13", "2026-06-30", "2026-10-15", "2026-12-18", "2026-12-21"]


def check():
    us = live(); T, ch, sig, C, x, W, s = book(); X, spy, hyg = raw(); syms = pd.Index(T.p["syms"].astype(str)); S = pd.DataFrame(np.where(T.elig, sig, np.nan), T.ix, syms)
    X = us.repair(X)                                             # on the whole history: Yahoo has already rescaled old prices for later splits, which a live read of that day would not show
    print("1. raw files to score, on the 896 sessions a live read gives. Years before 2026 have no saved forecasts, so their score uses the lab's.")
    for day in DAYS:
        t = T.ix.get_loc(day); y = pd.Timestamp(day).year; saved = pd.DataFrame(dict(mix=T.p["mix"][t], lin5=T.p["lin5"][t]), syms); own = us.forecasts
        if y < 2026: us.forecasts = lambda f, year: saved.reindex(f.index)
        m = {k: v.loc[:day].tail(896) for k, v in X.items()}; b = us.base(m); got = us.score(m, spy, hyg); us.forecasts = own
        want = S.loc[day].dropna(); a = got["score"].reindex(want.index); f = us.facts(m, b)[b["elig"].iloc[-1]]; bt = us.betas(b["r"], us.average(b)).reindex(f.index); far = lambda u, v: f"{(u - v).abs().max():.1e}"
        print(day, "funds", len(want), len(got["score"]), "| score gap", far(a, want), "corr", round(a.corr(want), 6), "| mix gap", far(own(f, y).mix, saved.mix.reindex(f.index)) if y == 2026 else "-", "| beta gap", far(bt, pd.Series(T.Bf[t], syms).reindex(f.index)),
              "| cost gap", far(got["cost"].reindex(want.index), pd.Series(C[t], syms).reindex(want.index)), "| warnings", len(got["warned"]), round(5 * float(T.gm.iloc[t]), 2), "| same top ten", set(a.nlargest(10).index) == set(want.nlargest(10).index), flush=True)
    print("2. the slot book and its size on the lab's scores, all years")
    slots = [[None, 1.0] for _ in range(10)]; R = np.nan_to_num(T.R.astype("f8")); y = [1e-12] * 160; held = 1.0; gap = dict(weight=0.0, ret=0.0, size=0.0); q = T.ix.to_period("Q")
    for t in range(T.s0, len(T.ix)):
        f = S.iloc[t - 1].dropna(); c = pd.Series(C[t - 1], syms).dropna(); mv = us.choose(f, c, [k for k, _ in slots]); names = {k for k, _ in slots} | {k for _, k, _ in mv}
        r = us.turn(slots, dict(moves=mv, level=q[t] != q[t - 1], cost={k: float(c.get(k, .01)) for k in names}), dict(zip(syms, R[t]))); w = np.zeros(len(syms)); held = us.size(y, held, .20); y = [*y, r][-160:]
        for k, v in slots: w[syms.get_loc(k)] += v / sum(v for _, v in slots)
        gap = dict(weight=max(gap["weight"], np.abs(w - W[t]).max()), ret=max(gap["ret"], abs(r - x[t])), size=max(gap["size"], abs(held - s.iloc[t]) if t > T.s0 + 300 else 0))
    print("2003 to", T.ix[-1].date(), "largest gaps", gap, "| lab holds", sorted(syms[W[-1] > 0]), "| mine", sorted(k for k, _ in slots), flush=True)
    print("3. the two accounts, session by session, on the raw bars with the lab's scores, against the lab's fixed version of the 2026 pick")
    import winter; lab_ = pd.read_pickle(T.D / "famq_c1_d1.pkl")[("ens", 10, .01, "mean", "0", .20)].astype("f8"); irx = pd.read_parquet(HERE / "idx_regime/data/y/_IRX.parquet")["Close"]
    bars = {k: pd.DataFrame(dict(open=X["close"][k], high=X["high"][k], low=X["low"][k], close=X["close"][k], volume=X["volume"][k], div=X["div"][k].fillna(0), split=0.0)).dropna(subset=["close"]).assign(prev=lambda d: d.close.shift(1)) for k in syms}
    d = lab_.index; md = d.month * 100 + d.day; on = pd.Series(((md >= 1215) | (md <= 215)).astype(float), d); two = lab_ + on * (lab_ - winter.BIL.reindex(d).fillna(0) - .015 / 252) - on.diff().abs().fillna(0) * .0025
    bars["SPY"] = pd.DataFrame(dict(open=1., high=1., low=1., close=1., volume=1., div=0., split=0., prev=1.), T.ix); bars["^IRX"] = pd.DataFrame(dict(close=irx.reindex(T.ix).ffill()))  # only the sessions and the bill rate are read
    us.sb.yahoo = lambda names, start: {k: bars[k].loc[start - pd.Timedelta(days=10):] for k in names if k in bars}; us.quote = lambda *a: {}
    us.read = lambda e: dict(score=S.loc[e].dropna(), cost=pd.Series(C[T.ix.get_loc(e)], syms).dropna(), disc=S.loc[e], usual=S.loc[e], warned=[], repeated=0.0)
    for a, z in (("2025-11-03", "2026-03-31"), ("2026-01-05", "2026-12-21"), ("2020-01-02", "2021-03-01")):
        k = T.ix.get_loc(a); us.config()["seed"].update(day=a, size=float(s.iloc[k]), returns=[float(v) for v in x[k - 159:k + 1]], hold={syms[j]: float(W[k][j]) for j in np.flatnonzero(W[k] > 0)})
        for b, want in ((us.WINTER, two), (us.SNAPBACK, lab_)):
            L = us.copy.deepcopy(us.BLANK)
            for e in T.ix[k:T.ix.get_loc(z) + 1]: us.advance(b, L, (e.tz_localize("America/New_York") + pd.Timedelta(hours=21, minutes=30)).timestamp())
            e = pd.DataFrame(L["days"]).set_index("day"); r = e.ret_pct / 100; w = want.copy(); w.index = w.index.strftime("%Y-%m-%d"); r = r.iloc[1:]; w = w.reindex(r.index)   # the first day only buys
            print(b.rule, a, z, "| account %.1f%%, lab %.1f%%" % (100 * ((1 + r).prod() - 1), 100 * ((1 + w).prod() - 1)), "| daily correlation", round(float(r.corr(w)), 4), "| most invested", e.invested.max(), "| late", L["late"], "| funds", e.names.max(), "| trades", len(L["trades"]), flush=True)


FUNDS16 = ["ACP", "BGR", "BRW", "DHY", "GAB", "GOF", "IAF", "IGR", "KYN", "MGF", "MIN", "NAC", "PEO", "SRV", "TYG", "VKI"]


def fixture():
    """What tests/test_us_shield.py compares with: only the lab's and the reviewer's own code makes the answers here."""
    T, ch, sig, C, x, W, s = book(); rb = reviewer(); full = rb.load(fix=False); ix = T.ix; syms = T.p["syms"].astype(str); at = [list(syms).index(k) for k in FUNDS16]; o = dict(syms=syms, funds=np.array(FUNDS16))
    small = {k: v[FUNDS16].tail(620).astype("f4").astype("f8") for k, v in full.items()}; o |= {f"raw_{k}": small[k].to_numpy("f4") for k in ("high", "low", "close", "volume", "div", "nav")}
    F, ok, _, r, disc = rb.features(rb.repair({k: v.copy() for k, v in small.items()})); names = np.load(CFG / "us_shield_2026.npz")["facts"]
    o |= dict(days=ix[-620:].values.astype("datetime64[D]"), want_facts=np.stack([F[k].iloc[-1].to_numpy() for k in names], 1), want_ok=ok.iloc[-1].to_numpy(), want_cost=C[-1][at], want_beta=T.Bf[-1][at], avg=T.avg.to_numpy()[-620:],
              spy=pd.read_parquet(LAB / "data/yh/SPY.parquet").adj.reindex(ix).to_numpy()[-620:], hyg=pd.read_parquet(LAB / "data/yh/HYG.parquet").adj.reindex(ix).to_numpy()[-620:],
              want_warnings=np.stack([T.G[k].to_numpy()[-60:] for k in ("spy200", "avg100", "avg50", "cr50", "vol20")], 1).astype(bool))
    F, ok, *_ = rb.features({k: v.tail(700) for k, v in rb.repair(full).items()})
    for day in ("2026-01-15", "2026-10-15", "2026-12-21"):       # inside the window, outside with four warnings on, the last day
        t = ix.get_loc(day); e = T.elig[t]
        o |= {f"facts_{day}": np.stack([F[k].loc[day].to_numpy() for k in names], 1)[e].astype("f4"), f"mix_{day}": T.p["mix"][t][e], f"lin5_{day}": T.p["lin5"][t][e], f"gap_{day}": T.p["fm"][t][e], f"beta_{day}": T.Bf[t][e], f"warned_{day}": T.gm.iloc[t], f"score_{day}": sig[t][e]}
    a, z = ix.get_loc("2025-12-01"), ix.get_loc("2026-03-06"); S = np.where(T.elig, sig, np.nan)[a:z + 1]; use = np.isfinite(S).any(0) | (W[a:z + 1] > 0).any(0); u = np.flatnonzero(use)
    o |= dict(run_days=ix[a:z + 1].values.astype("datetime64[D]"), run_funds=syms[u], run_score=S[:, u].astype("f4"), run_cost=C[a:z + 1][:, u].astype("f4"), run_ret=T.R[a:z + 1][:, u].astype("f4"), run_weight=W[a:z + 1][:, u].astype("f4"), run_size=s.to_numpy()[a:z + 1], run_book=x[a - 159:z + 1])
    f = ROOT / "tests/fixtures/round20/us_shield.npz"; np.savez_compressed(f, **o); print(f.stat().st_size, "bytes", {k: np.shape(v) for k, v in o.items()})


if __name__ == "__main__":
    globals()[STEP]()
