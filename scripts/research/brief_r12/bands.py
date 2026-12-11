"""Round 12, part A: adaptive conformal range bands. Rules: PREREG.md beside this file (written before any result).

    .venv/bin/python scripts/research/brief_r12/bands.py bands <ihsg|daily|hourly>   base bands, every row (cached)
    .venv/bin/python scripts/research/brief_r12/bands.py design <family>             candidates on design, the choice
    .venv/bin/python scripts/research/brief_r12/bands.py test <family>               the choice on the test, once
    .venv/bin/python scripts/research/brief_r12/bands.py live                        the live logs replayed
    .venv/bin/python scripts/research/brief_r12/bands.py state                       writes config/brief_conformal.json

A row: issue time `t` and the time its outcome is known `known` (both in hours since 1970 for crypto, session numbers
for the IHSG), the model's band `lo`, `hi` and the outcomes `y_lo`, `y_hi` (moves from the close at issue).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "crypto_daily"))

from edgewise.brief import conformal as cf

OUT = ROOT / "data" / "results" / "research" / "brief_r12"
CANDIDATES = [("base", 0.0), ("qt", 0.01), ("qt", 0.03), ("qt", 0.1), ("aci", 0.005), ("aci", 0.02)]
WINDOW = {"ihsg": 250, "daily": 250, "hourly": 500}
PERIOD = {"ihsg": "Q", "daily": "Q", "hourly": "M"}
DESIGN = {"ihsg": ("2010-01-01", "2020-01-01"), "daily": ("2021-01-01", "2024-01-01"), "hourly": ("2021-01-01", "2024-01-01")}
TEST = {"ihsg": ("2020-01-01", "2027-01-01"), "daily": ("2024-01-01", "2026-12-01"), "hourly": ("2024-01-01", "2026-11-01")}
H = 3600.0


# ── base bands ───────────────────────────────────────────────────────────────────────────────────────────────────────
def ihsg_rows() -> pd.DataFrame:
    """The brief's own band (`build._range_bands`, 250 sessions, ATR-scaled) on Yahoo ^JKSE OHLC (clean from 1996)."""
    from edgewise.brief import build, predict

    px = pd.read_parquet(predict.PRICES)
    ix = px[[predict.INDEX, f"{predict.INDEX}:high", f"{predict.INDEX}:low"]].dropna()
    ix.columns = ["close", "high", "low"]
    ix = ix[ix.index >= "1996-01-01"]
    bd = build._range_bands(ix, {"lookback": 250, "bands": [0.5, 0.8]})
    c = ix["close"]
    rows = []
    for lvl in (50, 80):
        rows.append(pd.DataFrame({"band": f"ihsg{lvl}", "level": lvl / 100, "date": ix.index, "t": np.arange(len(ix), dtype=float),
                                  "known": np.arange(len(ix), dtype=float) + 1, "lo": bd[f"low{lvl}"] / c - 1,
                                  "hi": bd[f"high{lvl}"] / c - 1, "y_lo": ix["low"].shift(-1) / c - 1,
                                  "y_hi": ix["high"].shift(-1) / c - 1}))
    return pd.concat(rows, ignore_index=True)


def _crypto(walk, data: dict, first: pd.Timestamp, end: pd.Timestamp, hourly: bool) -> pd.DataFrame:
    rows = []
    for side, parts in data.items():
        x, y = parts[0], parts[1]
        for name in y:
            h = int(name[-1]) if hourly else 1
            wf = walk(x, y[name], h, parts[2], first, end) if hourly else walk(x, y[name], first, end)
            step = pd.Timedelta(hours=1) if hourly else pd.Timedelta(days=1)
            t = (wf.index + step).as_unit("s").asi8 / H  # issued when the row's candle closes
            rows.append(pd.DataFrame({"band": f"{side}_{name}", "level": 0.8, "date": wf.index + step,
                                      "t": t, "known": t + (h if hourly else 24), "lo": wf["year_0"].to_numpy(),
                                      "hi": wf["year_1"].to_numpy(), "y_lo": wf["y"].to_numpy(), "y_hi": wf["y"].to_numpy()}))
            print(side, name, len(wf), flush=True)
    return pd.concat(rows, ignore_index=True)


