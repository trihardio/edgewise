"""Round 13 W3: run the pre-registered event families (PREREG.md).
  .venv/bin/python scripts/research/idx_round13/w3_events/run.py design     # design + validation, every cell
  .venv/bin/python scripts/research/idx_round13/w3_events/run.py finalists  # apply the finalist rule -> finalists.json
  .venv/bin/python scripts/research/idx_round13/w3_events/run.py holdout    # ONE look at the finalists (refuses twice)
Writes design.json / holdout.json (+ trades parquet) to data/results/research/idx_round13/w3_events/."""
from __future__ import annotations

import csv
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[3] / "src"))
import common as C  # noqa: E402

SEED, DRAWS, TOP = 13, 3, 20
HOLD_START = C.dnum(C.WINDOWS["holdout"][0])


# ── data on one calendar ─────────────────────────────────────────────────────
ST = C.load_stocks()
SYMS = sorted(ST)
IH = C.load_ihsg()
CAL = IH.index.to_numpy().astype(int)
NC = len(CAL)
POS = {}                                    # sym -> array over CAL of the stock's bar index (-1 = no bar)
VAL = np.full((NC, len(SYMS)), np.nan)
ELIG = np.zeros((NC, len(SYMS)), bool)
LOCK = np.zeros((NC, len(SYMS)), bool)
for j, s in enumerate(SYMS):
    S = ST[s]
    k = np.searchsorted(CAL, S.day)
    ok = (k < NC) & (CAL[np.minimum(k, NC - 1)] == S.day)
    p = np.full(NC, -1)
    p[k[ok]] = np.nonzero(ok)[0]
    POS[s] = p
    VAL[k[ok], j] = S.val20[ok]
    ELIG[k[ok], j] = S.elig[ok]
    LOCK[k[ok], j] = S.lock_dn[ok]
SIDX = {s: j for j, s in enumerate(SYMS)}
N_SPLITS = C.attach_split_factors(ST)


def top_n(t: int, n: int = TOP) -> list[str]:
    v = np.where(ELIG[t], VAL[t], -np.inf)
    order = np.argsort(-v)[:n]
    return [SYMS[j] for j in order if np.isfinite(v[j])]


# ── signals: dicts {sym, kind, pos, arg, t} (t = calendar index of the decision bar) ───────────────────────────────
def sig_open_hold(sym, t, n):
    p = POS[sym][t]
    return None if p < 0 else {"sym": sym, "kind": "open_hold", "pos": int(p), "arg": n, "t": t}


def fam_f1(lo: int, hi: int) -> dict[str, list]:
    r = IH.pct_change()
    sd = r.rolling(60).std().shift(1)
    trig = {"T1": (r <= -0.025), "T2": (IH / IH.shift(3) - 1 <= -0.05) & (IH <= IH.rolling(20).min()),
            "T3": (r <= -2 * sd)}
    out = {}
    for tn, m in trig.items():
        days = [t for t in np.nonzero(m.to_numpy())[0] if lo <= CAL[t] <= hi]
        for n in (3, 5):
            out[f"F1-{tn}-h{n}"] = [x for t in days for x in (sig_open_hold(s, t, n) for s in top_n(t)) if x]
    return out


def fam_f2(lo: int, hi: int) -> dict[str, list]:
    out = {f"F2-{a}-h{n}": [] for a in ("L1", "L2") for n in (3, 5)}
    for s in SYMS:
        S = ST[s]
        pc = np.r_[np.nan, S.c[:-1]]
        arb_r = 1 - C.arb_pct(S.day, pc) / 100
        above = S.c / pc > arb_r + C.tick(pc) / pc + 0.001
        l1 = S.lock_dn & S.elig
        l2 = np.r_[False, S.lock_dn[:-1]] & ~S.lock_dn & above & S.elig
        for name, m in (("L1", l1), ("L2", l2)):
            for p in np.nonzero(m)[0]:
                if not lo <= S.day[p] <= hi:
                    continue
                t = int(np.searchsorted(CAL, S.day[p]))
                for n in (3, 5):
                    out[f"F2-{name}-h{n}"].append({"sym": s, "kind": "open_hold", "pos": int(p), "arg": n, "t": t})
    return out


def msci_events() -> list[dict]:
    return list(csv.DictReader(open(C.OUT / "msci_events.csv")))


