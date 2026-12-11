"""W2 runner. Modes:
  design-new      N1-N5 versions on windows A and B, with 50-replicate controls      -> design/new_*.json
  design-parents  the 8 hourly parents and their L / T changes on A and B             -> design/par_*.json
  holdout         finalists.json only, window H, 200-replicate controls (ONE look)    -> holdout/*.json
"""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import families as F  # noqa: E402
import panel  # noqa: E402
from data import OUT, ROOT, WINDOWS, floor_tick, source_of  # noqa: E402
from sim import Arr, run_orders  # noqa: E402
from stats import summary  # noqa: E402

STRATS = ["abcd-reversal", "gap-down-reversal", "opening-range-break", "prior-day-high-break", "rsi2-snapback",
          "squeeze-release", "sweep-reclaim", "vwap-reclaim"]
COLS = ("close", "pc", "d", "dlo", "sigval", "i_s1end", "i_lastc", "dayn")
STATE: dict = {}


def load(src: str) -> dict:
    if src in STATE:
        return STATE[src]
    p = panel.get(src)
    st = {}
    for code, a in p["bars"].items():
        ap = F.prep(a)
        st[code] = (ap, Arr(ap), {k: ap[k].to_numpy() for k in COLS})
    jumps = {c: {pd.Timestamp(d).date() for d in v} for c, v in p["meta"]["jumps"].items()}
    STATE[src] = {"st": st, "jumps": jumps}
    return STATE[src]


def in_window(ap: pd.DataFrame, w: str) -> np.ndarray:
    a, b = (pd.Timestamp(x) for x in WINDOWS[w])
    d = ap["day"]
    return ((d >= a) & (d < b)).to_numpy()


def finish(rows: list[dict], code: str, A: Arr, jumps: set) -> list[dict]:
    out = []
    for r in rows:
        r["symbol"] = code
        if r["filled"]:
            e, x = A.t[r["e_i"]].tz_convert("Asia/Jakarta").date(), A.t[r["x_i"]].tz_convert("Asia/Jakarta").date()
            if any(e < j <= x for j in jumps):
                continue
            val = min(1e6 / (r["entry"] - r["stop"]), 2e7 / r["entry"]) * r["entry"]
            r["size_flag"] = bool(val > 0.05 * r["sigval"]) if np.isfinite(r.get("sigval", np.nan)) else False
        out.append(r)
    return out


