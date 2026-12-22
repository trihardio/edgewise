"""Make a quarter's model file for edgewise.forwardtest.ml_crypto with the lab's own procedure (menu.py, final.py, pick.py, pick5.py).

    python heavy.py ../../../.venv/bin/python wiring_ml/train.py 2027Q2        (from this folder's parent)

Run it on the last day of the quarter before, or later: only days that ended before today are read, and the file never uses more than
the lab would (book returns to two days before the quarter, 14-day outcomes complete 3 days before it). A first quarter also chooses
that year's versions on all returns so far and rewrites the file of the quarter before it, whose days are still held in January.
Writes config/round19/ml_crypto.json, ml_crypto_waves.npz and ml_crypto_<quarter>.npz. An existing choice is never changed.
The trees of a quarter are kept as data/trees_<quarter>_*.txt and not fitted twice: delete them to fit them again on later days."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel_ext import *  # noqa: E402,F403
from build_wide import build  # noqa: E402
from rff import Rff  # noqa: E402
from sdf import chain, rule  # noqa: E402
from menu import HS, LAM, LIN, SL, slice_, wide_cols  # noqa: E402

CONFIG = ROOT / "config/round19"
CELLS = [f"{lo}_{hi}_{H}_{k}" for lo, hi in SL for H in HS for k in [*LIN, *(f"rff{x:.0f}" for x in LAM)]]
PICKER = [f"{sl}_{k}_{N}_{H}" for sl in ("small", "all") for k in ("up30", "up100", "mean", "updn") for N in (10, 30) for H in (7, 14, 28)]
SB = dict(learning_rate=.01, num_leaves=8, feature_fraction=.1, min_data_in_leaf=3000)                                # pick.py
SCORES = {"up30": lambda L: L.y14 > .3, "up100": lambda L: L.up14 > 1., "mean": lambda L: L.y14.clip(-.6, 1.5), "dn30": lambda L: L.y14 < -.3}
NEW = pd.Timestamp("2026-11-30", tz="UTC")                 # the lab's last saved day was closed at its close, not at the next open
start = lambda q: pd.Period(q).start_time.tz_localize("UTC")  # noqa: E731
where = lambda P, q: (start(q) - P.idx[0]).days  # noqa: E731  (the quarter may start after the last day we have)


def mix(R, i, kinds):
    """Fact weights as of quarter start i: sdf.rule for the linear mixes, Rff.fit's own lines for the curved ones."""
    f0 = R.P.idx.searchsorted(pd.Timestamp("2020-09-15", tz="UTC")); A = R.F[f0:i - 1].astype(np.float64); n = len(A)
    if not R.O.shape[1]:
        return {k: rule(k, A, 365) for k in kinds}
    e, V = np.linalg.eigh(A @ A.T / n); tr = e.clip(0).sum() / min(n, A.shape[1])
    return {f"rff{x:.0f}": A.T @ (V @ ((V.T @ np.ones(n)) / (e.clip(0) + x * tr))) / n for x in LAM}


def mixes(P, W, quarters, returns):
    """(weights of every ML book version by quarter, daily returns of every version from the lab's last day on)."""
    B, C, cols = {q: {} for q in quarters}, {}, wide_cols(W); W = W[[*cols, *META]]
    for lo, hi in SL:
        L = slice_(W, lo, hi, cols)
        for H in HS:
            a, b = Rff(P, L, cols, H, 0, top=9999), Rff(P, L, cols, H, 3000, seed=7, top=9999)
            for q in quarters:
                B[q] |= {f"{lo}_{hi}_{H}_{k}": v for k, v in (mix(a, where(P, q), LIN) | mix(b, where(P, q), None)).items()}
            if returns:
                T = chain(a, LIN, cols, start="2026-07-01")[0] | {f"rff{x:.0f}": t for x, t in b.fit(LAM, start="2026-07-01").items()}
                C |= {f"{lo}_{hi}_{H}_{k}": pnl(P, t)[NEW:] for k, t in T.items()}
                pd.to_pickle({k: t["2026-10-15":].astype(np.float32) for k, t in T.items()}, DATA / f"T_{lo}_{hi}_{H}.pkl")
            waves = {"turn": b.O, "shift": b.b}
        print("mixes", lo, hi, flush=True)
    return B, pd.DataFrame(C), waves


