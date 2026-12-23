"""Everything src/lemma/forwardtest/miner_all.py needs from the lab and the review of Miner All.

    python scripts/heavy.py .venv/bin/python scripts/research/round20/wire_miner_all.py pick 1_150     (and 12_150: each January's formulas)
    ... wire_miner_all.py config    formulas, scale and yearly setting -> config/round20/miner_all*.{json,npz}
    ... wire_miner_all.py seed      the lab's raw facts -> data/cache/miner_all/ (this Mac only; saves about half a gigabyte of downloads)
    ... wire_miner_all.py check     the live file on that cache against the reviewer's weights (needs the files of `pick`)

The corrected version of the review: open interest and long/short facts gone (`review_alpha_miner/lab_drop`), January choices on five-day
blocks that end before 1 January, account scaled by past gross only (`c4_account.py`). Nothing is searched again: the 24,000 formulas are
the lab's, the picking is its `divf`. New here: December 2026 scored for the choice of January 2027.
"""
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LAB = HERE / "review_alpha_miner" / "lab_drop"
OUT = Path(os.environ.get("MINER_OUT", ROOT / "data" / "cache" / "miner_all" / "wire"))
sys.path.insert(0, str(LAB))
END, OLD = "2026-12-22", 2526   # first day the panel does not hold; days the saved scores hold (to 30 November 2026)
YEARS, LISTS = range(2022, 2028), (40, 100, 300)


def tail(P, n):
    """The same panel, last n days only."""
    import am
    a = P.T - n
    P.X, P.net, P.state, P.vol, P.znet, P.u = (np.ascontiguousarray(x[..., a:]) for x in (P.X, P.net, P.state, P.vol, P.znet, P.u))
    P.T, P.idx = n, P.idx[a:]
    P.off = np.r_[0, np.cumsum(P.u.sum(0))].astype(np.int32)
    P.ui = np.nonzero(P.u.T)[1].astype(np.int32)
    q = am.ptr
    P.c = am.CP(n, P.N, P.K, q(P.X), q(P.net), q(P.state), q(P.side), q(P.vol), q(P.znet), q(P.off), q(P.ui), q(P.perm), 0, None, None, None)
    P.W = n // 5 + 1
    return P


def divf(g, c, s0, e, K, phi=.2, mx=.6):
    """The lab's choice (s5.py): best (|mean| - 0.2 x cost) / volatility, each under 0.6 correlated with those taken before it."""
    m, v = g[:, s0:e].mean(1), g[:, s0:e].std(1) + 1e-6
    s = (np.abs(m) - phi * c[:, s0:e].mean(1)) / v
    s[v < 2e-2] = -9
    Z, k = np.zeros((K, e - s0), np.float32), []
    for i in np.argsort(-s)[:3000]:
        x = g[i, s0:e] - m[i]
        x = x / np.linalg.norm(x) * np.sign(m[i])
        if not k or (Z[:len(k)] @ x).max() < mx:
            Z[len(k)] = x
            k.append(i)
        if len(k) == K:
            break
    k = np.array(k)
    return k, np.sign(m[k]) / v[k] / len(k)


