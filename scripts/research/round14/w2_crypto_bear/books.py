"""F5 regime-switched books (PREREG.md F5): components chosen on design data only, judged as one book."""
from __future__ import annotations

import glob
import json

import numpy as np
import pandas as pd

import common as C
import fam

RUNS = {"Donchian v1": "crypto-trend-donchian-34a3eaba8691", "Donchian v3": "crypto-trend-donchian-v3-6401bafc2c0f",
        "Crash Rebound v2": "crypto-crash-rebound-v2-8905a0d92f57",
        "Cross-Sectional Momentum": "crypto-xs-momentum-4b5749453ac2",
        "Trend Pullback": "crypto-trend-pullback-f0a9aab606ac"}


def round2(run: str) -> pd.DataFrame:
    mem = {m: set(v) for m, v in json.loads((C.BV / "pit_top40.json").read_text()).items()}
    fs = glob.glob(str(C.RES / "crypto_round2" / "trades" / run / "*.parquet"))
    t = pd.concat([x for x in (pd.read_parquet(f) for f in fs) if len(x)], ignore_index=True)
    t["et"] = pd.to_datetime(t["entry_time"], utc=True)
    t = t[[s in mem.get(m, ()) for s, m in zip(t["symbol"], t["et"].dt.strftime("%Y-%m"))]]
    one, two = t[~t["x2"]].copy(), t[t["x2"]]
    key = ["symbol", "listing", "entry_time"]
    one = one.merge(two[key + ["r"]].rename(columns={"r": "r2"}), on=key, how="left")
    day = one["et"].dt.floor("D") - pd.Timedelta("1D")
    out = pd.DataFrame({"coin": one["symbol"], "day": day, "r": one["r"], "r2": one["r2"],
                        "exit_day": pd.to_datetime(one["exit_time"], utc=True),
                        "stop_pct": (one["entry"] - one["stop"]).abs() / one["entry"]})
    out["lab"] = C.label_of_day(out["day"])
    out["split"] = C.split_of(out["day"])
    out["ep"] = C.episode_of(out["day"])
    return out


def year_pos(x: pd.DataFrame) -> str:
    y = x.groupby(x["day"].dt.year)["r"].mean()
    return f"{int((y > 0).sum())}/{len(y)} years > 0 (" + ", ".join(f"{k}: {v:+.2f}" for k, v in y.items()) + ")"


def main() -> None:
    res = json.loads((C.OUT / "fam_results.json").read_text())
    ft = pd.read_parquet(C.OUT / "fam_trades.parquet")
    # L*: the daily long with the highest design mean R over bull + mixed signal days
    longs = {k: round2(v) for k, v in RUNS.items()}
    dm = {k: float(t[(t.split == "design") & t.lab.isin(["bull", "mixed"])]["r"].mean()) for k, t in longs.items()}
    lstar = max(dm, key=dm.get)

    def best(prefixes: tuple[str, ...]) -> str | None:
        c = {k: v["design"]["mean"] for k, v in res.items() if k.startswith(prefixes) and v["design"].get("n", 0) >= 30
             and v["design"]["mean"] > 0}
        return max(c, key=c.get) if c else None

    sstar, f2s, f3s = best(("F1", "F4")), best(("F2",)), best(("F3",))
    L = longs[lstar]
    leg = lambda v: ft[ft.version == v].assign(leg=v) if v else ft.iloc[0:0]  # noqa: E731
    books = {
        "E1": pd.concat([L[L.lab.isin(["bull", "mixed"])].assign(leg=lstar), leg(sstar)]),
        "E2": pd.concat([L[L.lab == "bull"].assign(leg=lstar), leg(sstar)]),
        "E3": pd.concat([L[L.lab.isin(["bull", "mixed"])].assign(leg=lstar), leg(sstar), leg(f2s)]),
        "E4": pd.concat([L[L.lab.isin(["bull", "mixed"])].assign(leg=lstar), leg(sstar), leg(f3s)]),
        f"{lstar} alone (all regimes)": L.assign(leg=lstar),
        f"bear leg {sstar} alone": leg(sstar),
        f"bear leg {f3s} alone": leg(f3s),
    }
    lines = [f"# F5 books\n\nDesign bull+mixed mean R of the daily longs: " +
             ", ".join(f"{k} {v:+.3f}" for k, v in dm.items()) + f"\nL* = {lstar}; S* = {sstar}; F2* = {f2s}; F3* = {f3s}.\n",
             "| book | split | cell | ex best 3 coins + 10 days | demo 1% (ret / max DD) | demo 0.25% | years |",
             "|---|---|---|---|---|---|---|"]
    out = {"lstar": lstar, "sstar": sstar, "f2star": f2s, "f3star": f3s, "design_means": dm, "books": {}}
    for name, b in books.items():
        out["books"][name] = {}
        for sp in ("design", "validation"):
            x = b[b.split == sp]
            c = C.cell(x)
            if c.get("n", 0):
                c["demo1"], c["demo025"] = fam.demo_dd(x, 0.01), fam.demo_dd(x, 0.0025)
                c["years"] = year_pos(x)
            out["books"][name][sp] = c
            if c.get("n", 0):
                lines.append(f"| {name} | {sp} | {C.fmt(c)} | {c.get('ex3c10d')} | {c['demo1'].get('ret_pct')}% / "
                             f"{c['demo1'].get('max_dd_pct')}% | {c['demo025'].get('ret_pct')}% / {c['demo025'].get('max_dd_pct')}% | "
                             f"{c['years']} |")
    (C.OUT / "books.md").write_text("\n".join(lines) + "\n")
    C.dump("books.json", out)
    print(lines[0][:600])


if __name__ == "__main__":
    main()
