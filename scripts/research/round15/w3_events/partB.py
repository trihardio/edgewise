"""Part B: new event families at minute resolution (PREREG.md table V1-V15; round 2 versions R2-* appended later).
  .venv/bin/python -I scripts/research/round15/w3_events/partB.py round1
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402

H = pd.Timedelta(hours=1)
OUT = HERE / "out"
SPOT = lib.DATA / "spot1d"
SPOT_CDN = "https://data.binance.vision/data/spot/monthly/klines"

# id: (family, kinds, side, entry, L, stop_mult, tR, hold_min, managed)
V = {
    "V1": ("F1", None, -1, "market", 15, 1.0, 2.0, 1440, False),
    "V2": ("F1", None, -1, "market", 60, 1.0, 2.0, 1440, False),
    "V3": ("F1", None, -1, "market", 15, 1.0, 2.0, 1440, True),
    "V4": ("F1", None, -1, "limit", 15, 1.0, 2.0, 1440, False),
    "V5": ("F1", None, -1, "stop", 60, 1.0, 2.0, 1440, False),
    "V6": ("F1", None, 1, "market", 1, 0.5, 2.0, 60, False),
    "V7": ("F2", ["spot_list"], 1, "market", 1, 1.0, 2.0, 60, False),
    "V8": ("F2", ["spot_list"], -1, "market", 60, 2.0, 2.0, 1440, False),
    "V9": ("F3", ["LIST_KRW"], 1, "market", 1, 1.0, 2.0, 60, False),
    "V10": ("F3", ["LIST_KRW"], -1, "market", 60, 2.0, 2.0, 1440, False),
    "V11": ("F3", ["CAUTION"], -1, "market", 1, 2.0, 2.0, 1440, False),
    "V12": ("F4", ["tag_add_first"], -1, "market", 1, 2.0, 2.0, 1440, False),
    "V13": ("F4", ["seed_remove"], 1, "market", 1, 2.0, 2.0, 1440, False),
    "V14": ("F5", ["hodler_pool"], 1, "market", 1, 1.0, 2.0, 60, False),
    "V15": ("F5", ["hodler_pool"], -1, "market", 60, 2.0, 2.0, 1440, False),
    # round 2 (DEVIATIONS.md item 3), V5's children, design only
    "R2-1": ("F1", None, -1, "stop", 5, 1.0, 2.0, 1440, False),
    "R2-2": ("F1", None, -1, "stop", 30, 1.0, 2.0, 1440, False),
    "R2-3": ("F1", None, -1, "stop", 60, 1.0, 2.0, 1440, False),
    "R2-4": ("F1", None, -1, "stop", 60, 1.0, 2.0, 720, False),
    "R2-5": ("F1", None, -1, "stop", 60, 1.0, 3.0, 1440, False),
    "R2-6": ("F1", None, -1, "stop", 60, 1.0, 2.0, 1440, True),
}
ORDER_END = {"R2-4": 360}                                   # minutes after launch the sell stop stays live (default 720)
GATE = {"R2-3": lambda regime, fast_bear: regime != "bull"}  # chosen on V5's design table


# ── spot daily bars for the F1 stop (Binance spot, closed bars before the launch day) ──
def spot_daily(sym: str, day: pd.Timestamp) -> pd.DataFrame | None:
    f = lib.SHARED / "spot_1d" / f"{sym}.parquet"
    d = pd.read_parquet(f) if f.exists() else None
    need_a = day - pd.Timedelta(days=16)
    if d is None or d.index.min() > need_a or d.index.max() < day - pd.Timedelta(days=1):
        parts = []
        for m in sorted({need_a.strftime("%Y-%m"), (day - pd.Timedelta(days=1)).strftime("%Y-%m")}):
            p = SPOT / f"{sym}-{m}.parquet"
            if not p.exists():
                raw = lib._get(f"{SPOT_CDN}/{sym}/1d/{sym}-1d-{m}.zip")
                if raw is None:
                    continue
                x = lib._parse(raw)
                SPOT.mkdir(parents=True, exist_ok=True)
                x.to_parquet(p)
            parts.append(pd.read_parquet(p))
        if parts:
            d = pd.concat(([d] if d is not None else []) + parts)
            d = d[~d.index.duplicated()].sort_index()
    return d


def spot_atr_frac(base: str, launch: pd.Timestamp) -> float | None:
    d = spot_daily(f"{base}USDT", launch.floor("D"))
    if d is None:
        return None
    d = d[d.index < launch.floor("D")]                  # bars closed before the launch day
    if len(d) < 15:
        return None
    hh, ll, pc = d.high.to_numpy()[-14:], d.low.to_numpy()[-14:], d.close.to_numpy()[-15:-1]
    atr = float((np.maximum(hh, pc) - np.minimum(ll, pc)).mean())
    return float(np.clip(atr / d.close.iloc[-1], 0.02, 0.25))


# ── one event, one version ──
def trade(vid: str, b: lib.Bars, ev_min: int, S_base: float | None, atr: float | None, k: float,
          sig_override: int | None = None) -> dict | None:
    fam, _, side, entry, L, mult, tR, hold, managed = V[vid]
    m0 = ev_min if sig_override is None else sig_override   # signal minute (F1: the launch minute)
    m_exit = m0 + hold if fam == "F1" else m0 + 1 + hold if hold == 60 else m0 + hold
    if entry == "market":
        i = b.first_traded(m0 + 1 + L)
        if i is None:
            return None
        S = mult * S_base if fam == "F1" else mult * atr / b.o[i]
        return lib.walk(b, i, m_exit, side, S, tR, k=k, managed=managed)
    if entry == "limit":                                    # V4: sell limit at close(launch+15) x (1 + S/2)
        j = b.idx_at_or_after(m0 + 16) - 1
        if j < 0:
            return None
        lim = b.c[j] * (1 + S_base / 2)
        q = lib.limit_fill(b, m0 + 16, m0 + 360, lim, side)
        if q is None:
            return {"unfilled": True}
        return lib.walk(b, q, m_exit, side, mult * S_base, tR, k=k, fill=lim, maker=True)
    if entry == "stop":                                     # V5: sell stop at the low of the first 60 minutes
        a, z = b.idx_at_or_after(m0), b.idx_at_or_after(m0 + L)
        if z <= a:
            return None
        lvl = float(b.l[a:z].min())
        f = lib.stop_fill(b, m0 + L, m0 + ORDER_END.get(vid, 720), lvl, side)
        if f is None:
            return {"unfilled": True}
        return lib.walk(b, f[0], m_exit, side, mult * S_base, tR, k=k, fill=f[1])
    raise ValueError(entry)


def prepare(e) -> dict | None:
    """Bars and the stop inputs for one event, or None when the perp was not tradable."""
    b = lib.Bars(e.perp, e.t - 27 * H, e.t + 26 * H)
    if len(b.t) == 0:
        return None
    if e.fam == "F1":
        tr = np.nonzero(b.qv > 0)[0]
        if not len(tr):
            return None
        launch_min = int(b.t[tr[0]])
        S = spot_atr_frac(e.coin, pd.Timestamp(launch_min * lib.NS_MIN, tz="UTC"))
        return None if S is None else {"b": b, "m": launch_min, "S": S, "atr": None,
                                        "t": pd.Timestamp(launch_min * lib.NS_MIN, tz="UTC")}
    hb = b.hourly()
    if hb[(hb.index > e.t - 25 * H) & (hb.index <= e.t - H)].empty:
        return None
    atr = lib.atr24(b, e.t)
    if atr is None or atr <= 0:
        return None
    return {"b": b, "m": lib.to_min(e.t.floor("min")), "S": None, "atr": atr, "t": e.t}


def run(vids: list[str], ks=(1.0, 2.0), f1_splits=("design",)) -> pd.DataFrame:
    """F1 (the only family that can pass) is read on design only until its finalists are frozen."""
    ev = pd.read_csv(lib.DATA / "events.csv", parse_dates=["t"])
    ev = ev[(ev.fam != "F1") | ev.split.isin(f1_splits)]
    reg = lib.regimes()
    fams = {V[v][0] for v in vids}
    rows = []
    for _, e in ev[ev.fam.isin(fams)].iterrows():
        p = prepare(e)
        if p is None:
            continue
        lab, fb = lib.label_at(reg, p["t"])
        for v in vids:
            fam, kinds = V[v][0], V[v][1]
            if fam != e.fam or (kinds and e.kind not in kinds) or (v in GATE and not GATE[v](lab, fb)):
                continue
            for k in ks:
                r = trade(v, p["b"], p["m"], p["S"], p["atr"], k)
                base = dict(vid=v, k=k, sym=e.perp, coin=e.coin, t=p["t"], day=p["t"].floor("D"), split=e.split,
                            year=p["t"].year, regime=lab, fast_bear=fb)
                if r is None:
                    continue
                if r.get("unfilled"):
                    rows.append({**base, "unfilled": True})
                    continue
                rows.append({**base, "unfilled": False, **{x: r[x] for x in ("entry_time", "exit_time", "entry", "S",
                             "why", "gross", "fees", "fund", "fund_real", "net", "R", "held_min")}})
    return pd.DataFrame(rows)


def summarize(T: pd.DataFrame) -> dict:
    out = {}
    for (v, k), g in T.groupby(["vid", "k"]):
        f = g[~g.unfilled]
        f = f.assign(entry_time=f.day)                     # cluster on the event day
        if V[v][3] in ("limit", "stop"):                    # unfilled orders count as 0R (brief)
            z = g[g.unfilled].assign(entry_time=g[g.unfilled].day, R=0.0, net=0.0, sym=g[g.unfilled].sym)
            f = pd.concat([f, z[f.columns.intersection(z.columns)]], ignore_index=True)
        d = {sp: lib.stats(f[f.split == sp]) for sp in ("design", "validation")}
        d["fill_rate"] = round(float((~g.unfilled).mean()), 3)
        d["by_year"] = {int(y): [len(x), lib.stats(x)["mean"]] for y, x in f.groupby("year")}
        for sp in ("design", "validation"):
            x = f[f.split == sp]
            d[f"regime_{sp}"] = {r: [len(y), lib.stats(y)["mean"]] for r, y in x.groupby("regime")}
            d[f"fastbear_{sp}"] = {str(r): [len(y), lib.stats(y)["mean"]] for r, y in x.groupby("fast_bear")}
        sec_a, sec_b = f[(f.year >= 2023) & (f.year <= 2024)], f[f.year >= 2025]
        d["secondary_2023_24"], d["secondary_2025_26"] = lib.stats(sec_a), lib.stats(sec_b)
        out[f"{v}|{k:g}x"] = d
    return out


def main(stage: str):
    if stage == "round2":
        T = run([v for v in V if v.startswith("R2-")])
        T.to_csv(OUT / "partB_round2_trades.csv", index=False)
        S = summarize(T)
        (OUT / "partB_round2.json").write_text(json.dumps(S, indent=1, default=str))
        for key, d in S.items():
            ds = d["design"]
            print(f"{key:8s} D n{ds.get('n', 0)} d{ds.get('days', 0)} {ds.get('mean')} pf{ds.get('pf')} b5{ds.get('boot5')} "
                  f"win{ds.get('win')} be{ds.get('be_win')} fill{d['fill_rate']}")
    if stage == "round1":
        T = run(list(V))
        T.to_csv(OUT / "partB_round1_trades.csv", index=False)
        S = summarize(T)
        (OUT / "partB_round1.json").write_text(json.dumps(S, indent=1, default=str))
        for key, d in S.items():
            ds, vs = d["design"], d["validation"]
            print(f"{key:8s} D n{ds.get('n', 0)} d{ds.get('days', 0)} {ds.get('mean')} pf{ds.get('pf')} b5{ds.get('boot5')} | "
                  f"V n{vs.get('n', 0)} d{vs.get('days', 0)} {vs.get('mean')} pf{vs.get('pf')} fill{d['fill_rate']}")


if __name__ == "__main__":
    main(sys.argv[1])