def fam_f3(lo: int, hi: int) -> dict[str, list]:
    out = {"F3-M1": [], "F3-M2": [], "F3-M3": []}
    for e in msci_events():
        if not e["effective"] or e["code"] == "":
            continue
        sym = "IDX:" + e["code"]
        if sym not in POS:
            continue
        a, x = C.dnum(e["announce"]), C.dnum(e["effective"])
        te = int(np.searchsorted(CAL, a, side="right"))       # first IDX session after the announcement date
        tx = int(np.searchsorted(CAL, x, side="right")) - 1   # the session on (or last before) the effective date
        if te >= NC or tx >= NC or tx < te:
            continue
        p_sig, p_x = POS[sym][te - 1], POS[sym][tx]
        if e["flow"] == "BUY":
            if p_sig < 0 or p_x < 0 or not lo <= CAL[te] <= hi:
                continue
            d = {"sym": sym, "kind": "open_close", "pos": int(p_sig), "arg": int(p_x), "t": te - 1,
                 "review": e["review"]}
            out["F3-M1"].append(d)
            if e["st"] == "1":
                out["F3-M2"].append(dict(d))
        else:
            if p_x < 0 or not lo <= CAL[tx] <= hi:
                continue
            out["F3-M3"].append({"sym": sym, "kind": "moc_hold", "pos": int(p_x), "arg": 5, "t": tx,
                                 "review": e["review"]})
    return out


def breaks() -> list[int]:
    wd = lambda d: (int(d) + 3) % 7  # 1970-01-01 was a Thursday; Monday = 0
    return [i for i in range(NC - 1) if any(wd(x) < 5 for x in range(CAL[i] + 1, CAL[i + 1]))]


def fam_f4(lo: int, hi: int) -> dict[str, list]:
    out = {"F4-H1": [], "F4-H2": []}
    for p in breaks():
        t = p - 3
        if t < 0 or not lo <= CAL[t + 1] <= hi:
            continue
        for s in top_n(t):
            ps, pp = POS[s][t], POS[s][p]
            if ps < 0 or pp < 0 or pp - ps != 3:  # the stock traded every session of the run-up
                continue
            out["F4-H1"].append({"sym": s, "kind": "open_close", "pos": int(ps), "arg": int(pp), "t": t})
            out["F4-H2"].append({"sym": s, "kind": "open_hold", "pos": int(ps), "arg": 3, "t": t})
    return out


def fam_f5(lo: int, hi: int) -> dict[str, list]:
    out = {"F5-O1": [], "F5-O2": []}
    for t in range(61, NC):
        if not lo <= CAL[t] <= hi:
            continue
        for s in top_n(t - 1):
            a, b = POS[s][t - 1], POS[s][t]
            if a < 0 or b != a + 1:
                continue
            out["F5-O1"].append({"sym": s, "kind": "moc_hold", "pos": int(b), "arg": 1, "t": t})
            out["F5-O2"].append({"sym": s, "kind": "open_close", "pos": int(a), "arg": int(b), "t": t - 1})
    return out


# ── simulation, controls, reports ───────────────────────────────────────────
def sim(d: dict, k: float = 1.0) -> C.Fill:
    S = ST[d["sym"]]
    if d["kind"] == "open_hold":
        return C.simulate(S, d["pos"], hold=d["arg"], k=k)
    if d["kind"] == "open_close":
        return C.simulate(S, d["pos"], exit_close_pos=d["arg"], k=k)
    if not S.elig[d["pos"] - 1]:  # MOC: the universe is read on the bar before
        return C.Fill(False, "not_eligible")
    return C.simulate(S, d["pos"], entry="close", entry_pos=d["pos"], hold=d["arg"], k=k)


def eligible(d: dict) -> bool:
    S = ST[d["sym"]]
    return bool(S.elig[d["pos"] - 1] if d["kind"] == "moc_hold" else S.elig[d["pos"]])


def take(sigs: list[dict], one_pos: bool = True) -> pd.DataFrame:
    rows, busy = [], defaultdict(lambda: -1)
    for d in sorted(sigs, key=lambda d: (ST[d["sym"]].day[d["pos"]], d["sym"])):
        if not eligible(d):
            continue
        f = sim(d)
        if not f.ok:
            continue
        if one_pos and f.entry_day <= busy[d["sym"]]:
            continue
        f2 = sim(d, 2.0)
        C.RAW_TICKS = True
        fr = sim(d)
        C.RAW_TICKS = False
        busy[d["sym"]] = f.exit_day
        rows.append({"sym": d["sym"], "entry_day": f.entry_day, "exit_day": f.exit_day, "entry": f.entry,
                     "stop": f.stop, "exit": f.exit, "r": f.r, "pct": f.pct, "reason": f.reason, "bars": f.bars,
                     "r2x": f2.r if f2.ok else np.nan, "r_raw": fr.r if fr.ok else np.nan,
                     "pct_raw": fr.pct if fr.ok else np.nan, "window": C.window_of(f.entry_day),
                     "regime": C.regime(f.entry_day), "_i": len(rows), "_sig": d})
    return pd.DataFrame(rows)


