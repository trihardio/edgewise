"""F3 intraday cross-sectional dispersion, beta-hedged, 1h (PREREG.md V13-V16).

Decision at the close of hour h (bar start h, closed at h+1h): every input uses bars that closed by then; beta and
residual std are those available at h+1h. Trades: coin leg plus -side x beta BTC, sim.walk_hedged.

  .venv/bin/python scripts/research/round15/w2_alts_ltf/fam3.py V13,V14,V15,V16 r1_f3
"""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
import pandas as pd

import common as C
import sim
from run15 import dedup
from versions import V

G0 = pd.Timestamp("2020-08-01", tz="UTC")
K = 5


@lru_cache(None)
def grid() -> pd.DatetimeIndex:
    return pd.date_range(G0, C.LAST - pd.Timedelta("1h"), freq="1h").as_unit("ns")


def coin_arrays(sym: str, full: bool = True) -> dict | None:
    d = C.load1h(sym)
    if d is None or d.empty:
        return None
    G = grid()
    x = d.reindex(G)
    ok = x["close"].notna().to_numpy()
    c = x["close"].ffill()
    o, h, l = (x[k].fillna(c) for k in ("open", "high", "low"))
    hb = C.hourly_beta(d)
    dec = G + pd.Timedelta("1h")
    hb_ = C.asof(hb, dec)
    if not full:
        f32 = np.float32
        return {"sym": sym, "c": c.to_numpy().astype(f32), "ok": ok, "beta": hb_["beta"].to_numpy().astype(f32),
                "sres": hb_["sres"].to_numpy().astype(f32), "sd1h": hb_["sd1h"].to_numpy().astype(f32),
                "mem": C.member_mask(sym, G)}
    tick_df = pd.DataFrame({"close": c.bfill()}, index=G)
    return {"sym": sym, "o": o.to_numpy(), "h": h.to_numpy(), "l": l.to_numpy(), "c": c.to_numpy(), "ok": ok,
            "beta": hb_["beta"].to_numpy(), "sres": hb_["sres"].to_numpy(), "sd1h": hb_["sd1h"].to_numpy(),
            "mem": C.member_mask(sym, G), "tick": C.tick_proxy(tick_df), "t": G.asi8}


def _lite(sym: str) -> dict | None:
    return coin_arrays(sym, full=False)


def last_funding(sym: str) -> np.ndarray:
    """Last settled funding rate at or before each decision time (h + 1h); NaN without a series."""
    fs = C.funding(sym)
    G = grid()
    if fs is None:
        return np.full(len(G), np.nan)
    ts, cum = fs
    rates = np.diff(cum)
    i = np.searchsorted(ts, (G + pd.Timedelta("1h")).asi8, side="right") - 1
    return np.where(i >= 0, rates[np.maximum(i, 0)], np.nan)


def panel() -> tuple[list[str], dict[str, np.ndarray]]:
    p = C.OUT / "f3_panel.npz"
    if p.exists():
        z = np.load(p, allow_pickle=True)
        return list(z["syms"]), {k: z[k] for k in z.files if k != "syms"}
    syms = C.universe()
    with Pool(6) as pool:
        arrs = [a for a in pool.map(_lite, syms, chunksize=4) if a is not None]
    syms = [a["sym"] for a in arrs]
    lc = np.log(np.vstack([a["c"] for a in arrs]).astype(np.float64))
    okm = np.vstack([a["ok"] for a in arrs])
    # all of the last 25 closes traded
    cnt = pd.DataFrame(okm.T.astype(np.int16)).rolling(25).sum().to_numpy().T
    r4 = lc - np.roll(lc, 4, axis=1)
    r24 = lc - np.roll(lc, 24, axis=1)
    r4[:, :24], r24[:, :24] = np.nan, np.nan
    beta = np.vstack([a["beta"] for a in arrs])
    sres = np.vstack([a["sres"] for a in arrs])
    sd1h = np.vstack([a["sd1h"] for a in arrs])
    mem = np.vstack([a["mem"] for a in arrs])
    fund = np.vstack([last_funding(s) for s in syms])
    elig = mem & (cnt >= 25) & np.isfinite(beta) & np.isfinite(sres) & np.isfinite(r24) & (grid() >= C.START)
    out = {"r4": r4.astype(np.float32), "r24": r24.astype(np.float32), "beta": beta.astype(np.float32),
           "sres": sres.astype(np.float32), "sd1h": sd1h.astype(np.float32), "elig": elig, "fund": fund.astype(np.float32)}
    np.savez(p, syms=np.array(syms, dtype=object), **out)
    return syms, out


