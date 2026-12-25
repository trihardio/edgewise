"""Everything the paper account US Desk takes from the research (src/lemma/forwardtest/us_desk.py). From the project folder:

    .venv/bin/python scripts/heavy.py .venv/bin/python -W ignore scripts/research/round23/wire_us_desk.py <step> [scratch folder]

old      the day score of 2023 to 2025, into the scratch folder: `seed` needs it
models   both scores of 2026 and 2027 without pickle -> config/round23/us_desk_<year>.npz, checked against the lab's own answers for 2026
seed     the scored reports of the last 260 sessions of the table -> config/round23/us_desk_seed.npz, and tests/fixtures/round23/us_desk.npz: 40
         reports with their facts and the lab's answers
hedge    the January choice for 2027 by the reviewer's own procedure -> config/round23/us_desk.json
account  the live account on the reviewed table, 2016 to 2026, against the reviewer's returns; prints the years for the card

The month score (21 sessions, "g") is review_us_dead's fit of nine seeds; the day score ("s") is us_desk/score.py. Both are refitted each January on
earlier years, so in January 2028 the table needs the reports of 2027 first, then `models` with the new year.
"""

import copy
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RS = HERE.parent
W = RS / "round22/review_us_dead/data"
CFG = ROOT / "config/round23"
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "src"), str(RS / "round20/us_fundamentals")]
DROP = {"m_turn", "m_r1"}  # the two facts that show the price source
NAMES = [str(x) for x in np.load(W / "names.npy")]
COLS = {"all": [i for i, n in enumerate(NAMES) if n not in DROP],
        "acct": [i for i, n in enumerate(NAMES) if n not in DROP and (n[:2] in ("f_", "v_") or n == "m_mc")]}
HORIZONS = (10, 21, 42)


def table():
    days = np.load(RS / "round19/us_factory/data/meta.npz")["days"]
    return days, days.astype("datetime64[Y]").astype(int) + 1970, pd.read_parquet(W / "E_new.parquet"), np.load(W / "X_new.npy", mmap_mode="r")


