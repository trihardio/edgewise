"""LIT AMD research runner. PREREG.md fixes everything this file does.

  .venv/bin/python scripts/research/lit_amd/run.py r1 <group>         round 1 (design only): E1/E2/E3 x all/ny
Groups: nq, fx, majors, alts, memes. Trade lists go to data/results/research/lit_amd/<round>/<group>/<version>.parquet
and a summary to <round>/<group>/summary.json. A split loads only its own bars plus 7 days of warm-up before it, so a
design run never reads a validation bar.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402
import rules  # noqa: E402
import sim  # noqa: E402
import stats  # noqa: E402

ROOT = HERE.parents[2]
BV = ROOT / "data" / "cache" / "binance_vision"
W2_15M = ROOT / "scripts" / "research" / "round15" / "w2_alts_ltf" / "data" / "perp_15m"  # read only (round 15's)
WARMUP = pd.Timedelta(days=60)  # 60 days: the L8 trend lever needs a 50-day mean (review item 8)
MEME_EXCLUDE = {"BTC", "LUNA", "MASK", "BLZ", "JOE", "RONIN", "SC", "GHST", "AI", "BABY", "AVA", "PUMP"}

LSE_SPLITS = {"design": ("2017-01-01", "2023-01-01"), "valid": ("2023-01-01", "2026-12-12")}
GROUPS = {
    "nq": dict(kind="lse", insts=[("NQ", 0.25)], s="5min", cost=("nq", None), splits=LSE_SPLITS),
    "fx": dict(kind="lse", insts=[("EURUSD", 1e-5), ("GBPUSD", 1e-5), ("USDJPY", 1e-3), ("AUDUSD", 1e-5)],
               s="5min", cost=("fx", None), splits=LSE_SPLITS),
    "majors": dict(kind="c1m", insts=[("BTCUSDT", 0.1), ("ETHUSDT", 0.01)], s="5min", cost=("crypto", "major"),
                   splits={"design": ("2020-01-01", "2023-01-01"), "valid": ("2023-01-01", "2026-12-11")}),
    "alts": dict(kind="c15m", tier="alt", s="1h", cost=("crypto", "alt"),
                 splits={"design": ("2020-10-01", "2023-01-01"), "valid": ("2023-01-01", "2026-11-01")}),
    "memes": dict(kind="c15m", tier="meme", s="1h", cost=("crypto", "meme"),
                  splits={"design": ("2020-10-01", "2023-01-01"), "valid": ("2023-01-01", "2026-11-01")}),
}
R1 = [(e, w) for e in ("E1", "E2", "E3") for w in ("all", "ny")]


def memes() -> set[str]:
    cg = []
    for f in sorted((ROOT / "data" / "cache" / "lit_amd").glob("cg_meme_p*.json")):
        cg += json.loads(f.read_text())
    return {r["symbol"].upper() for r in cg} - MEME_EXCLUDE


def base_of(sym: str) -> str:
    b = sym.removesuffix("USDT")
    for pre in ("1000000", "1000", "1M"):
        if b.startswith(pre) and len(b) > len(pre):
            return b[len(pre):]
    return b


def members() -> dict[str, list[str]]:
    return json.loads((BV / "perp_members_100.json").read_text())


def crypto_universe(tier: str, start: str, end: str) -> dict[str, set[str]]:
    """coin → the months (YYYY-MM) it is a top-100 member inside [start, end), for the tier."""
    mm = memes()
    out: dict[str, set[str]] = {}
    for month, coins in members().items():
        if not (start[:7] <= month < end[:7]):
            continue
        for c in coins:
            if c in ("BTCUSDT", "ETHUSDT"):
                continue
            is_meme = base_of(c) in mm
            if (tier == "meme") == is_meme:
                out.setdefault(c, set()).add(month)
    return out


def load_15m(coin: str) -> pd.DataFrame | None:
    for folder in (lib.CRYPTO_15M, W2_15M):
        p = folder / f"{coin}.parquet"
        if p.exists():
            d = pd.read_parquet(p)
            if "time" in d.columns:
                d = d.set_index("time")
            d.index = pd.to_datetime(d.index, utc=True).as_unit("ns")
            d = d[~d.index.duplicated()].sort_index()
            return d[lib.COLS].astype(float)
    return None


def instruments(group: str, split: str):
    """Yields (name, E bars of the split + warm-up, tick, allowed-month set or None, tick is relative)."""
    g = GROUPS[group]
    a, b = g["splits"][split]
    lo, hi = pd.Timestamp(a, tz="UTC") - WARMUP, pd.Timestamp(b, tz="UTC")
    if g["kind"] in ("lse", "c1m"):
        for name, tick in g["insts"]:
            E = lib.load_lse(name) if g["kind"] == "lse" else lib.load_crypto(name, "1m")
            yield name, E[(E.index >= lo) & (E.index < hi)], tick, None, False
        return
    for coin, months in sorted(crypto_universe(g["tier"], a, b).items()):
        E = load_15m(coin)
        if E is None:
            print(f"  {coin}: no 15m file, skipped", flush=True)
            continue
        E = E[(E.index >= lo) & (E.index < hi)]
        if len(E) < 500:
            continue
        yield coin, E, 1e-4, months, True  # tick = 1 bp of the price at each decision (no future median)


def cost_fn(group: str):
    m, tier = GROUPS[group]["cost"]
    return lambda p: lib.side_cost(m, p, tier or "major")


def run_versions(group: str, split: str, versions, s_rule: str | None = None, sig_filter=None, manage=None,
                 cost_mult: float = 1.0) -> dict[str, pd.DataFrame]:
    """Trade lists per version name 'E2_ny' for one split. sig_filter(name, E, sigs, split) → kept signals."""
    g = GROUPS[group]
    a, _ = g["splits"][split]
    t0 = pd.Timestamp(a, tz="UTC")
    s_rule = s_rule or g["s"]
    cf = cost_fn(group)
    out: dict[str, list[pd.DataFrame]] = {f"{e}_{w}": [] for e, w in versions}
    for name, E, tick, months, rel in instruments(group, split):
        ev, _ = rules.detect(E, s_rule)
        for e, w in versions:
            sg = [s for s in rules.signals(E, ev, e, w, tick, tick_rel=rel) if E.index[s.i] >= t0]
            if months is not None:
                sg = [s for s in sg if E.index[s.i].strftime("%Y-%m") in months]
            if sig_filter is not None:
                sg = sig_filter(name, E, sg, split)
            tr = sim.run(E, sg, cf, tick, cost_mult=cost_mult, manage=manage, tick_rel=rel)
            if len(tr):
                tr["inst"] = name
                out[f"{e}_{w}"].append(tr)
    return {k: (pd.concat(v, ignore_index=True) if v else pd.DataFrame()) for k, v in out.items()}


def run_configs(group: str, split: str, configs: list[dict]) -> dict[str, pd.DataFrame]:
    """Many versions in one pass over the instruments. A config: name, e, w, s (structure rule or None), f (signal
    filter or None), manage (dict or None), cm (cost multiplier, default 1)."""
    g = GROUPS[group]
    t0 = pd.Timestamp(g["splits"][split][0], tz="UTC")
    cf = cost_fn(group)
    out: dict[str, list[pd.DataFrame]] = {c["name"]: [] for c in configs}
    for name, E, tick, months, rel in instruments(group, split):
        evs: dict[str, list] = {}
        for c in configs:
            s_rule = c.get("s") or g["s"]
            if s_rule not in evs:
                evs[s_rule] = rules.detect(E, s_rule)[0]
            sg = [s for s in rules.signals(E, evs[s_rule], c["e"], c["w"], tick, tick_rel=rel)
                  if E.index[s.i] >= t0]
            if months is not None:
                sg = [s for s in sg if E.index[s.i].strftime("%Y-%m") in months]
            if c.get("f") is not None:
                sg = c["f"](name, E, sg, split)
            tr = sim.run(E, sg, cf, tick, cost_mult=c.get("cm", 1.0), manage=c.get("manage"), tick_rel=rel)
            if len(tr):
                tr["inst"] = name
                out[c["name"]].append(tr)
    return {k: (pd.concat(v, ignore_index=True) if v else pd.DataFrame()) for k, v in out.items()}


def save(rnd: str, group: str, trades: dict[str, pd.DataFrame], extra: dict | None = None) -> dict:
    d = lib.OUT / rnd / group
    d.mkdir(parents=True, exist_ok=True)
    summ = {}
    for k, tr in trades.items():
        if len(tr):
            tr.to_parquet(d / f"{k}.parquet")
        summ[k] = stats.summary(tr)
    if extra:
        summ.update(extra)
    (d / "summary.json").write_text(json.dumps(summ, indent=1, default=str))
    return summ


def r1(group: str) -> None:
    tr = run_versions(group, "design", R1)
    tr2 = run_versions(group, "design", R1, cost_mult=2.0)
    summ = save("r1", group, tr, {f"{k}@2x": stats.summary(v) for k, v in tr2.items()})
    for k in tr:
        s, s2 = summ[k], summ[f"{k}@2x"]
        print(f"{group} {k}: n={s.get('n')} mean={s.get('mean_r')} win={s.get('win')} pf={s.get('pf')} "
              f"fill={s.get('fill')} /yr={s.get('per_year')} | 2x mean={s2.get('mean_r')}", flush=True)


def _best(summ: dict, keys: list[str]) -> str:
    """PREREG pick rule: highest design mean R among versions with >= 100 trades, else the most trades."""
    ok = [k for k in keys if summ.get(k, {}).get("n", 0) >= 100]
    if ok:
        return max(ok, key=lambda k: summ[k]["mean_r"])
    return max(keys, key=lambda k: summ.get(k, {}).get("n", 0))


def lever_set(group: str, pick: str, r1s: dict) -> tuple[dict, dict]:
    """The round 2 lever configs on the round 1 pick, and the pieces the stack is built from."""
    import levers as L
    g = GROUPS[group]
    e, w = pick.split("_")
    s0 = g["s"]
    alt_w = "ny" if w == "all" else "lon_ny"
    slow = {"majors": "15min", "alts": "4h", "memes": "4h"}.get(group)
    smt_e = e if e in ("E2", "E3") else _best(r1s, [f"E2_{w}", f"E3_{w}"]).split("_")[0]
    cf = cost_fn(group)
    pieces = {
        "L1_smt": dict(f=lambda s: L.smt(s), e=smt_e) if group in ("nq", "fx", "majors") else None,
        "L2_poi": dict(f=lambda s: L.poi(s, group)),
        "L3_news": dict(f=lambda s: L.news()),
        "L4_window": dict(w=alt_w),
        "L5_rr2": dict(f=lambda s: L.min_rr(2.0)),
        "L6_be": dict(manage={"be_at_r": 1.0}),
        "L7_cost": dict(f=lambda s: L.cost_share(cf)),
        "L8_trend": dict(f=lambda s: L.trend(group)),
        "L9_slow": dict(s=slow) if slow else None,
    }
    pieces = {k: v for k, v in pieces.items() if v is not None}
    cfgs = {}
    for k, p in pieces.items():
        s_rule = p.get("s", s0)
        cfgs[k] = dict(name=k, e=p.get("e", e), w=p.get("w", w), s=s_rule,
                       f=p["f"](s_rule) if "f" in p else None, manage=p.get("manage"), levers=[k])
    return cfgs, dict(pieces=pieces, e=e, w=w, s0=s0)


def stack_config(group: str, kept: list[str], base: dict, name: str = "stack") -> tuple[dict, list[str]]:
    """All kept levers on the pick's entry; a lever that cannot sit on that entry (SMT on a limit entry) is left out."""
    import levers as L
    p = base["pieces"]
    s_rule = p["L9_slow"]["s"] if "L9_slow" in kept else base["s0"]
    w = p["L4_window"]["w"] if "L4_window" in kept else base["w"]
    fs, used = [], []
    for k in kept:
        if k == "L1_smt" and base["e"] == "E1":
            continue
        if "f" in p[k]:
            fs.append(p[k]["f"](s_rule))
        used.append(k)
    manage = {"be_at_r": 1.0} if "L6_be" in kept else None
    return dict(name=name, e=base["e"], w=w, s=s_rule, f=L.chain(*fs) if fs else None, manage=manage,
                levers=used), used


