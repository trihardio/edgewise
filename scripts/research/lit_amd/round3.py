"""Round 3 (PREREG.md): one validation read per finalist, controls, Monte Carlo, robustness and the demo account.

  .venv/bin/python scripts/research/lit_amd/round3.py <group>
Reads r2/<group>/summary.json for the finalists and rebuilds their configs exactly as round 2 did.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402
import rules  # noqa: E402
import run as R  # noqa: E402
import sim  # noqa: E402
import stats  # noqa: E402

RISK = yaml.safe_load((R.ROOT / "config" / "risk.yaml").read_text())


def finalist_configs(group: str) -> list[dict]:
    r2s = json.loads((lib.OUT / "r2" / group / "summary.json").read_text())
    r1s = json.loads((lib.OUT / "r1" / group / "summary.json").read_text())
    cfgs, base = R.lever_set(group, r2s["pick"], r1s)
    out = []
    for name in r2s["finalists"]:
        if name == "stack":
            out.append(R.stack_config(group, r2s["kept"], base)[0])
        else:
            k = name.removeprefix("single_")
            out.append(dict(cfgs[k], name=name))
    return out


def control_signals(E: pd.DataFrame, tr: pd.DataFrame, s_rule: str, mode: str, rng, split_lo, split_hi) -> list:
    """(a) random: same instrument/side/New York hour, a random minute of that hour on another day of the split;
    (b) shift: the signal moved 1-7 days at the same time of day. Both keep the stop distance in S-ATR units and the
    planned reward to risk; market entries at the next open; 8-hour hold."""
    S = rules._resample(E, s_rule)
    slen = pd.Timedelta(s_rule)
    atr = rules._atr(S.high.to_numpy(float), S.low.to_numpy(float), S.close.to_numpy(float))
    s_close = (S.index + slen).asi8
    t = E.index
    tv = t.asi8
    c = E.close.to_numpy(float)
    ny = t.tz_convert("America/New_York")
    in_split = (t >= split_lo) & (t < split_hi)
    by_hour = {h: np.flatnonzero(in_split & (ny.hour == h)) for h in range(24)}
    far = t[-1] + pd.Timedelta(days=3650)
    out = []
    for x in tr.itertuples():
        k_atr = x.risk / x.atr if x.atr > 0 else np.nan
        rr = abs(x.target - (x.entry if x.tag == "E1" else x.est_entry)) / x.risk if x.risk > 0 else np.nan
        if not np.isfinite(k_atr) or not np.isfinite(rr):
            continue
        if mode == "random":
            pool = by_hour[pd.Timestamp(x.sig_t).tz_convert("America/New_York").hour]
            if len(pool) == 0:
                continue
            i = int(pool[rng.integers(0, len(pool))])
        else:
            tt = pd.Timestamp(x.sig_t) + pd.Timedelta(days=int(rng.integers(1, 8)))
            i = int(np.searchsorted(tv, tt.value))
            if i >= len(t) - 1 or not in_split[i] or abs(tv[i] - tt.value) > 5 * 60e9:
                continue
        j = int(np.searchsorted(s_close, tv[i] + 60e9, side="right")) - 1  # last S bar closed by bar i's close
        if j < 14 or np.isnan(atr[j]):
            continue
        d = k_atr * atr[j]
        ref = c[i]
        stop = ref - x.side * d
        tgt = ref + x.side * rr * d
        out.append(sim.Signal(i=i, side=int(x.side), kind="market", level=np.nan, stop=stop, target=tgt,
                              flat_by=far, max_hold=rules.HOLD, tag=mode, meta=dict(est_entry=ref)))
    return out


def controls(group: str, split: str, tr: pd.DataFrame, s_rule: str, manage: dict | None = None,
             cost_cap: bool = False, draws: int = 20, seed: int = 11) -> dict:
    """Same exits as the finalist (its break-even management) and, when the finalist caps costs at 10% of the risk
    (L7), the same cap on the control trades (review item 2)."""
    import levers as L
    g = R.GROUPS[group]
    lo, hi = (pd.Timestamp(x, tz="UTC") for x in g["splits"][split])
    cf = R.cost_fn(group)
    rng = np.random.default_rng(seed)
    res = {"random": [], "shift": []}
    f = tr[tr.filled]
    cap = L.cost_share(R.cost_fn(group)) if cost_cap else None
    for name, E, tick, months, rel in R.instruments(group, split):
        sub = f[f.inst == name]
        if sub.empty:
            continue
        for mode in res:
            for _ in range(draws if mode == "random" else 5):
                sg = control_signals(E, sub, s_rule, mode, rng, lo, hi)
                if months is not None:
                    sg = [s for s in sg if E.index[s.i].strftime("%Y-%m") in months]
                if cap is not None:
                    sg = cap(name, E, sg, split)
                ct = sim.run(E, sg, cf, tick, manage=manage, tick_rel=rel)
                if len(ct):
                    res[mode].append(ct[ct.filled].r.to_numpy(float))
    return {m: (round(float(np.concatenate(v).mean()), 4) if v else None) for m, v in res.items()}


def without_best(tr: pd.DataFrame) -> dict:
    f = tr[tr.filled]
    out = {}
    by_inst = f.groupby("inst").r.sum().sort_values(ascending=False)
    if len(by_inst) >= 4:
        out["mean_wo_best3_inst"] = round(float(f[~f.inst.isin(by_inst.index[:3])].r.mean()), 4)
    day = f.entry_t.dt.floor("D")
    best_days = f.groupby(day).r.sum().sort_values(ascending=False).index[:10]
    out["mean_wo_best10_days"] = round(float(f[~day.isin(best_days)].r.mean()), 4)
    return out


def regime_split(group: str, tr: pd.DataFrame) -> dict:
    f = tr[tr.filled].copy()
    if f.empty:
        return {}
    if group in ("majors", "alts", "memes"):
        reg = pd.read_csv(R.ROOT / "scripts" / "research" / "round14" / "regimes_crypto.csv", parse_dates=["time"])
        lab = dict(zip(reg.time.dt.tz_convert("UTC").dt.normalize(), reg.regime))
        f["reg"] = [lab.get(pd.Timestamp(t).tz_convert("UTC").normalize() - pd.Timedelta(days=1), "none")
                    for t in f.sig_t]
    else:
        labs = []
        for name in f.inst.unique():
            E = lib.load_lse(name)
            dc = E.close.groupby((E.index.tz_convert("America/New_York") + pd.Timedelta(hours=7)).normalize()).last()
            sma = dc.rolling(200, min_periods=200).mean()
            up = (dc > sma).shift(1)  # the prior completed day
            sub = f[f.inst == name]
            keys = (pd.DatetimeIndex(sub.sig_t).tz_convert("America/New_York") + pd.Timedelta(hours=7)).normalize()
            labs.append(pd.Series(["bull" if v is True else "bear" if v is False else "none"
                                   for v in up.reindex(keys).to_numpy()], index=sub.index))
        f["reg"] = pd.concat(labs)
    g = f.groupby("reg").r
    return {k: {"n": int(g.size()[k]), "mean_r": round(float(g.mean()[k]), 4)} for k in g.size().index}


def demo(tr: pd.DataFrame, risk_pct: float, equity0: float = 100_000.0) -> dict:
    """Account replay in entry order with config/risk.yaml limits: max open risk, daily loss stop, drawdown halt,
    one position per instrument."""
    a = RISK["account"]
    f = tr[tr.filled].sort_values("entry_t")
    eq, peak, open_pos, taken, skipped, halted = equity0, equity0, [], 0, 0, False
    day_pnl: dict = {}
    maxdd = 0.0
    events = []
    for x in f.itertuples():
        t_in, t_out = pd.Timestamp(x.entry_t), pd.Timestamp(x.exit_t)
        # close positions that ended before this entry
        for p in sorted([p for p in open_pos if p[0] <= t_in], key=lambda p: p[0]):
            eq += p[2]
            day_pnl[p[0].date()] = day_pnl.get(p[0].date(), 0.0) + p[2]
            peak = max(peak, eq)
            maxdd = max(maxdd, (1 - eq / peak) * 100)
            if maxdd >= a["drawdown_halt_pct"]:
                halted = True
        open_pos = [p for p in open_pos if p[0] > t_in]
        if halted:
            skipped += 1
            continue
        if (len(open_pos) + 1) * risk_pct > a["max_open_risk_pct"] or any(p[1] == x.inst for p in open_pos) \
                or day_pnl.get(t_in.date(), 0.0) <= -a["max_daily_loss_pct"] / 100 * eq:
            skipped += 1
            continue
        pnl = eq * risk_pct / 100 * x.r
        open_pos.append((t_out, x.inst, pnl))
        taken += 1
        events.append(t_in)
    for p in sorted(open_pos, key=lambda p: p[0]):
        eq += p[2]
        peak = max(peak, eq)
        maxdd = max(maxdd, (1 - eq / peak) * 100)
    yrs = max((f.exit_t.max() - f.entry_t.min()).days / 365.25, 1e-9) if len(f) else 1
    return dict(risk_pct=risk_pct, end_equity=round(eq, 0), total_pct=round((eq / equity0 - 1) * 100, 2),
                max_dd_pct=round(maxdd, 2), taken=taken, skipped=skipped, halted=halted,
                per_year=round(taken / yrs, 1))


def verdict(design: dict, d2x: dict, dmc: dict, dctl: dict, valid: dict, v2x: dict, vctl: dict, wo: dict,
            years: pd.DataFrame) -> dict:
    """The PREREG / D-188 paper-route pass rule, item by item."""
    yr_ok = [(y, r.mean_r > 0) for y, r in years.iterrows() if y != 2026 or r.n >= 10]
    chk = {
        "d_trades>=30": design.get("n", 0) >= 30,
        "d_mean>0_and_boot5>0": design.get("mean_r", -1) > 0 and bool(dmc) and dmc["mean_r"][0] > 0,
        "d_pf>=1.2": design.get("pf", 0) >= 1.2,
        "d_2x>0": d2x.get("mean_r", -1) > 0,
        "d_beats_random": dctl.get("random") is not None and design.get("mean_r", -9) > dctl["random"],
        "d_beats_shift": dctl.get("shift") is not None and design.get("mean_r", -9) > dctl["shift"],
        "v_trades>=30": valid.get("n", 0) >= 30,
        "v_mean>0": valid.get("mean_r", -1) > 0,
        "v_2x>0": v2x.get("mean_r", -1) > 0,
        "v_pf>=1.1": valid.get("pf", 0) >= 1.1,
        "v_wo_best": all(v > 0 for v in wo.values()),
        "v_beats_random": vctl.get("random") is not None and valid.get("mean_r", -9) > vctl["random"],
        "v_3of4_years": sum(ok for _, ok in yr_ok) >= 3,
    }
    chk["paper_route_pass"] = all(chk.values())
    return chk


def main(group: str) -> None:
    out = {}
    d = lib.OUT / "r3" / group
    d.mkdir(parents=True, exist_ok=True)
    for c in finalist_configs(group):
        s_rule = c.get("s") or R.GROUPS[group]["s"]
        runs = R.run_configs(group, "design", [c, dict(c, name=c["name"] + "@2x", cm=2.0)])
        runs.update(R.run_configs(group, "valid", [dict(c, name=c["name"] + "_V"),
                                                   dict(c, name=c["name"] + "_V@2x", cm=2.0)]))
        dz, d2, vz, v2 = (runs[c["name"]], runs[c["name"] + "@2x"], runs[c["name"] + "_V"],
                          runs[c["name"] + "_V@2x"])
        for k, v in runs.items():
            if len(v):
                v.to_parquet(d / f"{k}.parquet")
        ds, vs = stats.summary(dz), stats.summary(vz)
        cc = dict(manage=c.get("manage"), cost_cap="L7_cost" in (c.get("levers") or []))
        dctl, vctl = controls(group, "design", dz, s_rule, **cc), controls(group, "valid", vz, s_rule, **cc)
        dmc, vmc = stats.monte_carlo(dz), stats.monte_carlo(vz)
        yrs = stats.by_year(vz)
        wo = without_best(vz) if len(vz) else {}
        res = dict(design=ds, design_2x=stats.summary(d2), design_mc=dmc, design_controls=dctl,
                   valid=vs, valid_2x=stats.summary(v2), valid_mc=vmc, valid_controls=vctl,
                   valid_years=yrs.reset_index().to_dict("records"), valid_without_best=wo,
                   valid_regimes=regime_split(group, vz), design_regimes=regime_split(group, dz),
                   gates=stats.gate(ds, vs), demo_0_25=demo(vz, 0.25) if len(vz) else {},
                   demo_1=demo(vz, 1.0) if len(vz) else {})
        res["verdict"] = verdict(ds, res["design_2x"], dmc, dctl, vs, res["valid_2x"], vctl, wo, yrs)
        out[c["name"]] = res
        print(json.dumps({c["name"]: {k: res[k] for k in ("design", "valid", "design_controls", "valid_controls",
                                                         "verdict")}}, default=str), flush=True)
    (d / "summary.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