def boosters(P, W, q):
    """Eight scores x three seeds, fitted once and kept as LightGBM text."""
    i, out = where(P, q), {}
    for nm, lo in (("small", 100), ("all", 0)):
        paths = {(k, sd): DATA / f"trees_{q}_{nm}_{k}_{sd}.txt" for k in SCORES for sd in range(3)}
        if not all(p.exists() for p in paths.values()):
            L = W[(W["rank"] > lo) & (W["rank"] <= 300)]; tr = ((L.d <= i - 18) & L.y14.notna() & L.up14.notna()).to_numpy(); F = L[rk + lv].to_numpy(np.float32)[tr]
            print("trees", q, nm, "rows", tr.sum(), "last day", P.idx[L.d[tr].max()].date(), flush=True)
            for k, y in SCORES.items():
                D = lgb.Dataset(F, y(L).to_numpy()[tr].astype(float))
                for sd in range(3):
                    lgb.train({**LGB, **SB, "objective": "regression" if k == "mean" else "binary", "seed": sd}, D, 200).save_model(paths[k, sd])
        out |= {(f"{nm}_{k}", sd): lgb.Booster(model_file=p) for (k, sd), p in paths.items()}
    return out


def flat(trees):
    """Three boosters as arrays of 3 x 200 x 15 nodes; a leaf points at itself."""
    keys = dict(feature=np.int16, cut=float, left=np.int8, right=np.int8, nan_left=bool, value=float); A = {k: np.zeros((3, 200, 15), t) for k, t in keys.items()}
    for s, b in enumerate(trees):
        for t, tree in enumerate(b.dump_model()["tree_info"]):
            todo, free = [(tree["tree_structure"], 0)], 1
            while todo:
                x, i = todo.pop()
                if "leaf_value" in x:
                    node = (0, np.inf, i, i, True, x["leaf_value"])
                else:
                    assert x["decision_type"] == "<=" and x["missing_type"] in ("None", "NaN")
                    node = (x["split_feature"], x["threshold"], free, free + 1, x["default_left"] if x["missing_type"] == "NaN" else 0. <= x["threshold"], 0.)
                    todo += [(x["left_child"], free), (x["right_child"], free + 1)]; free += 2
                for k, v in zip(A, node): A[k][s, t, i] = v
    return A


def picker_returns(P, W, quarters):
    """Daily returns of the 48 picker versions over the whole history: the lab's saved scores, then each quarter's own trees."""
    O = pd.read_parquet("data/pick.parquet"); O = O[O.d < where(P, quarters[0]) - 1]; new = [O]
    for q in quarters:
        i = where(P, q); T = W.loc[(W.d >= i - 1) & (W.d < where(P, pd.Period(q) + 1) - 1), ["d", "s", "rank", *rk, *lv]]; o = T[["d", "s", "rank"]].copy()
        if T.empty: continue
        F, m = T[rk + lv].to_numpy(np.float32), boosters(P, W, q)
        for nm, lo in (("small", 100), ("all", 0)):
            on = (T["rank"] > lo).to_numpy()
            for k in SCORES: o.loc[on, f"{nm}_{k}"] = np.float32(sum(m[f"{nm}_{k}", sd].predict(F[on], num_threads=2) / 3 for sd in range(3)))
        new.append(o)
    O = pd.concat(new, ignore_index=True)
    for nm in ("small", "all"): O[f"{nm}_updn"] = O[f"{nm}_up30"] - O[f"{nm}_dn30"]
    U = P.uni(100).astype(float); M = -U.div(U.sum(axis=1), axis=0); C, keep = {}, {}
    for c in PICKER:
        sl, k, N, H = c.split("_"); r = wide(P, O, O[f"{sl}_{k}"].to_numpy()).rank(axis=1, ascending=False); a = (r <= int(N)).astype(float)
        z = hold(a.div(a.sum(axis=1).clip(lower=1), axis=0), int(H)); T = (z + M.mul(z.sum(axis=1), axis=0)) / 2; C[c] = pnl(P, T); keep[c] = T["2026-10-15":].astype(np.float32)
    pd.to_pickle(keep, DATA / "T_picker.pkl"); return pd.DataFrame(C)