def frame(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    for c in ("size_flag",):
        if c not in df:
            df[c] = False
    df["size_flag"] = df["size_flag"].fillna(False).astype(bool)
    return df


# ── new families ───────────────────────────────────────────────
def new_rows(v: dict, w: str, k: float = 1.0, uni: str | None = None) -> pd.DataFrame:
    S = load(source_of(w))
    rows = []
    for code, (ap, A, arr) in S["st"].items():
        m = F.eligible(ap, v, uni) & F.trigger(ap, v) & in_window(ap, w)
        if not m.any():
            continue
        orders = [o for o in (F.make(ap, int(i), v, arr) for i in np.flatnonzero(m)) if o]
        rows += finish(run_orders(A, orders, k=k), code, A, S["jumps"].get(code, set()))
    return frame(rows)


def controls(v: dict, w: str, strat: pd.DataFrame, reps: int, seed: int = 11) -> dict:
    if strat.empty:
        return {}
    S = load(source_of(w))
    rng = np.random.default_rng(seed)
    elig, by_key = {}, {}
    n4 = v["fam"] == "N4"
    for code, (ap, A, arr) in S["st"].items():
        idx = np.flatnonzero(F.eligible(ap, v) & in_window(ap, w))
        if len(idx):
            elig[code] = idx
            keys = ap["day"].to_numpy()[idx] if n4 else A.t[idx]
            for kk, i in zip(keys, idx, strict=True):
                by_key.setdefault(kk, []).append((code, int(i)))
    memo: dict = {}

    def r_of(code, j):
        if (code, j) not in memo:
            ap, A, arr = S["st"][code]
            od = F.make(ap, j, v, arr)
            memo[(code, j)] = None if od is None else (run_orders(A, [od]) or [{"R": None}])[0]["R"]
        return memo[(code, j)]

    rowkeys = []
    for r in strat.itertuples():
        ap, A, _ = S["st"][r.symbol]
        rowkeys.append((r.symbol, ap["day"].iloc[r.i] if n4 else A.t[r.i]))
    ma, mb = [], []
    for _ in range(reps):
        ra, rb = [], []
        for code, key in rowkeys:
            for _t in range(5):
                j = int(rng.choice(elig[code]))
                x = r_of(code, j)
                if x is not None:
                    ra.append(x)
                    break
            others = [p for p in by_key.get(key, []) if p[0] != code]
            for _t in range(5):
                if not others:
                    break
                c2, j2 = others[int(rng.integers(len(others)))]
                x = r_of(c2, j2)
                if x is not None:
                    rb.append(x)
                    break
        ma.append(np.mean(ra) if ra else np.nan)
        mb.append(np.mean(rb) if rb else np.nan)
    ma, mb = np.array(ma), np.array(mb)
    return {"same_stock_mean": round(float(np.nanmean(ma)), 4), "same_stock_p95": round(float(np.nanpercentile(ma, 95)), 4),
            "same_time_mean": round(float(np.nanmean(mb)), 4), "same_time_p95": round(float(np.nanpercentile(mb, 95)), 4),
            "reps": reps}


def cell_new(name: str, w: str, reps: int, uni: str | None = None) -> dict:
    v = F.VERSIONS[name]
    r1, r2 = new_rows(v, w, 1.0, uni), new_rows(v, w, 2.0, uni)
    s = summary(r1, w, r2)
    if reps and not r1.empty and uni is None:
        s["controls"] = controls(v, w, r1, reps)
    s.update({"version": name, "window": w, "universe": uni or v.get("uni", "u60")})
    tag = f"{name}_{w}" + (f"_{uni}" if uni else "")
    r1.drop(columns=[c for c in ("exit_when",) if c in r1]).to_csv(OUT / ("holdout" if w == "H" else "design") / f"rows_{tag}.csv", index=False)
    return s


# ── the 8 parents and their L / T changes ───────────────────────
def _signals(args):
    src, name, code = args
    from edgewise.backtest import batch
    from edgewise.strategies.spec import build_signals, load_spec
    ap = STATE[src]["st"][code][0]
    df = ap[["open", "high", "low", "close", "volume"]]
    bpd = batch.bars_per_day(df)
    spec = load_spec(ROOT / "strategies" / f"idx-intraday-{name}-v3.yaml")
    ss = batch.stock_spec(spec, "intraday", f"IDX:{code}", 15 * bpd, soft_bars=5 * bpd)
    try:
        sig = build_signals(ss, df)
    except Exception as e:  # noqa: BLE001
        return name, code, None, str(e)[:200]
    return name, code, {"le": sig["long_entry"].to_numpy(bool), "sd": sig["stop_dist"].to_numpy(float),
                        "xl": np.asarray(sig["exit_long"], bool), "bpd": bpd,
                        "tstop": ss.exit.get("time_stop_bars"), "soft": ss.exit.get("soft_time_stop_bars")}, None


def parent_signals(src: str, windows: tuple[str, ...]) -> dict:
    S = load(src)
    codes = [c for c, (ap, A, arr) in S["st"].items()
             if any((ap["u60"].to_numpy(bool) & in_window(ap, w)).any() for w in windows)]
    jobs = [(src, n, c) for n in STRATS for c in codes]
    with mp.get_context("fork").Pool(8) as p:
        res = p.map(_signals, jobs, chunksize=4)
    errs = [(n, c, e) for n, c, s, e in res if e]
    return {"sig": {(n, c): s for n, c, s, e in res if s}, "errors": errs[:20], "n_errors": len(errs)}


def parent_orders(sg: dict, ap: pd.DataFrame, mask: np.ndarray, variant: str) -> list[dict]:
    c = ap["close"].to_numpy(float)
    sv = ap["sigval"].to_numpy(float)
    out = []
    for i in np.flatnonzero(sg["le"] & mask):
        sd = sg["sd"][i]
        if not (np.isfinite(sd) and sd > 0):
            continue
        base = {"i": int(i), "exit_when": sg["xl"], "tstop": sg["tstop"], "sigval": sv[i]}
        if variant == "P":
            out.append({**base, "kind": "open", "stop_dist": sd, "soft": sg["soft"]})
        elif variant == "T":
            out.append({**base, "kind": "open", "stop_dist": sd, "soft": None, "tgt_r": 3.0})
        elif variant == "L":
            lim = float(floor_tick(c[i] - 0.5 * sd / 3.0))
            out.append({**base, "kind": "limit", "lim": lim, "until": int(i) + sg["bpd"],
                        "stop": float(floor_tick(c[i] - sd)), "soft": sg["soft"]})
    return out


def parent_rows(src: str, sigs: dict, name: str, variant: str, w: str, k: float = 1.0) -> pd.DataFrame:
    S = load(src)
    rows = []
    for code, (ap, A, arr) in S["st"].items():
        sg = sigs["sig"].get((name, code))
        if sg is None:
            continue
        mask = ap["u60"].to_numpy(bool) & in_window(ap, w)
        if not (sg["le"] & mask).any():
            continue
        rows += finish(run_orders(A, parent_orders(sg, ap, mask, variant), k=k), code, A, S["jumps"].get(code, set()))
    return frame(rows)


def main(mode: str) -> None:
    (OUT / "design").mkdir(exist_ok=True)
    (OUT / "holdout").mkdir(exist_ok=True)
    if mode == "design-new":
        res = {}
        for name in F.VERSIONS:
            for w in ("A", "B"):
                s = cell_new(name, w, 50)
                res[f"{name}_{w}"] = s
                print(name, w, {k: s.get(k) for k in ("signals", "fills", "meanR_signal", "pf", "win_rate", "mean_pct")},
                      s.get("demo", {}).get("return_pct"), flush=True)
        (OUT / "design" / "new.json").write_text(json.dumps(res, indent=1, default=str))
    elif mode == "design-parents":
        res = {}
        for src, ws in (("live", ("A",)), ("kaggle", ("B",))):
            load(src)
            sigs = parent_signals(src, ws)
            res[f"errors_{src}"] = {"n": sigs["n_errors"], "first": sigs["errors"]}
            for w in ws:
                for name in STRATS:
                    for var in ("P", "L", "T"):
                        r1 = parent_rows(src, sigs, name, var, w, 1.0)
                        r2 = parent_rows(src, sigs, name, var, w, 2.0)
                        s = summary(r1, w, r2)
                        res[f"{name}|{var}|{w}"] = s
                        print(name, var, w, {k: s.get(k) for k in ("signals", "fills", "meanR_signal", "pf", "win_rate")},
                              s.get("demo", {}).get("return_pct"), flush=True)
        (OUT / "design" / "parents.json").write_text(json.dumps(res, indent=1, default=str))
    elif mode == "holdout":
        fin = json.loads((OUT / "finalists.json").read_text())
        res = {"finalists": fin}
        for name in fin.get("new", []):
            res[f"{name}_H"] = cell_new(name, "H", 200)
            res[f"{name}_H_wide"] = cell_new(name, "H", 0, uni="wide")
        if fin.get("changes"):
            load("kaggle")
            sigs = parent_signals("kaggle", ("H",))
            res["errors"] = {"n": sigs["n_errors"], "first": sigs["errors"]}
            for ch in fin["changes"]:
                name, var = ch.split("|")
                for vv in ("P", var):
                    r1 = parent_rows("kaggle", sigs, name, vv, "H", 1.0)
                    r2 = parent_rows("kaggle", sigs, name, vv, "H", 2.0)
                    s = summary(r1, "H", r2)
                    if vv == var and not r1.empty:
                        s["controls"] = parent_controls("kaggle", sigs, name, var, "H", r1, 200)
                    res[f"{name}|{vv}|H"] = s
                    r1.drop(columns=[c for c in ("exit_when",) if c in r1]).to_csv(OUT / "holdout" / f"rows_{name}_{vv}_H.csv", index=False)
        (OUT / "holdout" / "holdout.json").write_text(json.dumps(res, indent=1, default=str))
        print(json.dumps({k: {kk: v.get(kk) for kk in ("signals", "fills", "meanR_signal", "boot_p5", "pf")}
                          for k, v in res.items() if isinstance(v, dict) and "signals" in v}, default=str)[:3500])


def parent_controls(src: str, sigs: dict, name: str, var: str, w: str, strat: pd.DataFrame, reps: int, seed: int = 11) -> dict:
    """(a) random bars of the same stock with breadth(50) above the parent's gate (0.4 for gap-down, else 0.5) and U60;
    (b) the same bar time on a random other U60 stock that passes the same breadth gate. Same variant geometry."""
    from edgewise.data import breadth as br
    S = load(src)
    gate = 0.4 if name == "gap-down-reversal" else 0.5
    rng = np.random.default_rng(seed)
    elig, by_t = {}, {}
    for code, (ap, A, arr) in S["st"].items():
        sg = sigs["sig"].get((name, code))
        if sg is None:
            continue
        b = br.for_bars(ap[["close"]], 50).to_numpy()
        m = ap["u60"].to_numpy(bool) & in_window(ap, w) & (b > gate) & np.isfinite(sg["sd"]) & (sg["sd"] > 0)
        idx = np.flatnonzero(m)
        if len(idx):
            elig[code] = idx
            for t, i in zip(A.t[idx], idx, strict=True):
                by_t.setdefault(t, []).append((code, int(i)))
    memo: dict = {}

    def r_of(code, j):
        if (code, j) not in memo:
            ap, A, arr = S["st"][code]
            sg = dict(sigs["sig"][(name, code)])
            le = np.zeros(len(ap), bool)
            le[j] = True
            sg["le"] = le
            od = parent_orders(sg, ap, le, var)
            memo[(code, j)] = (run_orders(A, od) or [{"R": None}])[0]["R"] if od else None
        return memo[(code, j)]

    ma, mb = [], []
    for _ in range(reps):
        ra, rb = [], []
        for r in strat.itertuples():
            if r.symbol in elig:
                x = r_of(r.symbol, int(rng.choice(elig[r.symbol])))
                if x is not None:
                    ra.append(x)
            t = S["st"][r.symbol][1].t[r.i]
            others = [p for p in by_t.get(t, []) if p[0] != r.symbol]
            if others:
                c2, j2 = others[int(rng.integers(len(others)))]
                x = r_of(c2, j2)
                if x is not None:
                    rb.append(x)
        ma.append(np.mean(ra) if ra else np.nan)
        mb.append(np.mean(rb) if rb else np.nan)
    ma, mb = np.array(ma), np.array(mb)
    return {"same_stock_mean": round(float(np.nanmean(ma)), 4), "same_stock_p95": round(float(np.nanpercentile(ma, 95)), 4),
            "same_time_mean": round(float(np.nanmean(mb)), 4), "same_time_p95": round(float(np.nanpercentile(mb, 95)), 4),
            "reps": reps}


if __name__ == "__main__":
    if sys.argv[1] == "holdout" and not (OUT / "finalists.json").exists():
        raise SystemExit("finalists.json must be written before the holdout look")
    main(sys.argv[1])