def pick(tag):
    import am
    OUT.mkdir(parents=True, exist_ok=True)
    F = pickle.loads((LAB / f"data/s1_{tag}.pkl").read_bytes())
    z = np.load(LAB / f"data/s1_{tag}.npz")
    G, C = z["G"], z["C"]
    assert G.shape[1] == OLD
    f = OUT / f"dec_{tag}.npz"
    if not f.exists():
        S = tail(am.Panel(end=END), 421)
        g, c, _ = S.many(F)
        np.savez(f, G=(g * 100).astype(np.float16), C=(c * 100).astype(np.float16))
    d = np.load(f)
    P = am.Panel(end=END)
    T = P.T
    new, n = OLD - (T - 421), len(F)
    a, b = G[:, -60:].astype(np.float32).ravel(), d["G"][:, new - 60:new].astype(np.float32).ravel()
    print(tag, "days", T, "| last 60 saved days against the short run: correlation", round(float(np.corrcoef(a, b)[0, 1]), 5), "biggest gap, % a day", round(float(np.abs(a - b).max()), 4), flush=True)
    blocks, W = np.arange(T) // 5, T // 5 + 1

    def weekly(old, late):
        w = np.zeros((n, W), np.float32)
        np.add.at(w.T, blocks, np.concatenate([old, late[:, new:]], 1).astype(np.float32).T)
        return w
    g, c = weekly(G, d["G"]), weekly(C, d["C"])
    at = lambda t: int(P.idx.searchsorted(pd.Timestamp(t)))
    s0 = at("2020-10-01") // 5
    e = {y: at(f"{y}-01-01") // 5 for y in YEARS if y < 2027} | {2027: T // 5}   # complete blocks only
    for lo in range(0, n, 3000):
        gl, cl = g.copy(), c.copy()
        for x in (gl, cl):
            x[:lo] = 0
            x[lo + 3000:] = 0
        cf = np.zeros((3, n, T), np.float32)
        late = np.zeros((3, n), np.float32)
        for j, K in enumerate(LISTS):
            for y in YEARS:
                k, w = divf(gl, cl, s0, e[y], K)
                if y == 2027:
                    late[j, k] = w
                else:
                    cf[j, k, at(f"{y}-01-01") - 1:at(f"{y + 1}-01-01") - 1 if y < 2026 else T] = w[:, None]
        B = P.books(F, cf)
        f0 = at("2026-12-01")
        size = [np.abs(x[:f0]).sum(1) for x in B]
        div = np.array([q[q > 0].mean() for q in size])
        M = sum(x / v / 3 for x, v in zip(B, div, strict=True)).astype(np.float32)
        old = np.load(LAB / f"data/bag_all_{tag}_{lo}.npy", mmap_mode="r")
        print(tag, lo, "largest gap to the reviewer's bag, to November and in December", [float(np.abs(M[a:b] - old[a:b]).max()) for a, b in ((0, f0), (f0, T))], "of a largest weight", float(np.abs(old).max()), flush=True)
        S = tail(am.Panel(end=END), 421)
        now = np.stack([cf[:, :, -1], late])                                     # [year][list][formula]
        coef = (now / div[None, :, None] / 3 / 8).sum(1)                          # share of the whole book
        Q = S.books(F, np.repeat(coef[:, :, None], 421, 2))
        np.savez(OUT / f"bag_{tag}_{lo}.npz", M=M, coef=coef, tail=Q[:, -60:])


def account():
    """The reviewer's own account code on the eight corrected bags, and every smoothing and band he chose from."""
    os.chdir(LAB.parent)
    sys.argv = ["c4_account.py", "lab_drop", "all"]
    sys.path.insert(0, str(LAB.parent))
    import c4_account as A
    return A


def config():
    A = account()
    P = (A.M / A.past[:, None]).astype(np.float32)
    V = pd.DataFrame({i: A.acct(A.slow(P, s), b, e)[0] for i, (s, b, e) in enumerate(A.SET)})["2022":]
    setting = {}
    chain = [V[0]["2022"]]
    for y in (2023, 2024, 2025, 2026, 2027):
        h = V[:f"{y - 1}"]
        sharpe = h.mean() / h.std() * 365**.5
        s, b, e = A.SET[int(sharpe.idxmax())]
        chain += [V[int(sharpe.idxmax())][str(y)]] if y < 2027 else []
        setting[str(y)] = {"smooth": s, "band": b, "edge": bool(e), "past_sharpe": round(float(sharpe.max()), 3)}
        print(y, setting[str(y)], "next best", {str(A.SET[i]): round(float(v), 2) for i, v in sharpe.nlargest(4).iloc[1:].items()}, flush=True)
    his = pd.read_csv("returns_miner_all_corrected.csv", index_col=0, parse_dates=True).ret
    print("gap of this chain to the reviewer's corrected returns", float((pd.concat(chain) - his).abs().max()))
    base, last = ROOT / "config/round20", len(A.g) - 1
    names, states = (pd.read_csv(LAB / f"data/crypto/{k}.csv").iloc[:, 0].tolist() for k in ("names", "states"))
    gone = {"doi", "oiq", "ls", "tta", "ttp", "Ktk", "Kfu", "Kpr"}
    base.mkdir(exist_ok=True)
    cfg = {"made_by": "scripts/research/round20/wire_miner_all.py", "facts": [None if k in gone else k for k in names], "states": states,
           "setting": {y: setting[y] for y in ("2026", "2027")}, "chosen_on": f"2022 to {A.idx[-1]:%Y-%m-%d}, before each 1 January",
           "gross": {"last": f"{A.idx[last]:%Y-%m-%d}", "sum": float(A.g[A.a0:last + 1].sum()), "days": int(last + 1 - A.a0)}}
    (base / "miner_all.json").write_text(json.dumps(cfg, indent=1) + "\n", encoding="utf-8")
    for j, y in enumerate((2026, 2027)):
        got = []
        for tag in ("1_150", "12_150"):
            F = pickle.loads((LAB / f"data/s1_{tag}.pkl").read_bytes())
            share = sum(np.load(OUT / f"bag_{tag}_{lo}.npz")["coef"][j] for lo in range(0, 12000, 3000))
            got += [(F[i], share[i]) for i in np.nonzero(share)[0]]
        steps = np.array([len(f[0]) for f, _ in got])
        program = np.zeros((len(got), steps.max(), 3), np.int16)
        for i, (f, _) in enumerate(got):
            program[i, :steps[i]] = f[0]
        np.savez_compressed(base / f"miner_all_{y}.npz", program=program, steps=steps.astype(np.int16), mode=np.array([f[1] for f, _ in got], np.int8),
                            hold=np.array([f[3] for f, _ in got], np.int16), share=np.array([w for _, w in got]))
        print(y, len(got), "formulas", (base / f"miner_all_{y}.npz").stat().st_size, "bytes; kinds", np.unique([f[1] for f, _ in got], return_counts=True))


def seed():
    """The lab's raw facts in the files the live job keeps, so a first run reads two days and not three hundred."""
    from lemma.forwardtest import miner_all as mo
    from lemma.forwardtest import ml_crypto as ml
    sys.path.insert(0, str(ROOT / "scripts/research/round19/ml_crypto"))
    from dec import PX, X
    P = PX()
    idx, cols = P.idx, P.cols

    def save(D, name, first):
        t = pd.concat({k: v[v.index >= first].rename(columns=lambda c: c.split(":")[1]).rename_axis(index="day", columns="sym").stack()
                       for k, v in D.items()}, axis=1).dropna(how="all")
        t = t[t["close"].notna()].reset_index() if "close" in t else t.reset_index()
        t = t[["sym", "day", *D]].astype(dict.fromkeys(D, np.float32))
        mo._keep(t, name)
        print(name, t.shape, t["sym"].nunique(), "coins", t["day"].min(), t["day"].max(), flush=True)
    far, near = (idx[-1] - pd.Timedelta(days=n + 9) for n in (mo.DAYS, mo.WINDOW))
    save({"open": P.o, "high": P.h, "low": P.l, "close": P.c, "qv": P.qv, "taker": P.taker}, "days.parquet", far)
    ever = P.uni(mo.TOP)[idx >= near].any()
    pool = [c for c in cols if ever[c]]
    save({k: P.fact("qv" if k == "hqv" else k)[pool] for k in ml.SUMS}, "hours.parquet", near)
    S = X.spot("full", idx, pd.Index(cols))
    save({"s_close": S["close"][pool].astype(float), "s_qv": S["qv"][pool].astype(float), "s_tb": S["tbq"][pool].astype(float)}, "spot.parquet", near)
    f = P.fund[P.fund.index >= far].rename(columns=lambda c: c.split(":")[1]).dropna(axis=1, how="all")
    mo._keep(f, "funding.parquet")
    print("funding", f.shape)


def check(days=20):
    """The live file's numpy machine, on the seeded cache, against the reviewer's weights of the last days."""
    import time

    from lemma.forwardtest import miner_all as mo
    from lemma.forwardtest import ml_crypto as ml
    idx = pd.DatetimeIndex(np.load(LAB / "data/crypto/idx.npy")).tz_localize("UTC")
    cols = [c.split(":")[1] for c in pd.read_csv(LAB / "data/crypto/cols.csv").iloc[:, 0]]
    names = pd.read_csv(LAB / "data/crypto/names.csv").iloc[:, 0].tolist()
    long = {k: pd.read_parquet(mo.CACHE / f"{k}.parquet") for k in ("days", "hours", "spot")}
    row = pd.date_range(end=idx[-1], periods=mo.DAYS, freq="D")
    long["days"] = long["days"][long["days"]["day"] >= row[0]]
    coins = sorted(long["days"]["sym"].unique())
    wide = lambda d, k: d.pivot(index="day", columns="sym", values=k).reindex(index=row, columns=coins).astype(float)
    D = {k: wide(long["days"], k) for k in mo.BARS} | {k: wide(long["hours"], k) for k in ml.SUMS} | {k: wide(long["spot"], k) for k in ("s_close", "s_qv", "s_tb")}
    D["age"], D["fund"] = ml.ages(D["close"], {}), pd.read_parquet(mo.CACHE / "funding.parquet").reindex(index=row, columns=coins)
    at = [i for i, c in enumerate(cols) if c in coins]
    same = [cols[i] for i in at]
    X, F, u = np.load(LAB / "data/crypto/X.npy", mmap_mode="r")[:, at, -mo.WINDOW:], mo.facts(D), mo.universe(D)
    old_u = np.load(LAB / "data/crypto/uni.npy")[at][:, -mo.WINDOW:].astype(bool).T
    new_u = u[same].to_numpy()[-mo.WINDOW:]
    print("members", int(old_u.sum()), "different", int((old_u != new_u).sum()), "members outside the lab's list", int(u.drop(columns=same).to_numpy()[-mo.WINDOW:].sum()))
    for k in F:
        a, b = X[names.index(k)].T, F[k][same].to_numpy(np.float32)[-mo.WINDOW:]
        gap, hole = np.nanmax(np.abs(a - b)[old_u]), int((np.isnan(a) != np.isnan(b))[old_u].sum())
        if gap > 1e-4 or hole:
            print("  fact", k, "largest gap", float(gap), "of a spread", round(float(np.nanstd(a[old_u])), 4), "| gaps in one only, members", hole, flush=True)
    S, old_s = mo.states(D), np.load(LAB / "data/crypto/state.npy")[:, -mo.WINDOW:].T
    n = pd.read_csv(LAB / "data/crypto/states.csv").iloc[:, 0].tolist()
    d = S[n].to_numpy()[-mo.WINDOW:] != old_s
    print("states that differ, days of", mo.WINDOW, dict(zip(n, d.sum(0).tolist(), strict=True)), "last such day", str(row[-mo.WINDOW:][d.any(1)].max())[:10])
    ref = {2026: 0, 2027: 0}
    for f in OUT.glob("bag_*.npz"):
        z = np.load(f)
        ref[2026], ref[2027] = ref[2026] + z["M"][-days:] / 8, ref[2027] + z["tail"][1][-days:]
    m, inside = mo.machine(D)
    for y, a in ref.items():
        t = time.time()
        b = pd.DataFrame(m.total(mo.formulas(y), days), columns=inside).reindex(columns=coins, fill_value=0.0)
        extra = float(b.drop(columns=same).abs().to_numpy().sum())
        b, a = b[same].to_numpy(), a[:, at]
        gap = np.abs(a - b).sum(1)
        print(y, "seconds", round(time.time() - t, 1), "| gross", np.abs(a).sum(1).round(3)[[0, -1]], np.abs(b).sum(1).round(3)[[0, -1]], "| sum of gaps by day, median and worst",
              np.round([np.median(gap), gap.max()], 5), "| lowest correlation", round(min(np.corrcoef(p, q)[0, 1] for p, q in zip(a, b, strict=True)), 6), "| in other coins", extra, flush=True)


if __name__ == "__main__":
    {"pick": pick, "config": config, "seed": seed, "check": check}[sys.argv[1]](*sys.argv[2:])
