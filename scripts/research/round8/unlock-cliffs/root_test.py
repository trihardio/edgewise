"""Step 4: root test of H-U on the 8 fixed cells (X 2|5 % x entry T-14|T-7 x exit T+1|T+14), design events only.

Net short return = -(exit open / entry open - 1) - 0.4% round trip + real funding over [entry 00:00, exit 00:00)
(a short receives positive funding). Controls, both net of the same costs and real funding:
 (a) same coin, same calendar quarter as the entry day, 200 random entry days (seeded, with replacement) whose
     window of the same length does not overlap [T_j - 30, T_j + 14] of ANY >= 2% cliff j of that coin (so a control
     never holds the event's own run-up or fall: the same-month-random-entry trap). Needs >= 5 eligible days.
 (b) equal-weight short of every other live alt perp (all coin perps except BTC, ETH and the event coin, traded on
     the entry day) over the same entry and exit days.
Pass: 95% cluster-bootstrap interval (resampling entry weeks) of the mean excess over BOTH controls above zero, and
the mean excess over each control positive in at least 3 of the 4 design years 2021, 2022, 2023, 2024 (2020 events,
3 in all, stay in the pooled figures).

  .venv/bin/python -I scripts/research/round8/unlock-cliffs/root_test.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

YEARS = (2021, 2022, 2023, 2024)
COST = 0.004
DRAWS = 200


def load():
    E = pd.read_parquet(lib.OUT / "events_design.parquet")
    O = pd.read_parquet(lib.OUT / "panel_open.parquet")
    F = pd.read_parquet(lib.OUT / "panel_fund.parquet")
    C = pd.read_parquet(lib.OUT / "panel_close.parquet")
    CD = pd.read_parquet(lib.OUT / "coin_days_design.parquet")
    for d in (O, F, C):
        assert d.index.max() < lib.CUT
    assert E["exit"].max() < lib.CUT
    return E, O, F, C, CD


class Px:
    def __init__(self, O, F, C):
        self.O, self.F, self.Cf = O, F, C.ffill()
        self.days = O.index
        self.pos = {d: i for i, d in enumerate(self.days)}
        self.Ov, self.Fv, self.Cv = O.to_numpy(), F.reindex(index=O.index, columns=O.columns).to_numpy(), self.Cf.to_numpy()
        self.col = {s: j for j, s in enumerate(O.columns)}

    def short_net(self, j: np.ndarray, i0: int, i1: int) -> np.ndarray:
        """Net short return for columns j entering at day index i0, exiting at day index i1 (open; last close before
        i1 when the coin did not trade on i1). Funding NaN counts as 0."""
        po = self.Ov[i0, j]
        px = self.Ov[i1, j] if i1 < len(self.days) else np.full(len(j), np.nan)
        px = np.where(np.isfinite(px), px, self.Cv[i1 - 1, j])
        f0 = self.Fv[i0, j]
        f1 = self.Fv[i1, j] if i1 < len(self.days) else np.full(len(j), np.nan)
        # funding: last known cumulative value at or before the exit day
        f1 = np.where(np.isfinite(f1), f1, self._last_f(j, i1))
        fund = np.nan_to_num(f1 - f0)
        return -(px / po - 1) - COST + fund

    def _last_f(self, j, i1):
        out = np.full(len(j), np.nan)
        for k, jj in enumerate(j):
            col = self.Fv[:min(i1, len(self.days) - 1) + 1, jj]
            ok = np.flatnonzero(np.isfinite(col))
            out[k] = col[ok[-1]] if len(ok) else np.nan
        return out


def control_a(E, px: Px, CD) -> np.ndarray:
    zones = {}
    for p, g in CD[CD["pct"] >= 2].groupby("perp"):
        zones[p] = [(t - pd.Timedelta("30D"), t + pd.Timedelta("14D")) for t in g["T"]]
    out = np.full(len(E), np.nan)
    neligible = np.zeros(len(E), int)
    for k, r in enumerate(E.itertuples()):
        L = (r.exit - r.entry).days
        q0 = r.entry.to_period("Q").start_time.tz_localize("UTC")
        q1 = r.entry.to_period("Q").end_time.tz_localize("UTC").normalize()
        j = px.col[r.perp]
        cand = []
        for d in pd.date_range(q0, q1, freq="D"):
            e2 = d + pd.Timedelta(days=L)
            if e2 >= lib.CUT or d not in px.pos or not np.isfinite(px.Ov[px.pos[d], j]):
                continue
            if any(not (e2 < z0 or d > z1) for z0, z1 in zones.get(r.perp, [])):
                continue                                           # window touches a cliff zone of this coin
            cand.append(px.pos[d])
        neligible[k] = len(cand)
        if len(cand) < 5:
            continue
        rng = np.random.default_rng(1000 + k)
        draws = rng.choice(cand, size=DRAWS, replace=True)
        vals = [px.short_net(np.array([j]), i0, i0 + L)[0] for i0 in np.unique(draws)]
        m = dict(zip(np.unique(draws), vals))
        out[k] = float(np.mean([m[i] for i in draws]))
    return out, neligible


def control_b(E, px: Px) -> np.ndarray:
    alts = np.array([j for s, j in px.col.items() if s not in ("BTCUSDT", "ETHUSDT")])
    cache, out = {}, np.full(len(E), np.nan)
    for k, r in enumerate(E.itertuples()):
        i0, i1 = px.pos[r.entry], px.pos.get(r.exit, len(px.days))
        key = (i0, i1, r.perp)
        if key not in cache:
            j = alts[np.isfinite(px.Ov[i0, alts]) & (alts != px.col[r.perp])]
            cache[key] = float(np.mean(px.short_net(j, i0, i1)))
        out[k] = cache[key]
    return out


def summarize(c: pd.DataFrame) -> dict:
    res = {"events": len(c), "coins": int(c.perp.nunique()), "weeks": int(c.week.nunique())}
    for name, col in (("net", "net"), ("exc_a", "exc_a"), ("exc_b", "exc_b")):
        v = c[col].dropna()
        g = c.loc[v.index, "week"].to_numpy()
        lo, hi = lib.cluster_boot(v.to_numpy(), g)
        res[name] = {"n": len(v), "mean": float(v.mean()), "median": float(v.median()), "pos": float((v > 0).mean()),
                     "ci": [lo, hi],
                     "by_year": {int(y): [int(len(s)), float(s.mean())] for y, s in v.groupby(c.loc[v.index, "year"])}}
    ya = sum(1 for y in YEARS if res["exc_a"]["by_year"].get(y, [0, -1])[1] > 0)
    yb = sum(1 for y in YEARS if res["exc_b"]["by_year"].get(y, [0, -1])[1] > 0)
    res["years_pos_a"], res["years_pos_b"] = ya, yb
    res["pass"] = bool(res["exc_a"]["ci"][0] > 0 and res["exc_b"]["ci"][0] > 0 and ya >= 3 and yb >= 3)
    for lab, m in (("insider", c.ins), ("other", ~c.ins)):
        s = c[m]
        res[lab] = {"n": int(len(s)), "coins": int(s.perp.nunique()), "net": float(s.net.mean()) if len(s) else None,
                    "exc_a": float(s.exc_a.mean()) if len(s) else None, "exc_b": float(s.exc_b.mean()) if len(s) else None,
                    "ci_exc_a": list(lib.cluster_boot(s.exc_a.dropna().to_numpy(), s.loc[s.exc_a.notna(), "week"].to_numpy())),
                    "ci_exc_b": list(lib.cluster_boot(s.exc_b.dropna().to_numpy(), s.loc[s.exc_b.notna(), "week"].to_numpy()))}
    return res


def best_of_8(cells: dict, n: int = 4000, seed: int = 11) -> dict:
    """Null: each cell's excess demeaned, entry weeks resampled jointly across cells (cells share events). Returns the
    95th percentile of the best cell's min(mean exc_a, mean exc_b) and the share of draws where at least one cell has
    t >= 1.96 on both controls (cluster-robust t by entry week)."""
    weeks = sorted(set().union(*[set(c.week) for c in cells.values()]))
    wi = {w: i for i, w in enumerate(weeks)}
    rng = np.random.default_rng(seed)
    K = rng.integers(0, len(weeks), size=(n, len(weeks)))
    mins, tmins = [], []
    for c in cells.values():
        st = {}
        for col in ("exc_a", "exc_b"):
            v = c[[col, "week"]].dropna()
            x = v[col].to_numpy() - v[col].mean()
            g = np.array([wi[w] for w in v.week])
            S = np.bincount(g, weights=x, minlength=len(weeks))
            N = np.bincount(g, minlength=len(weeks)).astype(float)
            s, cnt = S[K], N[K]
            tot = cnt.sum(1)
            m = s.sum(1) / tot
            se = np.sqrt(((s - cnt * m[:, None]) ** 2).sum(1)) / tot
            st[col] = (m, m / se)
        mins.append(np.minimum(st["exc_a"][0], st["exc_b"][0]))
        tmins.append(np.minimum(st["exc_a"][1], st["exc_b"][1]))
    mx, tmx = np.max(mins, axis=0), np.max(tmins, axis=0)
    return {"p95_best_min_mean_excess": float(np.percentile(mx, 95)), "p50_best_min_mean_excess": float(np.median(mx)),
            "share_draws_any_cell_t196_both": float((tmx >= 1.96).mean())}


def main() -> None:
    E, O, F, C, CD = load()
    px = Px(O, F, C)
    E["ctrl_a"], E["elig_a"] = control_a(E, px, CD)
    E["ctrl_b"] = control_b(E, px)
    E["exc_a"], E["exc_b"] = E.net - E.ctrl_a, E.net - E.ctrl_b
    E.to_parquet(lib.OUT / "events_with_controls.parquet")
    cells, res = {}, {}
    for x in (2.0, 5.0):
        for eo in (14, 7):
            for xo in (1, 14):
                name = f"X{x:g}_T-{eo}_T+{xo}"
                c = E[(E.X == x) & (E.entry_off == eo) & (E.exit_off == xo)].copy()
                cells[name] = c
                res[name] = summarize(c)
                res[name]["no_ctrl_a"] = int(c.ctrl_a.isna().sum())
    res["_best_of_8_null"] = best_of_8(cells)
    (lib.OUT / "root_test.json").write_text(json.dumps(res, indent=1, default=str))
    p = lambda v: f"{100 * v:+.2f}%"  # noqa: E731
    lines = ["cell | events coins weeks | net mean (median) pos [CI] | exc_a mean [CI] yrs+ | exc_b mean [CI] yrs+ | "
             "insider n net exc_a exc_b | other n net exc_a exc_b | no ctrl_a | PASS"]
    for k, r in res.items():
        if k.startswith("_"):
            continue
        n, a, b = r["net"], r["exc_a"], r["exc_b"]
        lines.append(
            f"{k} | {r['events']} {r['coins']} {r['weeks']} | {p(n['mean'])} ({p(n['median'])}) {100 * n['pos']:.0f}% "
            f"[{p(n['ci'][0])},{p(n['ci'][1])}] | {p(a['mean'])} [{p(a['ci'][0])},{p(a['ci'][1])}] {r['years_pos_a']}/4 | "
            f"{p(b['mean'])} [{p(b['ci'][0])},{p(b['ci'][1])}] {r['years_pos_b']}/4 | "
            f"{r['insider']['n']} {p(r['insider']['net'])} {p(r['insider']['exc_a'])} {p(r['insider']['exc_b'])} | "
            f"{r['other']['n']} {p(r['other']['net'])} {p(r['other']['exc_a'])} {p(r['other']['exc_b'])} | "
            f"{r['no_ctrl_a']} | {'PASS' if r['pass'] else 'fail'}")
        lines.append("   by year net/exc_a/exc_b: " + "; ".join(
            f"{y}: n={n['by_year'].get(y, [0, 0])[0]} {p(n['by_year'].get(y, [0, 0])[1])}/"
            f"{p(a['by_year'].get(y, [0, 0])[1])}/{p(b['by_year'].get(y, [0, 0])[1])}" for y in (2020,) + YEARS))
    lines.append("best-of-8 under the null: " + json.dumps({k: round(v, 4) for k, v in res["_best_of_8_null"].items()}))
    (lib.OUT / "root_test.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
