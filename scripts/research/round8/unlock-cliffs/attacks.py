"""Step 6: attacks on the root test (same 8 cells, subsets and sensitivities only; none is a new try).

 A1 loss capped at -100% (a 1x short is liquidated before it loses more than its margin), controls capped the same way
 A2 leave one coin out / leave one month (of T) out: range of the mean net and mean excesses
 A3 month-start clustering: share of T on day 1, and the cells without day-1 cliffs
 A4 young coins: only coins listed on Binance >= 180 days at T; and size measured against max supply (>= 1%)
 A5 Listing Decay overlap: drop events with coin age < 60 days at T (age from the first Binance spot or perp bar)
 A6 point-in-time subset: only events whose DefiLlama adapter was committed before the entry (pit_git.csv)
 A7 monthly series: drop events with another >= X cliff 31-45 days before T
 A8 control (a) widened to +-180 days around the entry (instead of the quarter) to see the events it could not cover

  .venv/bin/python -I scripts/research/round8/unlock-cliffs/attacks.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import root_test as rt  # noqa: E402

CELLS = [(x, eo, xo) for x in (2.0, 5.0) for eo in (14, 7) for xo in (1, 14)]


def line(tag: str, c: pd.DataFrame) -> str:
    out = [tag, f"n={len(c)} coins={c.perp.nunique()}"]
    ok = []
    for col in ("net", "exc_a", "exc_b"):
        v = c[[col, "week"]].dropna()
        lo, hi = lib.cluster_boot(v[col].to_numpy(), v.week.to_numpy()) if len(v) > 1 else (np.nan, np.nan)
        out.append(f"{col} {100 * v[col].mean():+.2f}% [{100 * lo:+.1f},{100 * hi:+.1f}] n={len(v)}")
        ok.append(lo > 0)
    out.append("both-CI>0" if ok[1] and ok[2] else "-")
    return " | ".join(out)


def cell(E, x, eo, xo):
    return E[(E.X == x) & (E.entry_off == eo) & (E.exit_off == xo)]


def control_a_wide(E, px, CD, half=180):
    zones = {p: [(t - pd.Timedelta("30D"), t + pd.Timedelta("14D")) for t in g["T"]] for p, g in CD[CD["pct"] >= 2].groupby("perp")}
    out = np.full(len(E), np.nan)
    for k, r in enumerate(E.itertuples()):
        L, j = (r.exit - r.entry).days, px.col[r.perp]
        cand = []
        for d in pd.date_range(r.entry - pd.Timedelta(days=half), r.entry + pd.Timedelta(days=half), freq="D"):
            e2 = d + pd.Timedelta(days=L)
            if e2 >= lib.CUT or d not in px.pos or not np.isfinite(px.Ov[px.pos[d], j]):
                continue
            if any(not (e2 < z0 or d > z1) for z0, z1 in zones.get(r.perp, [])):
                continue
            cand.append(px.pos[d])
        if len(cand) >= 5:
            draws = np.random.default_rng(2000 + k).choice(cand, size=rt.DRAWS, replace=True)
            u = np.unique(draws)
            m = dict(zip(u, [px.short_net(np.array([j]), i0, i0 + L)[0] for i0 in u]))
            out[k] = float(np.mean([m[i] for i in draws]))
    return out


def main() -> None:
    E0, O, F, C, CD = rt.load()
    E = pd.read_parquet(lib.OUT / "events_with_controls.parquet")
    px = rt.Px(O, F, C)
    L = []

    # A1 cap at -100 %
    orig = rt.Px.short_net
    rt.Px.short_net = lambda self, j, i0, i1: np.maximum(orig(self, j, i0, i1), -1.0)
    Ecap = E.copy()
    Ecap["net"] = Ecap["net"].clip(lower=-1.0)
    Ecap["ctrl_a"] = rt.control_a(Ecap, px, CD)[0]
    Ecap["ctrl_b"] = rt.control_b(Ecap, px)
    rt.Px.short_net = orig
    Ecap["exc_a"], Ecap["exc_b"] = Ecap.net - Ecap.ctrl_a, Ecap.net - Ecap.ctrl_b
    L.append(f"A1 loss cap -100%: events capped {int((E.net < -1).sum())} rows ({E[E.net < -1].drop_duplicates(['perp', 'T']).shape[0]} coin-days)")
    L += [line(f"  X{x:g} T-{eo}->T+{xo}", cell(Ecap, x, eo, xo)) for x, eo, xo in CELLS]

    # A2 leave one coin / month out (on the uncapped spec)
    L.append("A2 leave-one-out ranges of the mean (net / exc_a / exc_b), and the coin or month whose removal raises exc_b most:")
    E["month"] = E["T"].dt.strftime("%Y-%m")
    for x, eo, xo in CELLS:
        c = cell(E, x, eo, xo)
        s = []
        for key in ("perp", "month"):
            vals = {g: (c[c[key] != g].net.mean(), c[c[key] != g].exc_a.mean(), c[c[key] != g].exc_b.mean()) for g in c[key].unique()}
            arr = np.array(list(vals.values()))
            best = max(vals, key=lambda g: vals[g][2])
            s.append(f"{key}: net [{100 * arr[:, 0].min():+.1f},{100 * arr[:, 0].max():+.1f}] exc_a [{100 * np.nanmin(arr[:, 1]):+.1f},{100 * np.nanmax(arr[:, 1]):+.1f}] "
                     f"exc_b [{100 * arr[:, 2].min():+.1f},{100 * arr[:, 2].max():+.1f}] top {best}")
        L.append(f"  X{x:g} T-{eo}->T+{xo}: " + " ; ".join(s))

    # A3 month starts
    u = E.drop_duplicates(["perp", "T"])
    top = u.groupby(u["T"].dt.strftime("%Y-%m-%d")).size().sort_values(ascending=False).head(5)
    L.append(f"A3 unique cliff days on day 1 of a month: {int((u['T'].dt.day == 1).sum())} of {len(u)}; days 1-3: "
             f"{int((u['T'].dt.day <= 3).sum())}; busiest dates {dict(top)}")
    L += [line(f"  no day-1 X{x:g} T-{eo}->T+{xo}", cell(E[E["T"].dt.day != 1], x, eo, xo)) for x, eo, xo in CELLS]

    # A4 young coins and size vs max supply
    spot_first = {}
    for p in E.perp.unique():
        d = lib._read(lib.BV / "spot_1d" / f"{p}.parquet", "time")
        spot_first[p] = d.index[0] if d is not None else pd.NaT
    E["listed"] = [min(pf, spot_first[p]) if pd.notna(spot_first[p]) else pf for p, pf in zip(E.perp, E.perp_first)]
    E["age_list"] = (E["T"] - E["listed"]).dt.days
    L.append(f"A4 events (unique coin-days) with Binance age < 180 d at T: {int((E.drop_duplicates(['perp', 'T']).age_list < 180).sum())} "
             f"of {E.drop_duplicates(['perp', 'T']).shape[0]}; with cliff >= 1% of max supply: "
             f"{int((E.drop_duplicates(['perp', 'T']).pct_max >= 1).sum())}")
    L += [line(f"  age>=180d X{x:g} T-{eo}->T+{xo}", cell(E[E.age_list >= 180], x, eo, xo)) for x, eo, xo in CELLS]
    L += [line(f"  >=1% of max supply X{x:g} T-{eo}->T+{xo}", cell(E[E.pct_max >= 1], x, eo, xo)) for x, eo, xo in CELLS]

    # A5 Listing Decay overlap
    L.append(f"A5 unique coin-days with age < 60 d at T: {int((E.drop_duplicates(['perp', 'T']).age_list < 60).sum())}")
    L += [line(f"  age>=60d X{x:g} T-{eo}->T+{xo}", cell(E[E.age_list >= 60], x, eo, xo)) for x, eo, xo in CELLS]

    # A6 point-in-time subset
    P = pd.read_csv(lib.OUT / "pit_git.csv", parse_dates=["T"])
    known = {(s, t) for s, t, k in zip(P.slug, P["T"], P.known_before_entry) if k}
    E["known"] = [(s, t) in known for s, t in zip(E.slug, E["T"])]
    L.append(f"A6 events whose adapter existed before the T-14 entry (unique): {len(known)}")
    L += [line(f"  known X{x:g} T-{eo}->T+{xo}", cell(E[E.known], x, eo, xo)) for x, eo, xo in CELLS]

    # A7 monthly series
    cdd = {p: g for p, g in CD.groupby("perp")}
    def series(r):
        g = cdd[r.perp]
        prior = g[(g["T"] < r.T - pd.Timedelta("30D")) & (g["T"] >= r.T - pd.Timedelta("45D")) & (g.pct >= r.X)]
        return len(prior) > 0
    E["series"] = [series(r) for r in E.itertuples()]
    L.append(f"A7 events with another >= X cliff 31-45 d before T: {int(E.drop_duplicates(['perp', 'T', 'X']).series.sum())} of "
             f"{E.drop_duplicates(['perp', 'T', 'X']).shape[0]} (coin-day x X)")
    L += [line(f"  no series X{x:g} T-{eo}->T+{xo}", cell(E[~E.series], x, eo, xo)) for x, eo, xo in CELLS]

    # A8 wide control (a)
    Ew = E.copy()
    Ew["ctrl_a"] = control_a_wide(Ew, px, CD)
    Ew["exc_a"] = Ew.net - Ew.ctrl_a
    L.append(f"A8 control (a) over +-180 d: events without a control {int(Ew.ctrl_a.isna().sum())} of {len(Ew)} "
             f"(quarter version: {int(E.ctrl_a.isna().sum())})")
    L += [line(f"  wide-a X{x:g} T-{eo}->T+{xo}", cell(Ew, x, eo, xo)) for x, eo, xo in CELLS]

    (lib.OUT / "attacks.txt").write_text("\n".join(L) + "\n")
    print(f"{sum('both-CI>0' in s for s in L)} attack lines with both excess intervals above zero; written {lib.OUT / 'attacks.txt'}")


if __name__ == "__main__":
    main()
