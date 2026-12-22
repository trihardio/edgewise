"""Part C scoring (PREREG_C.md). `design` prints every version on design only; `final V1,V2` reads validation once
for the named finalists (years, regimes, episodes, robustness, Monte Carlo, demo account, official grade).

  .venv/bin/python scripts/research/round16/w3_idx/c_analyze.py design
  .venv/bin/python scripts/research/round16/w3_idx/c_analyze.py final C1-4,C2-2
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import w3common as K

SPLIT = pd.Timestamp("2018-01-01")


def load() -> pd.DataFrame:
    parts = [pd.read_parquet(K.OUT / "c_trades_real.parquet"), pd.read_parquet(K.OUT / "c_trades_rnd.parquet")]
    if (K.OUT / "c4_trades.parquet").exists():
        parts.append(pd.read_parquet(K.OUT / "c4_trades.parquet"))
    t = pd.concat(parts, ignore_index=True)
    for v in [x for x in t["version"].unique() if "+R2" in x]:   # C4: the base version's random entries, same days
        base = t[(t["version"] == v.split("+")[0]) & (t["kind"] == "RND")]
        t = pd.concat([t, base.assign(version=v)], ignore_index=True)
    t = t[(t["reason"] != "end_of_data") & ((t["entry"] - t["stop"]) / t["entry"] >= 0.01)].copy()
    for c in ("sig_day", "entry_day", "exit_day"):
        t[c] = pd.to_datetime(t[c]).astype("datetime64[ns]")
    t["regime"] = t["sig_day"].map(K.idx_regimes()["regime"]).fillna("none")
    t["period"] = np.where(t["sig_day"] < SPLIT, "design", "validation")
    t["stop_frac"] = (t["entry"] - t["stop"]) / t["entry"]
    return t


def vs_random(real: pd.DataFrame, rnd: pd.DataFrame) -> float:
    m = rnd.groupby("sig_day")["r"].mean()
    c = m.reindex(real["sig_day"]).to_numpy()
    ok = np.isfinite(c)
    return float(real["r"].to_numpy()[ok].mean() - c[ok].mean()) if ok.any() else float("nan")


def score(t: pd.DataFrame, v: str, per: str) -> dict:
    x = t[(t["version"] == v) & (t["period"] == per)]
    r1 = x[(x["kind"] == "REAL") & (x["k"] == 1.0)]
    r2 = x[(x["kind"] == "REAL") & (x["k"] == 2.0)]
    rnd = x[x["kind"] == "RND"]
    sh = x[x["kind"] == "SHIFT"]
    s = K.stats(r1["r"].to_numpy(), r1["sig_day"].to_numpy())
    if not s["n"]:
        return s
    yrs = (r1["sig_day"].max() - r1["sig_day"].min()).days / 365.25 or 1
    s |= {"mean_2x": round(float(r2["r"].mean()), 3), "p5": round(K.boot_p5(r1["r"].to_numpy(), r1["sig_day"].to_numpy()), 3),
          "rnd": round(float(rnd["r"].mean()), 3), "vs_rnd": round(vs_random(r1, rnd), 3),
          "shift": round(float(sh["r"].mean()), 3), "vs_shift": round(float(r1["r"].mean() - sh["r"].mean()), 3),
          "pct": round(float(r1["pct"].mean()), 2), "per_year": round(len(r1) / yrs, 1),
          "regime": {g: (int((r1["regime"] == g).sum()), round(float(r1.loc[r1["regime"] == g, "r"].mean()), 3))
                     for g in ("bull", "mixed", "bear") if (r1["regime"] == g).any()}}
    s["design_pass"] = bool(s["n"] >= 30 and s["mean"] > 0 and s["p5"] > 0 and s["pf"] >= 1.2 and s["mean_2x"] > 0
                            and s["vs_rnd"] >= 0.05 and s["vs_shift"] >= 0.05)
    return s


def design() -> None:
    t = load()
    vs = sorted(t["version"].unique(), key=lambda v: (v.split("-")[0], int(v.split("-")[1].split("+")[0]), v))
    lines = ["# Part C, design (signals before 2018-01-01)", "",
             "| version | n | days | /yr | win (BE) | mean R 1x [2x] | p5 | PF | mean % | random [vs] | shifted [vs] | bull / mixed / bear (n, R) | pass |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for v in vs:
        s = score(t, v, "design")
        res[v] = s
        if not s["n"]:
            lines.append(f"| {v} | 0 | | | | | | | | | | | no |")
            continue
        rg = " / ".join(f"{g[:4]} {n}, {m:+.2f}" for g, (n, m) in s["regime"].items())
        lines.append(f"| {v} | {s['n']} | {s['days']} | {s['per_year']} | {s['win']:.0%} ({s['be_win']:.0%}) | {s['mean']:+.3f} "
                     f"[{s['mean_2x']:+.3f}] | {s['p5']:+.3f} | {s['pf']} | {s['pct']:+.2f} | {s['rnd']:+.3f} [{s['vs_rnd']:+.3f}] | "
                     f"{s['shift']:+.3f} [{s['vs_shift']:+.3f}] | {rg} | {'PASS' if s['design_pass'] else 'no'} |")
    (K.OUT / "c_design.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (K.OUT / "c_design.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    for x in lines[2:]:
        print("|".join(x.split("|")[:8] + x.split("|")[10:12] + x.split("|")[13:14]))


def final(vs: list[str]) -> None:
    t = load()
    eps = pd.read_csv(K.ROOT / "scripts/research/round14/episodes.csv")
    eps = eps[(eps.market == "idx") & (eps.regime == "bear") & (pd.to_datetime(eps["first"]) >= SPLIT)]
    out = {}
    for v in vs:
        s = score(t, v, "validation")
        x = t[(t["version"] == v) & (t["period"] == "validation") & (t["kind"] == "REAL")]
        r1, r2 = x[x["k"] == 1.0], x[x["k"] == 2.0]
        rnd = t[(t["version"] == v) & (t["period"] == "validation") & (t["kind"] == "RND")]
        by_sym = r1.groupby("sym")["r"].sum().sort_values(ascending=False)
        top = set(by_sym.index[: max(1, int(np.ceil(0.05 * by_sym.size)))])
        by_day = r1.groupby("sig_day")["r"].sum().sort_values(ascending=False)
        years = r1.groupby(r1["sig_day"].dt.year)["r"].agg(["count", "mean"])
        y10 = years[years["count"] >= 10]
        epi = {}
        for _, e in eps.iterrows():
            z = r1[(r1["sig_day"] >= e["first"]) & (r1["sig_day"] <= e["last"])]
            if len(z):
                epi[e["first"]] = (len(z), round(float(z["r"].mean()), 3))
        in_reg = {}
        for g in ("bull", "mixed", "bear"):
            a, b = r1[r1["regime"] == g], rnd[rnd["regime"] == g]
            if len(a):
                in_reg[g] = (len(a), round(float(a["r"].mean()), 3), round(vs_random(a, b), 3) if len(b) else None)
        s |= {"no_top5pct_stocks": round(float(r1[~r1["sym"].isin(top)]["r"].mean()), 3),
              "no_best10_days": round(float(r1[~r1["sig_day"].isin(by_day.index[:10])]["r"].mean()), 3),
              "years": {int(k): (int(a), round(float(b), 3)) for k, (a, b) in years.iterrows()},
              "years_pos_share": round(float((y10["mean"] > 0).mean()), 2) if len(y10) else None,
              "episodes": epi, "in_regime": in_reg}
        s["val_pass"] = bool(s["n"] >= 30 and s["mean"] > 0 and s["mean_2x"] > 0 and s["pf"] >= 1.1
                             and s["no_top5pct_stocks"] > 0 and s["no_best10_days"] > 0
                             and all((m is None or m > 0) for _, _, m in in_reg.values())
                             and (s["years_pos_share"] or 0) >= 0.75
                             and (not epi or np.mean([m > 0 for _, m in epi.values()]) >= 0.5))
        # Monte Carlo (day-clustered) and demo
        d = r1.groupby("sig_day")["r"].agg(["sum", "count"])
        rng = np.random.default_rng(16)
        idx = rng.integers(0, len(d), size=(5000, len(d)))
        sums, cnts = d["sum"].to_numpy()[idx], d["count"].to_numpy()[idx]
        mean_b = sums.sum(1) / cnts.sum(1)
        tot = sums.sum(1)
        cum = np.cumsum(sums, 1)
        mdd = (cum - np.maximum.accumulate(cum, 1)).min(1)
        s["mc"] = {"mean_p5_p50_p95": [round(float(np.percentile(mean_b, q)), 3) for q in (5, 50, 95)],
                   "totalR_p5_p50_p95": [round(float(np.percentile(tot, q)), 1) for q in (5, 50, 95)],
                   "maxddR_p5_p50": [round(float(np.percentile(mdd, q)), 1) for q in (5, 50)]}
        for risk in (0.01, 0.0025):
            for k, z in ((1, r1), (2, r2)):
                s[f"demo_{risk:g}_{k}x"] = K.demo(z.assign(risk=risk), draws=200)
        out[v] = s
        print(v, json.dumps({k: s[k] for k in ("n", "mean", "mean_2x", "pf", "win", "be_win", "vs_rnd", "vs_shift",
                                                "no_top5pct_stocks", "no_best10_days", "years_pos_share", "val_pass")}))
    (K.OUT / "c_final.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "design":
        design()
    else:
        final(sys.argv[2].split(","))