def targets(days, E):
    """name -> (what is learned, last session a row needs before the year starts, seeds)."""
    a, out = E.a.values, {}
    for h in HORIZONS:  # round22/review_us_dead/fit.py
        y = pd.Series(np.clip(E[f"y{h}"].values, -0.9, 2))
        by = y.groupby(a // 63)
        out[f"g{h}"] = (np.clip((y - by.transform("mean")) / by.transform("std"), -3, 4).values, a + 1 + h, range(1, 10))
    e0 = E.e0.values  # round23/us_desk/score.py
    iwo = np.load(RS / "round21/review_filing_drift_2/data/ev.npz")["iwo"].astype("f8")
    r = np.where(np.isfinite(E.eo) & (e0 > 0), 1 / E.eo - 1, np.nan)
    x = np.where((r > -0.8) & (r < 2), r, np.nan) - (1 / iwo[np.maximum(e0, 0)] - 1)
    t = norm.ppf((pd.Series(x).groupby(a // 63).rank(pct=True) - 0.001).clip(0.002, 0.998).values)
    out["s"] = (np.where(E.hsc.values < 0.02, t, np.nan), np.maximum(a + 2, e0 + 1), (1, 2, 3))
    return out


def fit(X, t, tr, seeds, k):
    import gbm

    B, edges = gbm.bins(np.asarray(X[tr])[:, k])
    trees = [gbm.fit(B, t[tr].astype("f4"), seed=s) for s in seeds]
    z = lambda b: np.where(b > 0, (b.astype("f4") - 16) / 16, 0).T
    G, v = np.zeros((len(k), len(k))), np.zeros(len(k))
    for c in range(0, len(tr), 40000):
        A = z(B[:, c:c + 40000])
        G += A.T @ A
        v += A.T @ t[tr[c:c + 40000]]
    G /= len(tr)
    ridge = np.linalg.solve(G + 0.1 * np.eye(len(k)) * np.trace(G) / len(k), v / len(tr))
    E = np.full((len(k), 30), np.inf)
    for i, e in enumerate(edges):
        E[i, :len(e)] = e
    pack = lambda i, w, kind: np.stack([m[i].reshape(m[0], w) for m in trees], 1).reshape(-1, w).astype(kind)
    return {"edges": E, "ridge": ridge, "feat": pack(2, 15, "i1"), "cut": pack(3, 15, "i1"), "leaf": pack(4, 16, "f4")}


OLD = (2023, 2024, 2025)  # only the day score of these years, for the ranks of the seed; kept in the scratch folder


def old():
    models(OLD)


def models(years=(2026, 2027)):
    days, yr, E, X = table()
    for year in years:
        first = int(np.searchsorted(yr, year)) if year <= yr[-1] else len(days)
        out = {"names": np.array(NAMES)}
        for what, (t, needs, seeds) in targets(days, E).items():
            if year in OLD and what != "s":
                continue
            tr = np.flatnonzero((needs < first) & np.isfinite(t))
            for kind, k in COLS.items():
                out |= {f"{what}_{kind}_{n}": v for n, v in fit(X, t, tr, seeds, k).items()} | {f"{what}_{kind}_cols": np.array(k, "i2")}
            print(year, what, len(tr), "reports", flush=True)
        where = CFG / f"us_desk_{year}.npz" if year not in OLD else Path(sys.argv[2]) / f"us_desk_{year}.npz"
        np.savez_compressed(where, **out)
        print(where.name, where.stat().st_size, flush=True)


def rel(p, a):
    """Share of the 250 sessions before that rank lower, as in the labs: at least 800 of them."""
    o, s = np.full(len(p), np.nan, "f4"), np.argsort(a, kind="stable")
    A, Q = a[s], p[s]
    for d in np.unique(A[np.isfinite(Q)]):
        i, h, z = np.searchsorted(A, d - 250), np.searchsorted(A, d), np.searchsorted(A, d, side="right")
        w = np.sort(Q[i:h][np.isfinite(Q[i:h])])
        if len(w) > 800:
            o[s[h:z]] = np.searchsorted(w, Q[h:z]) / len(w)
    return o


def seed():
    from lemma.forwardtest import us_desk as ud

    days, yr, E, X = table()
    k = np.flatnonzero(yr[np.minimum(E.a.values + 1, len(days) - 1)] >= OLD[0])
    a, V = E.a.values[k], np.asarray(X[k], "f4")
    raw = np.full((len(k), 16), np.nan, "f4")
    for h, H in enumerate(HORIZONS):
        z = [np.load(W / f"sc_new_drop_{H}{s}.npz") for s in ("", "_s4", "_s7")]
        raw[:, 4 * h:4 * h + 4] = np.stack([np.mean([q[c][k] for q in z], 0) for c in ("allg", "allr", "acctg", "acctr")], 1)
    before = {y: dict(np.load(Path(sys.argv[2]) / f"us_desk_{y}.npz")) for y in OLD}
    worst = 0.0
    r = np.random.default_rng(1)
    for i in range(len(k)):
        year = yr[min(a[i] + 1, len(days) - 1)]
        raw[i, 12:] = ud.part(before.get(year) or ud.model(2026), "s", V[i])
        if year == 2026 and r.random() < 0.05:
            worst = max(worst, float(np.nanmax(np.abs(ud.answers(dict(zip(NAMES, V[i], strict=True)), 2026)[:12] - raw[i, :12]))))
    G = np.stack([rel(raw[:, i], a) for i in range(12)]).sum(0)
    S = np.stack([rel(raw[:, i], a) for i in range(12, 16)]).sum(0)
    g, s = rel(G, a), rel(S, a)
    Z = s + g
    z = rel(Z, a)
    ev = pd.read_parquet(HERE / "us_desk/data/ev.parquet", columns=["s", "g", "z"]).iloc[k]
    late = a >= a.max() - 180
    print("month answers, live code against the lab's, largest gap", worst)
    for n, x in (("g", g), ("s", s), ("z", z)):
        print(n, "largest gap to the lab's rank", np.nanmax(np.abs(x - ev[n].values)[late]), "reports", int(np.isfinite(x[late]).sum()))
    use = np.flatnonzero((a >= len(days) - 262) & np.isfinite(raw).all(1) & np.isfinite(G) & np.isfinite(S) & np.isfinite(Z))
    ds, di = np.unique(days[a[use]].astype(str), return_inverse=True)
    np.savez_compressed(CFG / "us_desk_seed.npz", answers=raw[use], G=G[use].astype("f4"), S=S[use].astype("f4"), Z=Z[use].astype("f4"), day=di.astype("i2"), days=ds,
                        cik=np.load(RS / "round19/us_factory/data/meta.npz")["ciks"][E.j.values[k[use]]].astype("i8"))
    print("seed", len(use), ds[0], ds[-1], (CFG / "us_desk_seed.npz").stat().st_size)
    pick = r.choice(np.flatnonzero((yr[np.minimum(a + 1, len(days) - 1)] == 2026) & np.isfinite(raw).all(1)), 40, replace=False)
    np.savez_compressed(ROOT / "tests/fixtures/round23/us_desk.npz", facts=V[pick], answers=raw[pick])


def reviewer():
    """The reviewer's simulator and events. The day score is the lab's: his own fit correlates 0.98 with it and gives 42.0% against 41.9%."""
    sys.path.insert(0, str(HERE / "review_us_desk"))
    import r6

    return r6


def hedge():
    r = reviewer()
    fd = r.fdlots(False)
    forms = {(0.0, 0): np.zeros(r.T)} | {(h, w): h * r.flag(w) for h in (0.5, 1.0) for w in (0, 21, 63, 126)}
    runs = {k: r.run(fd, hedge=v) for k, v in forms.items()}
    for year in (2026, 2027):
        m = (r.yr >= 2015) & (r.yr < year)
        print(year, sorted(((round(float(r.sh_(x[m])), 3), k) for k, x in runs.items()), reverse=True)[:4])
        best = max(runs, key=lambda k: r.sh_(runs[k][m]))
    assert best[0] == 1.0, "the account only knows a full hedge"
    (CFG / "us_desk.json").write_text(json.dumps({"source": "scripts/research/round23/wire_us_desk.py hedge", "hedge": {"2026": 0, "2027": best[1]},
                                                  "note": "sessions over which IWM must trail SPY; 0 is always on. 2026 is the lab's own form"}, indent=1), encoding="utf-8")


def account():
    """The live `play` on the reviewer's events: real money from $100,000, whole shares, TWM changed at the open."""
    from lemma.forwardtest import us_desk as ud

    r = reviewer()
    days, yr, T = r.days, r.yr, r.T
    fd, rd, se = r.pack("_l", False)
    dv = np.load(RS / "round19/us_factory/data/DV.npy", mmap_mode="r")
    J = np.load(HERE / "review_us_desk/data/pre.npz")["J"]
    grown = np.nan_to_num(r.RR)
    nav = pd.read_parquet(RS / "round21/etf_flows/data/nav.parquet", filters=[("s", "==", "TWM")]).drop_duplicates("d")
    v = nav.set_index(nav.d.values.astype("datetime64[D]")).nav.reindex(days).ffill().values
    fund = np.nan_to_num(np.r_[0, v[1:] / v[:-1] - 1])
    fund = np.where(np.abs(fund + 2 * r.iwm) > 0.04, -2 * r.iwm, fund)  # as review_costs_stocks: ProShares' own values
    fund_open = 1 - 2 * (r.iwo - 1)
    quick, by = set(rd.index) | set(se.index), defaultdict(list)
    for i, x in pd.concat([fd, rd, se]).loc[lambda e: ~e.index.duplicated()].iterrows():
        day, opened = days[int(x.e0)], np.isfinite(x.eo)
        by[int(x.e0)].append((int(x.c), float(x.eo), float(x.px), {
            "sym": f"c{int(x.c)}", "g": float(np.nan_to_num(x.g)), "s": float(np.nan_to_num(x.s_l)), "z": float(np.nan_to_num(x.z_l)), "mc": float(x.mc),
            "half": float(x.hsc), "dv": float(np.nan_to_num(x.dv20)) if i in quick else 0.0, "age": int(x.age), "state": "scored", "made": 1.0,
            "session": str(day), "how": "open" if opened else "close", "at": f"{day} 08:00:00" if opened else f"{day} 12:00:00"}))
    start, out = int(np.searchsorted(days, np.datetime64("2016-01-01"))), {}
    for name, auction, hedged in (("as wired", ud.AUCTION, r.HL), ("full half-spread at every sale", 0.0, r.HL), ("that without the hedge", 0.0, np.zeros(T))):
        ud.AUCTION = auction
        L = copy.deepcopy(ud.BLANK) | {"since": 0.0, "cash": 1e5, "equity": 1e5, "peak": 1e5}
        P, ret = {ud.FUND: 40.0}, np.zeros(T)
        for t in range(start, T):
            d, today = pd.Timestamp(days[t]), by.get(t, [])
            for c, _, px, _ in today:
                P.setdefault(c, max(px, 2.0))
            opens = {c: eo for c, eo, _, _ in today if np.isfinite(eo)}
            held = {int(ud.base(s)[1:]) for s in L["positions"] if s != ud.FUND}
            bars, usual = {}, {}
            for c in held | {x[0] for x in today}:
                prev = P[c]
                P[c] = prev * max(1 + float(grown[t, c]), 1e-6)
                bars[f"c{c}"] = {"open": P[c] * opens.get(c, np.nan), "close": P[c], "prev": prev, "low": P[c], "volume": 1.0}
                if c in held:
                    x = np.asarray(dv[max(t - 20, 0):t, J[c]], "f8")
                    usual[f"c{c}"] = float(np.nanmedian(x)) if np.isfinite(x).sum() >= 10 else 0.0
            f = P[ud.FUND]
            P[ud.FUND] = f * (1 + fund[t])
            bars[ud.FUND] = {"open": f * fund_open[t], "close": P[ud.FUND], "prev": f, "low": P[ud.FUND], "volume": 1.0}
            L["hedge"] = {"for": str(d.date()), "on": bool(hedged[t - 1]), "why": ""}
            was = L["equity"]
            ud.play(L, {"reports": dict(enumerate(x[3] for x in today))}, bars, usual, float(r.TB[t]) * 252, d)
            ret[t] = L["equity"] / was - 1
        out[name] = ret
        r.st(f"live code, {name}", ret)
        worth = np.cumprod(1 + ret)
        print("   stopped on", L["killed"], "worst fall", round(100 * (1 - worth / np.maximum.accumulate(worth)).max(), 1), "| closed",
              {k: (len(z), round(float(np.mean(z)), 2)) for k in ("Drift", "Report Day", "Session Reports") if (z := [x["ret_pct"] for x in L["trades"] if x["part"] == k])},
              "won", round(np.mean([x["ret_pct"] > 0 for x in L["trades"]]), 3), flush=True)
    same = r.run(fd, rd, se, hedge=r.HL, grow=True, s0=start)
    r.st("reviewer's simulator, the same events", same)
    bare = r.run(fd, rd, se, hedge=np.zeros(T), grow=True, s0=start)
    r.st("the same without the hedge", bare)
    his = pd.read_csv(HERE / "review_us_desk/returns_us_desk_without_engine_compounding.csv")
    his = pd.Series(his.iloc[:, 1].values, pd.to_datetime(his.iloc[:, 0]).values.astype("datetime64[D]")).reindex(days).fillna(0).values
    r.st("his published returns", his)
    m = yr >= 2016
    q = (yr >= 2016) & (yr < 2020)  # in March 2020 the stop rule ends the account without its hedge
    print("2016 to 2019 without the hedge, live code against the simulator: daily correlation", np.corrcoef(out["that without the hedge"][q], bare[q])[0, 1].round(4))
    for n, x in out.items():
        print(n, "| daily correlation with the same events", np.corrcoef(x[m], same[m])[0, 1].round(4), "with his published", np.corrcoef(x[m], his[m])[0, 1].round(4))
        r.diff("against his published", x, his)
    pd.DataFrame({"date": days[m], "ret": out["as wired"][m].round(8)}).to_csv(Path(sys.argv[2]) / "us_desk_live_code.csv", index=False)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
