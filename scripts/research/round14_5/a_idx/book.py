"""Round 14.5 A: the daily IDX book per version (PREREG.md). One demo account (Rp 100 m, 1% risk x the version's
multiplier, config/risk.yaml limits as batch.demo_account applies them, plus the bot's one-position-a-stock rule),
design and validation continuous, a fresh account per validation bear episode, P&L by regime and by rule, per-rule
cells, the adoption rule, the recovery cells (D20/D60) and COMBO.

  .venv/bin/python scripts/research/round14_5/a_idx/book.py check     # account == batch.demo_account
  .venv/bin/python scripts/research/round14_5/a_idx/book.py run       # writes out/book.json, out/book.md
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_engine as RE  # noqa: E402

C = RE.C
OUT = HERE / "out"
BOOK = RE.BOOK
SHORT = {BOOK[0]: "v10", BOOK[1]: "Alt v4", BOOK[2]: "Calm v5", BOOK[3]: "Elliott v11", BOOK[4]: "NH Squeeze",
         BOOK[5]: "Turtle", BOOK[6]: "Foreign Acc"}
ORDER = {s: i for i, s in enumerate(BOOK)}
RISK = yaml.safe_load((C.ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
REG = C.regimes()
LAB = REG["regime"]
DSPLIT = C.dnum(C.SPLIT)
BREADTH0 = pd.Timestamp("2008-03-18")
EQ0 = 100_000_000.0


# ── trades ───────────────────────────────────────────────────────────────────
@lru_cache(maxsize=32)
def engine_trades(version: str) -> pd.DataFrame:
    t = pd.read_parquet(OUT / f"trades_{version}.parquet")
    t = t[~t["entry_up_locked"] & (t["reason"] != "end_of_data")].copy()
    for c in ("sig_day", "entry_day", "exit_day"):
        t[c] = pd.to_datetime(t[c]).astype("datetime64[ns]")
    t["regime"] = t["sig_day"].map(LAB).fillna("none")
    t["e"] = (t["entry_day"] - C.DAY0).dt.days.astype(int)
    t["x"] = (t["exit_day"] - C.DAY0).dt.days.astype(int)
    t["sd"] = (t["sig_day"] - C.DAY0).dt.days.astype(int)
    t["ord"] = t["strategy"].map(ORDER)
    return t


@lru_cache(maxsize=1)
def ihsg_vol_mult() -> pd.Series:
    """E2: min(1, m / v), v = IHSG 20-session std of daily returns at the session, m = its 2001-2017 median."""
    c = REG["close"].astype(float)
    v = c.pct_change().rolling(20).std()
    m = v[(v.index >= "2001-01-01") & (v.index < C.SPLIT)].median()
    return (m / v).clip(upper=1.0)


@lru_cache(maxsize=1)
def recovery_flags() -> dict[int, pd.Series]:
    """True on a non-bear session that had a bear label within the previous N sessions (IHSG sessions)."""
    bear = (LAB == "bear").astype(float).where(LAB != "none")
    out = {}
    for n in (20, 60):
        seen = bear.shift(1).rolling(n, min_periods=1).max() > 0
        out[n] = seen & (LAB != "bear") & (LAB != "none")
    return out


# version -> source version per stem (None = removed), multiplier per (stem, regime), throttle, vol
def _flat(m):
    return lambda stem, rg: m


SPECS: dict[str, dict] = {}


def spec(src: dict, mult=None, throttle=False, vol=False, kind="gate", insample=False):
    return {"src": src, "mult": mult or _flat(1.0), "throttle": throttle, "vol": vol, "kind": kind, "insample": insample}


def _src(default: str, **over) -> dict:
    return {s: over.get(s, default) for s in BOOK}


def build_specs() -> None:
    v10, alt, calm, ell, nhs, tur, fa = BOOK
    S = SPECS
    S["BASE"] = spec(_src("BASE"), kind="base")
    S["W1-BEAR-OFF"] = spec(_src("G1"), insample=True)
    S["W1-BEAR-Q"] = spec({**_src("G1"), v10: "BASE", alt: "BASE", tur: "BASE"},
                          lambda s, rg: 0.25 if (s in (v10, alt, tur) and rg == "bear") else 1.0,
                          kind="risk", insample=True)
    S["W1-ALL-OFF"] = spec({**_src("W1-ALL-OFF"), fa: None}, insample=True)

    def w1q(s, rg):
        if s in (v10, alt):
            return {"bull": 1.0, "mixed": 0.25, "bear": 0.25}.get(rg, 1.0)
        if s in (calm, ell, nhs):
            return {"mixed": 0.25}.get(rg, 1.0)   # bear already gated (G1 trades)
        if s == tur:
            return 0.25 if rg == "bear" else 1.0
        return 0.25 if rg in ("bull", "mixed") else 1.0  # fa, bear gated
    S["W1-ALL-Q"] = spec({**_src("G1"), v10: "BASE", alt: "BASE", tur: "BASE"}, w1q, kind="risk", insample=True)
    for g in ("G2", "G3-FAST", "G4-DD15", "G5-DD20"):
        S[g] = spec(_src(g))
    for g in ("G6-B50", "G7-B40"):
        S[g] = spec({**_src("BASE"), **{s: g for s in RE.NO_FILTER}})
    S["X1"] = spec(_src("X1"), insample=True)
    S["X2"] = spec(_src("X2"))
    S["R1"] = spec(_src("BASE"), lambda s, rg: {"mixed": 0.5, "bear": 0.25}.get(rg, 1.0), kind="risk", insample=True)
    S["R2"] = spec(_src("BASE"), lambda s, rg: {"mixed": 0.5, "bear": 0.0}.get(rg, 1.0), kind="risk", insample=True)
    S["R3"] = spec(_src("BASE"), lambda s, rg: {"bear": 0.25}.get(rg, 1.0), kind="risk", insample=True)
    S["D1"] = spec(_src("D1"), insample=True)
    S["E1"] = spec(_src("BASE"), throttle=True, kind="risk")
    S["E2"] = spec(_src("BASE"), vol=True, kind="risk")
    S["E3"] = spec({**_src("BASE"), fa: None}, insample=True)


def book_trades(v: str, k: float) -> pd.DataFrame:
    sp = SPECS[v]
    parts = []
    for stem, src in sp["src"].items():
        if src is None:
            continue
        t = engine_trades(src)
        parts.append(t[(t["strategy"] == stem) & (t["k"] == k)])
    t = pd.concat(parts, ignore_index=True)
    t["mult"] = [sp["mult"](s, rg) for s, rg in zip(t["strategy"], t["regime"], strict=True)]
    if sp["vol"]:
        t["mult"] *= t["sig_day"].map(ihsg_vol_mult()).fillna(1.0).to_numpy()
    return t.sort_values(["e", "sym", "ord"], kind="stable").reset_index(drop=True)


# ── account ──────────────────────────────────────────────────────────────────
def account(t: pd.DataFrame, throttle: bool = False, dedupe: bool = True) -> dict:
    """batch.demo_account's rules with a per-trade risk multiplier, the one-position-a-stock rule and the E1 throttle.
    t must be sorted (entry day, symbol, rule order)."""
    acct, pos = RISK.get("account", {}), RISK.get("position", {})
    risk_frac = float(acct.get("risk_per_trade_pct", 1.0)) / 100
    max_open = float(acct.get("max_open_risk_pct", 100)) / 100
    max_pos = float(pos.get("max_position_pct", 100)) / 100
    bucket = float(RISK.get("buckets", {}).get("idx_stocks", 100)) / 100
    bal = peak = EQ0
    max_dd = 0.0
    open_: list[dict] = []
    pnl = np.zeros(len(t))
    took = np.zeros(len(t), bool)
    taken = skipped = held = 0

    def close_until(day: int, inclusive: bool) -> None:
        nonlocal bal, peak, max_dd
        for p in sorted((p for p in open_ if p["x"] < day or (inclusive and p["x"] == day)), key=lambda p: p["x"]):
            open_.remove(p)
            g = p["cost"] * p["pct"] / 100
            bal += g
            pnl[p["i"]] = g
            peak = max(peak, bal)
            max_dd = min(max_dd, 100 * (bal / peak - 1))

    cols = [t[c].to_numpy() for c in ("e", "x", "sym", "entry", "stop", "pct", "mult")]
    for i, (e, x, s, en, st, p, m) in enumerate(zip(*cols, strict=True)):
        if m <= 0 or st is None or en == st:
            continue
        close_until(int(e), False)
        if dedupe and any(o["sym"] == s for o in open_):
            held += 1
            continue
        if throttle and bal <= 0.95 * peak:
            m = m * 0.5
        per_share = abs(en - st)
        used = sum(o["cost"] for o in open_)
        room = max_open * bal - sum(o["risk"] for o in open_)
        qty = min(risk_frac * m * bal, room) / per_share
        qty = min(qty, max_pos * bal / en, (min(bucket * bal, bal) - used) / en)
        qty = np.floor(max(qty, 0) / C.LOT) * C.LOT
        if qty <= 0:
            skipped += 1
            continue
        taken += 1
        took[i] = True
        open_.append({"x": int(x), "cost": qty * en, "risk": qty * per_share, "pct": p, "sym": s, "i": i})
    close_until(max((o["x"] for o in open_), default=0), True)
    ret = 100 * (bal / EQ0 - 1)
    return {"ret": round(ret, 2), "dd": round(max_dd, 1), "mar": round(ret / -max_dd, 2) if max_dd < 0 else None,
            "taken": taken, "skipped": skipped, "held": held, "_pnl": pnl, "_took": took}


def summarize(t: pd.DataFrame, a: dict) -> dict:
    took = a["_took"]
    tk = t[took]
    out = {k: a[k] for k in ("ret", "dd", "mar", "taken", "skipped", "held")}
    out["mean_r_taken"] = round(float(tk["r"].mean()), 3) if len(tk) else None
    out["sum_r_all"] = round(float((t["r"] * t["mult"]).sum()), 1)
    out["n_all"] = int((t["mult"] > 0).sum())
    out["mean_r_all"] = round(float(t.loc[t["mult"] > 0, "r"].mean()), 3) if out["n_all"] else None
    g = pd.Series(a["_pnl"], index=t.index)
    out["pnl_by_regime"] = {rg: round(float(100 * g[t["regime"] == rg].sum() / EQ0), 2) for rg in ("bull", "mixed", "bear")}
    out["n_by_regime"] = {rg: int((took & (t["regime"] == rg).to_numpy()).sum()) for rg in ("bull", "mixed", "bear")}
    out["meanr_by_regime"] = {rg: (round(float(tk.loc[tk["regime"] == rg, "r"].mean()), 3)
                                   if (tk["regime"] == rg).any() else None) for rg in ("bull", "mixed", "bear")}
    out["pnl_by_rule"] = {SHORT[s]: round(float(100 * g[t["strategy"] == s].sum() / EQ0), 2) for s in BOOK}
    return out


def windows(t: pd.DataFrame) -> dict[str, pd.DataFrame]:
    w = {"design": t[t["sd"] < DSPLIT], "design_b": t[(t["sig_day"] >= BREADTH0) & (t["sd"] < DSPLIT)],
         "validation": t[t["sd"] >= DSPLIT]}
    for _, e in C.episodes().iterrows():
        if e["first"] >= C.SPLIT:
            w[f"ep {e['first'].date()}"] = t[(t["sig_day"] >= e["first"]) & (t["sig_day"] <= e["last"])]
    return {k: v.reset_index(drop=True) for k, v in w.items()}


def evaluate(v: str) -> dict:
    sp = SPECS[v]
    res = {}
    for k in (1.0, 2.0):
        t = book_trades(v, k)
        for wn, wt in windows(t).items():
            res[f"{wn}|{k:g}x"] = summarize(wt, account(wt, sp["throttle"])) if len(wt) else None
    res["cells"] = cells(v)
    return res


def cells(v: str) -> dict:
    """Per rule: trades, mean R at 1x and 2x, win %, design and validation (multiplier > 0 only)."""
    out = {}
    t1, t2 = book_trades(v, 1.0), book_trades(v, 2.0)
    for stem in BOOK:
        row = {}
        for per, f in (("design", lambda d: d["sd"] < DSPLIT), ("validation", lambda d: d["sd"] >= DSPLIT)):
            a = t1[(t1["strategy"] == stem) & f(t1) & (t1["mult"] > 0)]
            b = t2[(t2["strategy"] == stem) & f(t2) & (t2["mult"] > 0)]
            row[per] = {"n": len(a), "r1": round(float(a["r"].mean()), 3) if len(a) else None,
                        "r2": round(float(b["r"].mean()), 3) if len(b) else None,
                        "win": round(float(100 * (a["r"] > 0).mean()), 1) if len(a) else None}
        out[SHORT[stem]] = row
    return out


# ── adoption ─────────────────────────────────────────────────────────────────
def adopt(v: str, R: dict) -> dict:
    b, x = R["BASE"], R[v]
    dkey = "design_b" if v in ("G6-B50", "G7-B40") else "design"
    c1 = (x["validation|1x"]["ret"] > b["validation|1x"]["ret"] and x["validation|2x"]["ret"] > b["validation|2x"]["ret"]
          and (x["validation|1x"]["mar"] or 0) >= (b["validation|1x"]["mar"] or 0))
    c2 = x[f"{dkey}|2x"]["ret"] >= b[f"{dkey}|2x"]["ret"] - 1.0
    eps = [k[:-3] for k in b if k.startswith("ep ") and k.endswith("|1x")]
    better = 0
    for e in eps:
        bb, xx = b[f"{e}|1x"], x[f"{e}|1x"]
        rb = bb["ret"] if bb else 0.0
        rx = xx["ret"] if xx else 0.0
        better += rx >= rb
    c3 = better >= 3
    return {"validation": c1, "design": c2, "episodes": f"{better}/{len(eps)}", "adopted": bool(c1 and c2 and c3),
            "design_window": dkey}


def recovery_cells() -> dict:
    out = {}
    fl = recovery_flags()
    for k in (1.0, 2.0):
        t = book_trades("BASE", k)
        t = t[t["regime"].isin(["bull", "mixed"])]
        for n, f in fl.items():
            rec = t["sig_day"].map(f).fillna(False).astype(bool)
            for stem in [*BOOK, "book"]:
                s = t if stem == "book" else t[t["strategy"] == stem]
                r = rec[s.index]
                for per, pm in (("design", s["sd"] < DSPLIT), ("validation", s["sd"] >= DSPLIT)):
                    for lab, m in (("recovery", r & pm), ("other", ~r & pm)):
                        x = s[m]
                        out.setdefault(f"D{n}", {}).setdefault(SHORT.get(stem, stem), {})[f"{per}|{lab}|{k:g}x"] = (
                            len(x), round(float(x["r"].mean()), 3) if len(x) else None)
    return out


def combine(gate: str, risk: str) -> str:
    g, r = SPECS[gate], SPECS[risk]
    name = f"COMBO[{gate}+{risk}]"
    src = dict(g["src"])
    if r["src"] != SPECS["BASE"]["src"]:  # W1-*-Q carry their own gates: keep the stricter (a removed rule stays out)
        src = {s: (None if (g["src"][s] is None or r["src"][s] is None) else g["src"][s]) for s in BOOK}
    SPECS[name] = spec(src, r["mult"], r["throttle"], r["vol"], kind="combo", insample=g["insample"] or r["insample"])
    return name


def fmt_row(v: str, R: dict, A: dict | None) -> str:
    x = R[v]
    a1, a2, d1, d2 = x["validation|1x"], x["validation|2x"], x["design|1x"], x["design|2x"]
    eps = " / ".join(f"{x[k]['ret']:+.1f}" if x[k] else "-" for k in x if k.startswith("ep ") and k.endswith("|1x"))
    ad = "" if A is None else ("ADOPTED" if A["adopted"] else f"no (val {'ok' if A['validation'] else 'x'}, des "
                               f"{'ok' if A['design'] else 'x'}, ep {A['episodes']})")
    return (f"| {v} | {a1['ret']:+.1f} / {a2['ret']:+.1f} | {a1['dd']:.1f} | {a1['mar']} | {a1['taken']} | "
            f"{a1['mean_r_taken']:+.3f} | {a1['sum_r_all']:+.1f} | {d1['ret']:+.1f} / {d2['ret']:+.1f} | {d1['dd']:.1f} | "
            f"{eps} | {ad} |")


def run() -> None:
    build_specs()
    order = ["BASE", "W1-BEAR-OFF", "W1-BEAR-Q", "W1-ALL-OFF", "W1-ALL-Q", "G2", "G3-FAST", "G4-DD15", "G5-DD20",
             "G6-B50", "G7-B40", "X1", "X2", "R1", "R2", "R3", "D1", "E1", "E2", "E3"]
    R = {v: evaluate(v) for v in order}
    A = {v: adopt(v, R) for v in order if v != "BASE"}
    adopted = sorted([v for v in A if A[v]["adopted"]], key=lambda v: -(R[v]["validation|1x"]["mar"] or -9))
    gates = [v for v in adopted if SPECS[v]["kind"] == "gate"]
    risks = [v for v in adopted if SPECS[v]["kind"] == "risk"]
    combo = None
    if gates and risks:
        combo = combine(gates[0], risks[0])
    elif len(adopted) >= 2:
        combo = combine(adopted[0], adopted[1]) if SPECS[adopted[1]]["kind"] == "risk" else None
    if combo:
        R[combo] = evaluate(combo)
        A[combo] = adopt(combo, R)
        order.append(combo)
    final = sorted([v for v in A if A[v]["adopted"]], key=lambda v: -(R[v]["validation|1x"]["mar"] or -9))[:3]
    rec = recovery_cells()
    clean = {v: {k: ({kk: vv for kk, vv in s.items() if not kk.startswith("_")} if isinstance(s, dict) else s)
                 for k, s in R[v].items()} for v in R}
    (OUT / "book.json").write_text(json.dumps({"results": clean, "adoption": A, "adopted_ranked": adopted,
                                               "combo": combo, "finalists": final, "recovery": rec,
                                               "insample": {v: SPECS[v]["insample"] for v in order}},
                                              indent=1, default=str))
    eps_names = [k[3:-3] for k in R["BASE"] if k.startswith("ep ") and k.endswith("|1x")]
    L = ["# Daily IDX book per version (round 14.5 A)", "",
         "Rp 100 m, 1% risk x multiplier, config/risk.yaml limits, one position a stock. Validation = signals "
         "2018-01-01..2026-12-11, design = before 2018 (2002-2017), each one continuous account; episodes = fresh account "
         "per validation bear episode (" + ", ".join(eps_names) + "). Return % at 1x / 2x.", "",
         "| version | val ret 1x / 2x | val maxDD | val MAR | taken | mean R taken | sum R all | design ret 1x / 2x | "
         "design maxDD | bear episodes 1x | adoption |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    L += [fmt_row(v, R, A.get(v)) for v in order]
    L += ["", f"Adopted, ranked by validation MAR: {adopted}. COMBO: {combo}. Finalists: {final}.", ""]
    L += ["## P&L by regime inside the validation account (1x, % of Rp 100 m; trades taken)", "",
          "| version | bull | mixed | bear |", "|---|---|---|---|"]
    for v in order:
        a = R[v]["validation|1x"]
        L.append(f"| {v} | " + " | ".join(f"{a['pnl_by_regime'][rg]:+.1f} ({a['n_by_regime'][rg]})"
                                            for rg in ("bull", "mixed", "bear")) + " |")
    L += ["", "## P&L by rule inside the validation account (1x, %)", "",
          "| version | " + " | ".join(SHORT.values()) + " |", "|---|" + "---|" * len(SHORT)]
    for v in order:
        a = R[v]["validation|1x"]
        L.append(f"| {v} | " + " | ".join(f"{a['pnl_by_rule'][s]:+.1f}" for s in SHORT.values()) + " |")
    L += ["", "## Per-rule cells (trades, mean R 1x / 2x, win %), design | validation", ""]
    for v in order:
        L.append(f"- **{v}**: " + "; ".join(
            f"{r} {c['design']['n']}, {c['design']['r1']} / {c['design']['r2']} | {c['validation']['n']}, "
            f"{c['validation']['r1']} / {c['validation']['r2']}, {c['validation']['win']}%"
            for r, c in R[v]["cells"].items()))
    (OUT / "book.md").write_text("\n".join(L))
    print("\n".join(L[4:5 + len(order) + 3]))


def check() -> None:
    """My account with dedupe off and multipliers 1 must equal batch.demo_account on the baseline."""
    from edgewise.backtest import batch
    build_specs()
    for k in (1.0, 2.0):
        t = book_trades("BASE", k)
        for wn, wt in windows(t).items():
            if wn.startswith("ep"):
                continue
            mine = account(wt, dedupe=False)
            ts = [{"entry_time": int(e), "exit_time": int(x), "symbol": s, "entry": float(en), "stop": float(st),
                   "pct": float(p)} for e, x, s, en, st, p in wt[["e", "x", "sym", "entry", "stop", "pct"]]
                  .itertuples(index=False)]
            ref = batch.demo_account(ts, EQ0, C.LOT, "idx")
            ok = (round(mine["ret"], 2) == ref["return_pct"] and mine["dd"] == ref["max_drawdown_pct"]
                  and mine["taken"] == ref["taken"] and mine["skipped"] == ref["skipped"])
            print(wn, k, "mine", mine["ret"], mine["dd"], mine["taken"], mine["skipped"], "ref", ref["return_pct"],
                  ref["max_drawdown_pct"], ref["taken"], ref["skipped"], "OK" if ok else "MISMATCH")
            assert ok


if __name__ == "__main__":
    {"check": check, "run": run}[sys.argv[1]]()