def daily_rows() -> pd.DataFrame:
    import study as ds  # scripts/research/crypto_daily/study.py

    return _crypto(ds.walk_range, ds.range_data(ds.TEST_END), ds.FIRST_FORECAST, ds.TEST_END, hourly=False)


def hourly_rows() -> pd.DataFrame:
    import crypto_hourly_study as hs
    import crypto_perp_data as perp

    return _crypto(hs.walk_range, hs.range_data(perp.END), hs.FIRST_FORECAST, perp.END, hourly=True)


def rows(family: str) -> pd.DataFrame:
    path = OUT / f"bands_{family}.parquet"
    return pd.read_parquet(path)


# ── scoring ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def replay(r: pd.DataFrame, family: str, method: str, param: float, until: str | None = None) -> pd.DataFrame:
    """Every band of a family through one candidate, from the first design row (q = 0) on. Adds q, adjusted edges,
    held (model and adjusted), widths and the interval score."""
    first = pd.Timestamp(DESIGN[family][0], tz=r["date"].dt.tz)
    out = []
    for _band, g in r.groupby("band", sort=False):
        g = g[(g["date"] >= first) & g["lo"].notna() & g["hi"].notna()].sort_values("t")
        if until:
            g = g[g["date"] < pd.Timestamp(until, tz=r["date"].dt.tz)]
        # an outcome that is not in the data yet stays unknown
        known = np.where(np.isfinite(g["y_lo"]) & np.isfinite(g["y_hi"]), g["known"], np.inf)
        s = cf.scores(g["lo"], g["hi"], g["y_lo"], g["y_hi"])
        if method == "base":
            q = np.zeros(len(g))
        else:
            q, _ = cf.track(g["t"], known, s, float(g["level"].iloc[0]), method, param, WINDOW[family])
        alo, ahi = cf.adjust(g["lo"], g["hi"], q)
        a = 1 - float(g["level"].iloc[0])
        excess = np.maximum(0, alo - g["y_lo"]) + np.maximum(0, g["y_hi"] - ahi)
        out.append(g.assign(q=q, s=s, alo=alo, ahi=ahi, held=np.where(np.isfinite(s), (s <= q).astype(float), np.nan),
                            held_model=np.where(np.isfinite(s), (s <= 0).astype(float), np.nan),
                            width=ahi - alo, width_model=g["hi"] - g["lo"], iscore=(ahi - alo) + 2 / a * excess))
    return pd.concat(out)


def metrics(d: pd.DataFrame, family: str, held: str = "held", width: str = "width") -> dict:
    """Per band: coverage, coverage error over calendar periods, worst period, width against the model's, interval
    score; and the family's pooled figures (mean over bands)."""
    per = {}
    for band, g in d[d["held"].notna()].groupby("band", sort=False):
        lvl = float(g["level"].iloc[0])
        dt = g["date"].dt.tz_localize(None) if g["date"].dt.tz is not None else g["date"]
        by = g.groupby(dt.dt.to_period(PERIOD[family]))[held].mean()
        per[band] = {"n": len(g), "level": lvl, "cover": float(g[held].mean()), "err": float((by - lvl).abs().mean()),
                     "worst": float((by - lvl).abs().max()), "worst_period": str((by - lvl).abs().idxmax()),
                     "low_periods": int((by < lvl - 0.05).sum()), "periods": len(by),
                     "width_ratio": float(g[width].mean() / g["width_model"].mean()),
                     "width": float(g[width].mean()), "iscore": float(g["iscore"].mean()) if held == "held" else None}
    pooled = {k: float(np.mean([v[k] for v in per.values()])) for k in ("err", "worst", "width_ratio", "cover")}
    return {"pooled": pooled, "bands": per}