def decisions(P: dict, rank: str) -> list[tuple[int, int, int]]:
    """(coin row, hour index, side) for every active hour: top K long and bottom K short by the version's score."""
    btc = C.btc1h().reindex(grid())
    rb24 = np.log(btc["close"]).diff(24).to_numpy()
    el = P["elig"]
    r4 = np.where(el, P["r4"], np.nan)
    n_el = el.sum(0)
    with np.errstate(all="ignore"):
        D = np.nanstd(r4, axis=0)
    D[n_el < 20] = np.nan
    p80 = pd.Series(D).shift(1).rolling(720, min_periods=500).quantile(0.8).to_numpy()
    active = np.flatnonzero(D >= p80)
    res = P["r24"] - P["beta"] * rb24[None, :]
    out = []
    for h in active:
        m = el[:, h]
        rows = np.flatnonzero(m)
        sc = res[rows, h].astype(float)
        if rank == "rev":
            sc = -sc
        elif rank == "fund":
            f = P["fund"][rows, h].astype(float)
            zr = (sc - np.nanmean(sc)) / np.nanstd(sc)
            ff = np.where(np.isfinite(f), f, np.nanmean(f) if np.isfinite(f).any() else 0.0)
            sdf = np.std(ff)
            zf = (ff - ff.mean()) / sdf if sdf > 0 else np.zeros(len(ff))
            sc = zr - zf
        ok = np.isfinite(sc)
        rows, sc = rows[ok], sc[ok]
        if len(rows) < 2 * K:
            continue
        o = np.argsort(sc)
        out += [(int(r), int(h), 1) for r in rows[o[-K:]]] + [(int(r), int(h), -1) for r in rows[o[:K]]]
    return out


def sim_coin(args: tuple) -> pd.DataFrame | None:
    sym, items, vids, P_row = args
    a = coin_arrays(sym)
    if a is None:
        return None
    btc = C.btc1h().reindex(grid())
    bb = {"o": btc["open"].to_numpy(), "c": btc["close"].to_numpy()}
    rk = json.loads((C.BV / "perp_members_100.json").read_text())
    G = grid()
    rows = []
    for vid in vids:
        ver = V[vid]
        it = items.get(vid)
        if not it:
            continue
        hh = np.array([h for h, _ in it])
        side = np.array([s for _, s in it], float)
        beta = P_row["beta"][hh].astype(float)
        unit = 2 * P_row["sres"][hh].astype(float) * np.sqrt(ver["H"])
        lim = 0.5 * P_row["sd1h"][hh].astype(float) * a["c"][hh]
        times = G[hh]
        lab = C.labels_at(times)
        from run15 import gate_mask
        rkk = np.array([{s: i + 1 for i, s in enumerate(rk.get(m, []))}.get(sym, 999) for m in times.strftime("%Y-%m")])
        g = gate_mask(ver, lab, rkk, side)
        hh, side, beta, unit, lim, times, rkk, lab = hh[g], side[g], beta[g], unit[g], lim[g], times[g], rkk[g], lab[g]
        if not len(hh):
            continue
        kw = dict(etype=ver["etype"], H=ver["H"], lim_off=lim)
        r1 = sim.walk_hedged(a, bb, sym, hh, side, beta, unit, **kw)
        r2 = sim.walk_hedged(a, bb, sym, hh, side, beta, unit, cost_mult=2.0, **kw)
        keep = dedup(hh, r1["ok"], r1["filled"], r1["x"], 1 if ver["etype"] == "E2" else 0, ver["etype"])
        k = keep
        rows.append(pd.DataFrame({
            "ver": vid, "sym": sym, "time": times[k], "side": side[k], "filled": r1["filled"][k],
            "R1": r1["R"][k], "R2": r2["R"][k], "net1": r1["net_pct"][k], "net2": r2["net_pct"][k],
            "d_pct": unit[k], "reason": np.where(r1["x"][k] < np.minimum(r1["f"][k] + ver["H"], len(G) - 1), 1, 4),
            "x_time": G[np.maximum(r1["x"][k], 0)], "flat_funding": r1["flat_funding"][k], "rank": rkk[k],
            "shared": lab["shared"].to_numpy()[k], "fast": lab["fast"].to_numpy()[k], "vol": lab["vol"].to_numpy()[k],
            "bar": hh[k], "beta": beta[k]}))
    return pd.concat(rows) if rows else None


def run(vids: list[str], name: str) -> pd.DataFrame:
    syms, P = panel()
    items: dict[str, dict[str, list]] = {s: {} for s in syms}
    for vid in vids:
        for r, h, s in decisions(P, V[vid]["rank"]):
            items[syms[r]].setdefault(vid, []).append((h, s))
    args = [(s, items[s], vids, {k: P[k][i] for k in ("beta", "sres", "sd1h")}) for i, s in enumerate(syms) if items[s]]
    with Pool(6) as pool:
        parts = [p for p in pool.imap_unordered(sim_coin, args, chunksize=2) if p is not None]
    out = pd.concat(parts, ignore_index=True)
    out["split"] = np.where(out["time"] < C.DESIGN_END, "design", "validation")
    out.to_parquet(C.OUT / f"{name}.parquet")
    return out


if __name__ == "__main__":
    o = run(sys.argv[1].split(","), sys.argv[2])
    print(o.groupby(["ver", "split"]).size().unstack().to_string())