def r2(group: str) -> None:
    r1s = json.loads((lib.OUT / "r1" / group / "summary.json").read_text())
    vers = [k for k in r1s if "@" not in k]
    pick = _best(r1s, vers)
    base_mean = r1s[pick].get("mean_r", float("nan"))
    cfgs, base = lever_set(group, pick, r1s)
    tr = run_configs(group, "design", list(cfgs.values()))
    summ = {k: stats.summary(v) for k, v in tr.items()}
    # each lever against its own base: SMT runs on E2/E3 when the pick is E1, so its base is that entry's round 1 mean
    own = {k: r1s.get(f"{cfgs[k]['e']}_{base['w']}", {}).get("mean_r", base_mean) if k == "L1_smt" else base_mean
           for k in summ}
    kept = [k for k, s in summ.items() if s.get("n", 0) >= 100 and s.get("mean_r", -9) >= own[k] + 0.03]
    stack, used = stack_config(group, kept, base)
    finals = [stack]
    ok = [k for k in summ if summ[k].get("n", 0) >= 100]
    best_single = max(ok, key=lambda k: summ[k]["mean_r"]) if ok else None
    if best_single and best_single not in (used if len(used) == 1 else []):
        finals.append(dict(cfgs[best_single], name=f"single_{best_single}"))
    trs = run_configs(group, "design", finals + [dict(c, name=c["name"] + "@2x", cm=2.0) for c in finals])
    fsum = {k: stats.summary(v) for k, v in trs.items()}
    finalists = [c["name"] for c in finals
                 if fsum[c["name"]].get("mean_r", -9) >= 0.10 and fsum[c["name"] + "@2x"].get("mean_r", -9) > 0]
    out = dict(pick=pick, pick_design=r1s[pick], levers=summ, kept=kept, stack_levers=used, finals=fsum,
               finalists=finalists, best_single=best_single)
    d = lib.OUT / "r2" / group
    d.mkdir(parents=True, exist_ok=True)
    for k, v in {**tr, **trs}.items():
        if len(v):
            v.to_parquet(d / f"{k}.parquet")
    (d / "summary.json").write_text(json.dumps(out, indent=1, default=str))
    print(f"{group}: pick {pick} mean {base_mean}", flush=True)
    for k, s in summ.items():
        print(f"  {k}: n={s.get('n')} mean={s.get('mean_r')} win={s.get('win')} pf={s.get('pf')}", flush=True)
    print(f"  kept {kept}; stack {used}", flush=True)
    for k, s in fsum.items():
        print(f"  {k}: n={s.get('n')} mean={s.get('mean_r')} pf={s.get('pf')}", flush=True)
    print(f"  finalists (design >= +0.10R and > 0 at 2x): {finalists}", flush=True)


if __name__ == "__main__":
    cmd, grp = sys.argv[1], sys.argv[2]
    {"r1": r1, "r2": r2}[cmd](grp)