def best(C, first, year, n):
    past = C[first:f"{year - 1}-12-30"]; s = (past.mean() / past.std()).sort_values(ascending=False); print(year, "chosen on", past.index[0].date(), "to", past.index[-1].date(), "| last in, first out", s.iloc[n - 1:n + 1].round(5).to_dict())
    return list(s.index[:n])


if __name__ == "__main__":
    q, year = sys.argv[1], int(sys.argv[1][:4])
    P = Ext(min(start(q), pd.Timestamp.now(tz="UTC").floor("D"))); print("panel to", P.idx[-1].date(), "coins", len(P.cols)); W = build(P)
    rk, lv = wide_cols(W), [c for c in W if c[:2] in ("L_", "M_") and c[2:] not in POS]
    path = CONFIG / "ml_crypto.json"; cfg = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {
        "gross": float(pd.read_parquet("data/T_choose.parquet").astype(float).abs().sum(axis=1)["2022":].mean()), "facts": rk, "levels": lv, "picks": {
            "2026": {live.BOOK: best(pd.read_parquet("data/cells.parquet"), "2021-07-15", 2026, 20),
                     live.PICKER: best(pd.read_parquet("data/pick_cells.parquet").rename(columns=lambda c: c.replace(" N", "_").replace(" H", "_").replace(" ", "_")), "2021-07-20", 2026, 10)}},
        "ages_on": "2026-11-30", "ages": {k.split(":")[1]: int(v) for k, v in P.age.loc["2026-11-30"].dropna().items()}}
    assert cfg["facts"] == rk and cfg["levels"] == lv
    before = str(pd.Period(q) - 1); do = [before, q] if q.endswith("Q1") else [q]; choose = str(year) not in cfg["picks"]
    B, C, waves = mixes(P, W, do, choose)
    if choose:
        old = pd.read_parquet("data/cells.parquet"); C = pd.concat([old[old.index < NEW], C]); C.to_parquet(DATA / "cells_ext.parquet")
        K = picker_returns(P, W, [str(x) for x in pd.period_range("2026Q4", before, freq="Q")]); K.to_parquet(DATA / "pick_cells_ext.parquet")
        cfg["picks"][str(year)] = {live.BOOK: best(C, "2021-07-15", year, 20), live.PICKER: best(K, "2021-07-20", year, 10)}
    for x in do:
        years = {x[:4], str(year)}; need = lambda b: sorted({c for y in years for c in cfg["picks"][y][b]})  # noqa: B023,E731
        out = {c: B[x][c].astype(np.float32) for c in need(live.BOOK)}; m = boosters(P, W, x)
        for s in sorted({f"{c.split('_')[0]}_{k}" for c in need(live.PICKER) for k in (("up30", "dn30") if "updn" in c else (c.split("_")[1],))}):
            out |= {f"{s}:{k}": v for k, v in flat([m[s, sd] for sd in range(3)]).items()}
        np.savez_compressed(CONFIG / f"ml_crypto_{x}.npz", **out); print(x, len(out), "arrays", (CONFIG / f"ml_crypto_{x}.npz").stat().st_size, "bytes")
    if not (CONFIG / "ml_crypto_waves.npz").exists(): np.savez_compressed(CONFIG / "ml_crypto_waves.npz", **waves)
    path.write_text(json.dumps(cfg, indent=1), encoding="utf-8"); print(json.dumps(cfg["picks"]))