def design(family: str) -> None:
    r = rows(family)
    lo, hi = DESIGN[family]
    res = {}
    for method, param in CANDIDATES:
        d = replay(r, family, method, param, until=hi)
        d = d[d["date"] >= pd.Timestamp(lo, tz=d["date"].dt.tz)]
        res[f"{method}:{param}"] = metrics(d, family)
        p = res[f"{method}:{param}"]["pooled"]
        isc = np.mean([v["iscore"] for v in res[f"{method}:{param}"]["bands"].values()])
        res[f"{method}:{param}"]["pooled"]["iscore"] = float(isc)
        print(f"{family} design {method:<4}{param:<6} cover {p['cover']:.4f}  err {p['err'] * 100:.2f}pt  worst {p['worst'] * 100:.2f}pt  "
              f"width x{p['width_ratio']:.3f}  iscore {isc * 100:.4f}", flush=True)
    base = res["base:0.0"]["pooled"]
    ok = {k: v["pooled"] for k, v in res.items() if k != "base:0.0" and v["pooled"]["width_ratio"] <= 1.10}
    choice = "base:0.0"
    if ok:
        best = min(ok, key=lambda k: ok[k]["err"])
        near = [k for k in ok if ok[k]["err"] <= ok[best]["err"] + 0.002]
        best = min(near, key=lambda k: ok[k]["iscore"])
        if ok[best]["err"] < base["err"]:
            choice = best
    print(f"{family} choice: {choice}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"design_{family}.json").write_text(json.dumps({"choice": choice, "results": res}, indent=1, default=float))


def test(family: str) -> None:
    flag = OUT / f"test_{family}.json"
    if flag.exists():
        sys.exit(f"{flag.name} exists: the test is read once (PREREG.md)")
    choice = json.loads((OUT / f"design_{family}.json").read_text())["choice"]
    method, param = choice.split(":")[0], float(choice.split(":")[1])
    lo, hi = TEST[family]
    r = rows(family)
    out = {"choice": choice}
    for name, (m, p) in (("base", ("base", 0.0)), ("chosen", (method, param))):
        d = replay(r, family, m, p, until=hi)
        d = d[d["date"] >= pd.Timestamp(lo, tz=d["date"].dt.tz)]
        out[name] = metrics(d, family)
        isc = np.mean([v["iscore"] for v in out[name]["bands"].values()])
        out[name]["pooled"]["iscore"] = float(isc)
        q = out[name]["pooled"]
        print(f"{family} test {name:<7}{choice if name == 'chosen' else 'base':<10} cover {q['cover']:.4f}  err {q['err'] * 100:.2f}pt  "
              f"worst {q['worst'] * 100:.2f}pt  width x{q['width_ratio']:.3f}  iscore {isc * 100:.4f}", flush=True)
        for band, v in out[name]["bands"].items():
            print(f"    {band:<14} n={v['n']:<6} cover {v['cover']:.3f}  err {v['err'] * 100:.2f}pt  worst {v['worst'] * 100:.1f}pt "
                  f"({v['worst_period']})  periods >5pt low {v['low_periods']}/{v['periods']}  width x{v['width_ratio']:.3f}")
    b, c = out["base"]["pooled"], out["chosen"]["pooled"]
    out["ships"] = bool(choice != "base:0.0" and c["err"] < b["err"] and c["worst"] < b["worst"] and c["width_ratio"] <= 1.10)
    print(f"{family} ships: {out['ships']}")
    flag.write_text(json.dumps(out, indent=1, default=float))


def build_bands(family: str) -> None:
    r = {"ihsg": ihsg_rows, "daily": daily_rows, "hourly": hourly_rows}[family]()
    OUT.mkdir(parents=True, exist_ok=True)
    r.to_parquet(OUT / f"bands_{family}.parquet")
    print(family, len(r), "rows", r["date"].min(), r["date"].max())


if __name__ == "__main__" and sys.argv[1] not in ("live", "state"):
    step, fam = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    {"bands": build_bands, "design": design, "test": test}[step](fam)


# ── the history state and the live logs ──────────────────────────────────────────────────────────────────────────────
def history_state(family: str) -> dict:
    """{band: {method, param, window, level, state, through}} from the whole history, the shipped choice only."""
    t = json.loads((OUT / f"test_{family}.json").read_text())
    method, param = t["choice"].split(":")[0], float(t["choice"].split(":")[1])
    if not t["ships"]:
        return {}
    r, out = rows(family), {}
    first = pd.Timestamp(DESIGN[family][0], tz=r["date"].dt.tz)
    for band, g in r.groupby("band", sort=False):
        g = g[(g["date"] >= first) & g["lo"].notna() & g["hi"].notna()].sort_values("t")
        known = np.where(np.isfinite(g["y_lo"]) & np.isfinite(g["y_hi"]), g["known"], np.inf)
        s = cf.scores(g["lo"], g["hi"], g["y_lo"], g["y_hi"])
        _, st = cf.track(g["t"], known, s, float(g["level"].iloc[0]), method, param, WINDOW[family], now=np.inf)
        done = g["date"][np.isfinite(known)]
        out[f"{family}:{band}"] = {"method": method, "param": param, "window": WINDOW[family], "level": float(g["level"].iloc[0]),
                                   "state": st, "through": str(done.max())}
    return out


def live() -> None:
    """The live hourly log (from 2026-12-01) replayed from the history state, base against adjusted (look 2 of this log
    for coverage: D-179 read it first)."""
    st = history_state("hourly")
    log = pd.read_csv(ROOT / "data" / "crypto-forecasts.csv")
    res = []
    for (side, h), g in log.groupby(["side", "h"]):
        g = g.sort_values("as_of")
        key = f"hourly:{side}_close{h}"
        t = g["as_of"].to_numpy(float) / H
        known = np.where(g["y"].notna(), t + h, np.inf)
        s = cf.scores(g["lo"], g["hi"], g["y"])
        c = st[key]
        q, _ = cf.track(t, known, s, c["level"], c["method"], c["param"], c["window"], c["state"])
        done = np.isfinite(s)
        model, adj = (s[done] <= 0), (s[done] <= q[done])
        lo, hi = cf.adjust(g["lo"], g["hi"], q)
        res.append({"band": key, "n": int(done.sum()), "model_held": float(model.mean()), "adjusted_held": float(adj.mean()),
                    "model_ci": cf.wilson(model.sum(), done.sum()), "adjusted_ci": cf.wilson(adj.sum(), done.sum()),
                    "width_ratio": float(np.mean((hi - lo)[done]) / np.mean((g["hi"] - g["lo"]).to_numpy()[done])),
                    "q_start": c["state"]["q"], "q_end": float(q[-1])})
        r = res[-1]
        print(f"{key:<22} n={r['n']:<4} model {r['model_held']:.3f} {np.round(r['model_ci'], 3)}  adjusted {r['adjusted_held']:.3f} "
              f"{np.round(r['adjusted_ci'], 3)}  width x{r['width_ratio']:.3f}  q {r['q_start']:+.3f} -> {r['q_end']:+.3f}")
    allm = sum(r["model_held"] * r["n"] for r in res) / sum(r["n"] for r in res)
    alla = sum(r["adjusted_held"] * r["n"] for r in res) / sum(r["n"] for r in res)
    print(f"pooled: model {allm:.3f}  adjusted {alla:.3f}  over {sum(r['n'] for r in res)} forecasts")
    (OUT / "live_hourly.json").write_text(json.dumps(res, indent=1, default=float))


def state() -> None:
    out = {}
    for fam in ("ihsg", "daily", "hourly"):
        out |= history_state(fam)
    path = ROOT / "config" / "brief_conformal.json"
    path.write_text(json.dumps({"_note": "Written by scripts/research/brief_r12/bands.py state: the shipped conformal choice per band "
                                "and the tracker state the history replay ended with (PREREG.md, part A).", **out}, indent=1, default=float))
    print(path, len(out), "bands")


if __name__ == "__main__" and sys.argv[1] in ("live", "state"):
    {"live": live, "state": state}[sys.argv[1]]()