def controls(df: pd.DataFrame, cell_sigs: list[dict], rng, do_a: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(a) same symbol random eligible days in the same window, >= 10 sessions from its signals; (b) same day,
    random other eligible symbol not signalling in the cell that day. Same entry/exit structure."""
    sigpos = defaultdict(list)
    sig_by_t = defaultdict(set)
    for d in cell_sigs:
        sigpos[d["sym"]].append(d["pos"])
        sig_by_t[d["t"]].add(d["sym"])
    sigpos = {s: np.array(v) for s, v in sigpos.items()}
    ra, rb = [], []
    for _, row in df.iterrows():
        d, w = row["_sig"], row["window"]
        S = ST[d["sym"]]
        lo, hi = (C.dnum(x) for x in C.WINDOWS[w])
        shift = 1 if d["kind"] == "moc_hold" else 0
        cand = np.nonzero(S.elig & (S.day >= lo) & (S.day <= hi))[0] + shift if do_a else np.array([], int)
        cand = cand[cand < len(S.c) - 1]
        far = np.min(np.abs(cand[:, None] - sigpos[d["sym"]][None, :]), axis=1) >= 10 if len(cand) else cand
        cand = cand[far]
        for p in rng.choice(cand, size=min(DRAWS, len(cand)), replace=False) if len(cand) else []:
            dd = dict(d, pos=int(p))
            if d["kind"] == "open_close":
                dd["arg"] = int(p + (d["arg"] - d["pos"]))
            f = sim(dd)
            if f.ok:
                ra.append({"entry_day": f.entry_day, "r": f.r, "pct": f.pct, "sym": d["sym"]})
        t = d["t"]
        others = [SYMS[j] for j in np.nonzero(ELIG[t])[0] if SYMS[j] not in sig_by_t[t] and SYMS[j] != d["sym"]]
        exit_t = None
        if d["kind"] == "open_close":
            exit_t = int(np.searchsorted(CAL, S.day[d["arg"]]))
        for s in rng.choice(others, size=min(DRAWS, len(others)), replace=False) if others else []:
            p = POS[s][t]
            if p < 0:
                continue
            dd = dict(d, sym=s, pos=int(p))
            if d["kind"] == "moc_hold":
                dd["pos"] = int(POS[s][t])
            if exit_t is not None:
                q = POS[s][exit_t]
                if q < 0 or q <= p:
                    continue
                dd["arg"] = int(q)
            f = sim(dd)
            if f.ok:
                rb.append({"entry_day": f.entry_day, "r": f.r, "pct": f.pct, "sym": s})
    return pd.DataFrame(ra), pd.DataFrame(rb)


def report(df: pd.DataFrame, ca: pd.DataFrame, cb: pd.DataFrame, w: str) -> dict:
    out = C.summary(df, C.years_in(w) if w in C.WINDOWS else None)
    if df.empty:
        return out
    out["mean_r_2x"] = round(float(df["r2x"].mean()), 4)
    raw = df.dropna(subset=["r_raw"]).assign(r=lambda x: x["r_raw"])
    out["rawtick"] = {"mean_r": round(float(raw["r"].mean()), 4), "pf": round(C.pf(raw["r"]), 3),
                      "boot_p5_r": round(C.boot_p5(raw), 4), "mean_net_pct": round(float(raw["pct_raw"].mean()), 3)}
    out["without_best5pct_syms"] = C.without_best(df)
    out["drop_one_year_min"] = C.drop_year_min(df)
    out["ctrl_a_same_sym"] = {"n": len(ca), "mean_r": round(float(ca["r"].mean()), 4) if len(ca) else None}
    out["ctrl_b_same_day"] = {"n": len(cb), "mean_r": round(float(cb["r"].mean()), 4) if len(cb) else None}
    r = df["r"].to_numpy()
    out["win_loss_ratio"] = round(float(r[r > 0].mean() / -r[r <= 0].mean()), 2) if (r > 0).any() and (r <= 0).any() else None
    out["by_year"] = C.by_year(df)
    out["exit_reasons"] = df["reason"].value_counts().to_dict()
    out["by_regime"] = {k: {"n": len(g), "mean_r": round(float(g["r"].mean()), 3)} for k, g in df.groupby("regime")}
    out["demo"] = C.demo(df)
    return out


FAMS = {"F1": fam_f1, "F2": fam_f2, "F3": fam_f3, "F4": fam_f4, "F5": fam_f5}


def run_window(lo: str, hi: str, cells_wanted: set[str] | None, windows: list[str], tag: str) -> dict:
    rng = np.random.default_rng(SEED)
    res, all_trades = {}, []
    for fam, fn in FAMS.items():
        t0 = time.time()
        cells = fn(C.dnum(lo), C.dnum(hi))
        for cell, sigs in cells.items():
            if cells_wanted is not None and cell not in cells_wanted:
                continue
            df = take(sigs, one_pos=not cell.startswith("F5"))
            if df.empty:
                res[cell] = {"signals": len(sigs), "trades": 0}
                continue
            df = df[df["window"].isin(windows)]
            if cell.startswith("F5"):
                ca = pd.DataFrame(columns=["entry_day", "r", "pct", "sym"])
                cb = controls(df.sample(min(len(df), 3000), random_state=SEED), sigs, rng, do_a=False)[1]
            else:
                ca, cb = controls(df, sigs, rng)
            ent = {"signals": len(sigs)}
            for w in windows:
                m = df["window"] == w
                ma = ca["entry_day"].map(C.window_of) == w if len(ca) else []
                mb = cb["entry_day"].map(C.window_of) == w if len(cb) else []
                ent[w] = report(df[m], ca[ma] if len(ca) else ca, cb[mb] if len(cb) else cb, w)
            if len(windows) > 1:
                ent["pooled"] = report(df, ca, cb, "pooled")
            if cell.startswith("F5"):
                g = df.copy()
                ent["gross_mean_pct"] = round(float(((g["exit"] / g["entry"]) - 1).mean() * 100), 4)
            res[cell] = ent
            all_trades.append(df.drop(columns=["_sig", "_i"]).assign(cell=cell))
        print(f"{fam} done in {time.time() - t0:.0f}s", flush=True)
    if all_trades:
        pd.concat(all_trades).to_parquet(C.OUT / f"trades_{tag}.parquet")
    return res


def finalist_rule(res: dict) -> list[str]:
    q = []
    for cell, e in res.items():
        if cell.startswith("F5") or "pooled" not in e:
            continue
        d, v, p = e.get("design", {}), e.get("validation", {}), e["pooled"]
        ok = (d.get("trades", 0) and v.get("trades", 0) and d["mean_r"] > 0 and v["mean_r"] > 0
              and p["trades"] >= 100 and p["pf"] >= 1.3 and p["boot_p5_r"] > 0 and p["mean_r_2x"] > 0
              and p["without_best5pct_syms"] > 0
              and p["ctrl_a_same_sym"]["mean_r"] is not None and p["mean_r"] > p["ctrl_a_same_sym"]["mean_r"]
              and p["ctrl_b_same_day"]["mean_r"] is not None and p["mean_r"] > p["ctrl_b_same_day"]["mean_r"])
        if ok:
            q.append((p["boot_p5_r"], cell))
    picked, per = [], defaultdict(int)
    for _, cell in sorted(q, reverse=True):
        fam = cell.split("-")[0]
        if len(picked) < 3 and per[fam] < 2:
            picked.append(cell)
            per[fam] += 1
    return picked


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "design":
        res = run_window(C.WINDOWS["design"][0], C.WINDOWS["validation"][1], None, ["design", "validation"], "design")
        res["_meta"] = {"split_events_attached": N_SPLITS, "run_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        json.dump(res, open(C.OUT / "design.json", "w"), indent=1, default=str)
    elif cmd == "finalists":
        res = json.load(open(C.OUT / "design.json"))
        f = C.OUT / "finalists.json"
        if f.exists():
            sys.exit("finalists.json exists: the finalists are already named")
        picked = finalist_rule(res)
        json.dump({"named_at": time.strftime("%Y-%m-%d %H:%M:%S"), "finalists": picked}, open(f, "w"), indent=1)
        print("finalists:", picked)
    elif cmd == "holdout":
        lock = C.OUT / "holdout.lock"
        if lock.exists():
            sys.exit("holdout already looked at once")
        fin = json.load(open(C.OUT / "finalists.json"))["finalists"]
        if not fin:
            sys.exit("no finalists: no holdout look")
        lock.write_text(time.strftime("%Y-%m-%d %H:%M:%S"))
        res = run_window(C.WINDOWS["holdout"][0], C.WINDOWS["holdout"][1], set(fin), ["holdout"], "holdout")
        res["_meta"] = {"split_events_attached": N_SPLITS, "run_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        json.dump(res, open(C.OUT / "holdout.json", "w"), indent=1, default=str)
