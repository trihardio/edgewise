"""Full validation panel for chosen cells: engine numbers, demo account, t by entry day, 200 random draws (any day / same day),
robustness (one grid step, without best 3 coins / 3 months, 2x costs, per year). Usage: full.py <cell-id> ..."""
import json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
sys.path.insert(0, str(L.ROOT / "scripts" / "research"))
import evrun, score as S

HRS = pd.Timedelta("1h")

def universe():
    f = L.OUT / "perp_universe.parquet"
    if f.exists():
        return pd.read_parquet(f)
    rows = []
    for p in (L.CACHE / "perp_1h").glob("*.parquet"):
        d = L._read(p)
        if d is None:
            continue
        d = d[d["quote_volume"] > 0]
        if len(d):
            rows.append({"sym": p.stem, "first": d.index[0], "last": d.index[-1]})
    U = pd.DataFrame(rows); U.to_parquet(f)
    return U

def trade_of(sym, t_fake, cell):
    return evrun.run_event({"perp": sym, "t_known": t_fake, "ticker": sym, "kind": "RAND"}, cell, False)

def random_checks(cell, own, draws=200, seed=0):
    """own: the cell's validation trades (1x). any = same coin, random entry hour in validation; same = random other perp, same hour."""
    rng = np.random.default_rng(seed)
    U = universe()
    need = pd.Timedelta(hours=cell["d"] + cell["H"] + 6)
    strat = float(own["r"].mean())
    out = {}
    evs = own[["symbol", "t_known"]].to_dict("records")
    for name in ("any", "same"):
        means = []
        for _ in range(draws):
            rs = []
            for e in evs:
                if name == "any":
                    b = evrun.bars(e["symbol"])
                    ix = b.index[(b.index >= L.VAL_START + 30 * HRS) & (b.index <= L.VAL_END - need)]
                    if not len(ix):
                        continue
                    t = ix[rng.integers(len(ix))] - pd.Timedelta("1min")
                    sym = e["symbol"]
                else:
                    t = e["t_known"]
                    pool = U[(U["first"] <= t - pd.Timedelta("40D")) & (U["last"] >= t + need) & (U["sym"] != e["symbol"])]
                    if not len(pool):
                        continue
                    sym = pool["sym"].iloc[rng.integers(len(pool))]
                x = trade_of(sym, t, cell)
                if x is not None:
                    rs.append(x["r"])
            if rs:
                means.append(float(np.mean(rs)))
        m = np.asarray(means)
        out[f"{name}_pct"] = round(100 * float((m < strat).mean()), 1) if len(m) else None
        out[f"{name}_rand_mean"] = round(float(m.mean()), 3) if len(m) else None
    return out

def neighbors(cell):
    G = S.PRE["grid"]
    for k in ("d", "H", "S"):
        for v in G[k]:
            if v != cell[k]:
                n = dict(cell, **{k: v})
                n["id"] = f"{cell['set']}_{cell['side'][0]}_d{n['d']}_H{n['H']}_S{n['S']}_{n['E']}"
                yield k, n

def panel(cid):
    cell = next(c for c in S.cells() if c["id"] == cid) if cid != "N1_mon_s_d0_H72_S12_E1" else \
        {"id": cid, "set": "N1_mon", "side": "short", "d": 0, "H": 72, "S": 12, "E": "E1"}
    tv = S.run_cell((cell, "valid"))
    tt = S.run_cell((cell, "train"))
    a, b = tv[~tv.x2], tv[tv.x2]
    r = a["r"].to_numpy()
    res = {"id": cid, **L.r_stats(r)}
    t, nd = L.t_by_day(a["entry_time"], r)
    res.update(t_day=round(t, 2), days=nd, per_year=round(len(a) / (426 / 365.25), 1), r_real=round(float(a["r_real"].mean()), 3),
               r_x2=round(float(b["r"].mean()), 3), avg_net_pct=round(float((a.pnl / (a.qty * a.entry)).mean() * 100), 2))
    # demo account via the app's pooled evaluation (train trades as the in-sample side)
    try:
        import crypto_round2 as r2
        ev = r2.evaluate(tv, tt, "intraday", 426 / 365.25)
        res.update(demo_pct=ev["demo_pct"], demo_dd=ev["demo_dd"], demo_taken=ev["demo_taken"], app_grade=ev["grade"])
    except Exception as e:
        res["demo_err"] = str(e)[:80]
    yrs = a.groupby(a["entry_time"].dt.year)["r"].agg(["size", "mean"]).round(3)
    res["per_year_val"] = {int(k): [int(v["size"]), float(v["mean"])] for k, v in yrs.iterrows()}
    best_c = a.groupby("symbol")["r"].sum().nlargest(3).index
    res["wo_best3_coins"] = round(float(a[~a.symbol.isin(best_c)]["r"].mean()), 3) if len(a) > 3 else None
    mon = a["entry_time"].dt.strftime("%Y-%m")
    best_m = a.groupby(mon)["r"].sum().nlargest(3).index
    res["wo_best3_months"] = round(float(a[~mon.isin(best_m)]["r"].mean()), 3) if (~mon.isin(best_m)).sum() else None
    nb = {}
    for k, n in neighbors(cell):
        d = S.run_cell((n, "valid")); d = d[~d.x2]
        nb[f"{k}={n[k]}"] = round(float(d["r"].mean()), 3) if len(d) else None
    res["neighbors_val_avg_r"] = nb
    prev = [json.loads(x) for x in (L.OUT / "panels.jsonl").read_text().splitlines() if cid in x] if (L.OUT / "panels.jsonl").exists() else []
    prev = [x["random"] for x in prev if x["id"] == cid and x.get("random")]
    res["random"] = prev[-1] if prev else random_checks(cell, a)   # same seed = same draws; reuse a finished run
    return res

if __name__ == "__main__":
    allr = []
    for cid in sys.argv[1:]:
        t0 = time.time()
        r = panel(cid); r["secs"] = round(time.time() - t0)
        allr.append(r)
        print(json.dumps(r, default=str), flush=True)
    (L.OUT / "panels.jsonl").open("a").write("".join(json.dumps(r, default=str) + "\n" for r in allr))
