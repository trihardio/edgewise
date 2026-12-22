"""Part A of PREREG.md: volatility inputs for the range bands, design data only. Writes ranges.csv and cache/scale_*.parquet."""
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research")]
from crypto_hourly_study import fit_scale  # noqa: E402
from edgewise.brief import conformal as cf  # noqa: E402

UTC = "UTC"
SEAL = {"crypto": pd.Timestamp("2024-01-01", tz=UTC), "ihsg": pd.Timestamp("2020-01-01")}
R12 = ROOT / "data/results/research/brief_r12"
K = 4 * np.log(2)
lg = lambda v, n, e: 0.5 * np.log(v.rolling(n).mean() + e)  # noqa: E731


def bars(sym, seal=SEAL["crypto"]):
    b = pd.read_parquet(ROOT / f"data/cache/binance_vision/perp_1h/{sym}.parquet", columns=["open", "high", "low", "close"],
                        filters=[("time", "<", seal)])
    return b.asfreq("h")


def parts(b):
    r, hl, co = np.log(b["close"]).diff(), np.log(b["high"] / b["low"]), np.log(b["close"] / b["open"])
    return pd.DataFrame({"rv": r**2, "pk": hl**2 / K, "gk": .5 * hl**2 - (2 * np.log(2) - 1) * co**2, "dn": r.clip(upper=0) ** 2})


def dvol(seal=SEAL["crypto"]):
    return pd.read_parquet(R12 / "dvol_1h.parquet")["dvol"].loc[lambda s: s.index < seal]


def clock(nxt, hourly):
    x = {f"d{k}": (nxt.day_of_week == k).astype(float) for k in range(1, 7)}
    return x | ({f"h{k}": (nxt.hour == k).astype(float) for k in range(1, 24)} if hourly else {})


def crypto_x(b, hourly, dv):
    """{candidate: (features or None, ready-made scale or None)} on rows known at the row's close."""
    p = parts(b)
    if hourly:
        w, e, step, base, alt = (1, 6, 24, 168), 1e-8, "h", "pk", "rv"
        ew, sh = p["pk"].ewm(halflife=24).mean(), (24, 168)
    else:
        d = p.resample("D").sum(min_count=24)
        p, w, e, step, base, alt = d, (1, 7, 30), 1e-10, "D", "rv", "pk"
        ew, sh = p["rv"].ewm(alpha=.06).mean(), (1, 7)
        dv = dv.resample("D").last()
    c = clock(p.index + pd.Timedelta(1, step), hourly)
    har = lambda k: pd.DataFrame({f"v{n}": lg(p[k], n, e) for n in w} | c, index=p.index)  # noqa: E731
    x0 = har(base)
    semi = pd.DataFrame({f"s{n}": p["dn"].rolling(n).sum() / p["rv"].rolling(n).sum() for n in sh})
    return {"C0": x0, "C2": har(alt), "C3": har("gk"), "C4": x0.assign(dv=np.log(dv.reindex(x0.index))), "C5": x0.join(semi)}, np.sqrt(ew)


def scale_walk(x, size, step, start, end, h=1):
    """Walk-forward scale: refit each quarter on rows whose outcome closed before it."""
    ok = np.isfinite(size.to_numpy()) & np.isfinite(x.to_numpy(float)).all(1)
    out, xa, ya, t = pd.Series(np.nan, x.index), x.to_numpy(float), size.to_numpy(float), x.index
    past = out.copy()  # this fold's scale on its own training rows is needed for the quantiles, so keep folds
    folds = []
    for lo, hi in pairwise([*pd.date_range(start, end, freq="QS", inclusive="left"), end]):
        tr, te = ok & np.asarray(t + (h + 1) * step <= lo), np.isfinite(xa).all(1) & np.asarray((t + step >= lo) & (t + step < hi))
        if tr.sum() < 200:
            continue
        mu, sd = xa[tr].mean(0), xa[tr].std(0)
        sd[~(sd > 0)] = 1.0
        wt = fit_scale((xa[tr] - mu) / sd, ya[tr])
        s = pd.Series(np.exp(np.c_[(xa - mu) / sd, np.ones(len(xa))] @ wt), t)
        out[te] = s[te]
        folds.append((lo, tr, te, s))
    return out, folds


def fixed_folds(s, y, step, start, end, h=1):
    t, ok = s.index, np.isfinite(s.to_numpy()) & np.isfinite(y.to_numpy())
    return [(lo, ok & np.asarray(t + (h + 1) * step <= lo), np.isfinite(s.to_numpy()) & np.asarray((t + step >= lo) & (t + step < hi)), s)
            for lo, hi in pairwise([*pd.date_range(start, end, freq="QS", inclusive="left"), end])]


def band(folds, y):
    rows = []
    for lo, tr, te, s in folds:
        rec = tr & np.asarray(s.index >= lo - pd.Timedelta(days=366))
        q = np.nanquantile(y[rec] / s[rec], [.1, .9])
        rows.append(pd.DataFrame({"lo": s[te] * q[0], "hi": s[te] * q[1], "y": y[te]}))
    return pd.concat(rows)


def conform(g, eta, h, ylo="y", yhi="y"):
    t = np.arange(len(g), dtype=float)
    q, _ = cf.track(t, np.where(g[ylo].notna(), t + h, np.inf), cf.scores(g["lo"], g["hi"], g[ylo], g[yhi]), .8, "qt", eta)
    lo, hi = cf.adjust(g["lo"], g["hi"], q)
    yl, yh = g[ylo].to_numpy(), g[yhi].to_numpy()
    pin = sum(np.maximum(a * (v - b), (a - 1) * (v - b)) for a, b, v in ((.1, lo, yl), (.9, hi, yh)))
    return pd.DataFrame({"is": hi - lo + 10 * (np.maximum(lo - yl, 0) + np.maximum(yh - hi, 0)), "in": (yl >= lo) & (yh <= hi),
                         "pin": pin, "w": hi - lo, "raw_in": (yl >= g["lo"]) & (yh <= g["hi"])}, g.index)


def boot_p(d, block, n=4000):
    """One-sided p that the mean gain is not above 0 (circular blocks), and the long-run sd."""
    d = np.asarray(d, float)
    m, rng = len(d), np.random.default_rng(18)
    cs = np.r_[0, np.cumsum(np.r_[d, d[:block]])]
    st = rng.integers(0, m, (n, max(1, m // block)))
    b = (cs[st + block] - cs[st]).mean(1) / block
    return float((b - b.mean() >= d.mean()).mean()), float(b.std() * np.sqrt(m // block * block))


def compare(target, bands, eta, h, per_day, ylo="y", yhi="y"):
    res = {k: conform(g.dropna(subset=["lo", ylo]), eta, h, ylo, yhi) for k, g in bands.items()}
    rows = []
    for k, r in res.items():
        j = r.join(res["C0"], rsuffix="0", how="inner")
        d = j["is0"] - j["is"]
        odd = np.asarray(j.index.quarter % 2 == 1)
        rel = lambda m: d[m].mean() / j["is0"][m].mean() * 100  # noqa: E731,B023
        p, sd = boot_p(d, 20 * per_day) if k != "C0" else (np.nan, np.nan)
        rows.append({"target": target, "cand": k, "n": len(j), "IS_%": j["is"].mean() * 100, "gain_odd_%": rel(odd), "gain_even_%": rel(~odd),
                     "gain_%": rel(np.ones(len(j), bool)), "pinball_gain_%": (1 - j["pin"].mean() / j["pin0"].mean()) * 100, "p": p,
                     "cover_%": j["in"].mean() * 100, "cover_raw_%": j["raw_in"].mean() * 100, "width_vs_C0": j["w"].mean() / j["w0"].mean(),
                     "days_for_80%_power": (2.486 * sd / d.mean()) ** 2 / per_day if k != "C0" and d.mean() > 0 else np.nan,
                     "by_year": " ".join(f"{y}:{rel(np.asarray(j.index.year == y)):+.1f}" for y in sorted(set(j.index.year)))})
    t = pd.DataFrame(rows)
    t["wins"] = (t["gain_odd_%"] >= 2) & (t["gain_even_%"] > 0) & (t.p < .05 / 6) & ((t["cover_%"] - 80).abs() <= 2)
    return t


def crypto(sym, targets, hourly, dv):
    b, step = bars(sym), pd.Timedelta(1, "h" if hourly else "D")
    start, end = pd.Timestamp("2021-01-01", tz=UTC), SEAL["crypto"]
    xs, ew = crypto_x(b, hourly, dv)
    d = b if hourly else b.resample("D").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    lc = np.log(d["close"])
    out = []
    for name in targets:
        h = int(name[5:]) if hourly else 1
        y = {"high": np.log(d["high"]).shift(-1) - lc, "low": np.log(d["low"]).shift(-1) - lc}.get(name, lc.shift(-h) - lc)
        F = {k: scale_walk(x, y.abs(), step, start if k != "C4" else pd.Timestamp("2022-01-01", tz=UTC), end, h)[1] for k, x in xs.items()}
        F["C1"] = fixed_folds(ew, y, step, start, end, h)
        six = [(a[0], a[1] & b_[1] & c[1] & e[1], a[2], np.exp(sum(np.log(z[3]) for z in (a, b_, c, e)) / 4)) for a, b_, c, e in zip(F["C0"], F["C1"], F["C2"], F["C3"], strict=True)]
        F["C6"] = six
        t = compare(f"{sym[:3]} {'1h ' if hourly else '1d '}{name}", {k: band(F[k], y) for k in ("C0", "C1", "C2", "C3", "C4", "C5", "C6")}, .03 if hourly else .1, h, 24 if hourly else 1)
        out.append(t)
        if not hourly and name == "close":
            pd.DataFrame({k: pd.concat([s[te] for _, _, te, s in f]) for k, f in F.items()}).to_parquet(HERE / f"cache/scale_{sym[:3]}.parquet")
    return out


def ihsg_x(px, vix):
    """Rows = sessions; scale inputs known at that session's close."""
    pk = np.log(px["high"] / px["low"]) ** 2 / K
    pk = pk.clip(lower=1e-8)
    x2 = pd.DataFrame({f"v{n}": lg(pk, n, 1e-10) for n in (1, 5, 22)} | {f"d{k}": (px.index.day_of_week == k).astype(float) for k in range(1, 5)}, index=px.index)
    r = np.log(px["close"]).diff()
    v = vix.dropna()
    known = v.reindex(v.index.union(px.index)).ffill().shift(1).reindex(px.index)  # a US close dated before the session
    return {"C2": x2, "C3": x2.assign(vix=np.log(known)), "C5": x2.assign(sr=(r / r.rolling(22).std()).clip(-5, 5))}, np.sqrt(pk.ewm(alpha=.06).mean())


def ihsg(seal=SEAL["ihsg"], start="2010-01-01"):
    from edgewise.brief import build
    px = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet", columns=["^JKSE", "^JKSE:high", "^JKSE:low", "^VIX"],
                         filters=[("Date", "<", seal), ("Date", ">=", pd.Timestamp("1996-01-01"))])
    vix = px.pop("^VIX")
    px = px.dropna()
    px.columns = ["close", "high", "low"]
    xs, ew = ihsg_x(px, vix)
    ylo, yhi = px["low"].shift(-1) / px["close"] - 1, px["high"].shift(-1) / px["close"] - 1
    size = np.maximum(ylo.abs(), yhi.abs())
    S = {"C0": build._atr_pct(px), "C1": ew}
    for k, x in xs.items():
        S[k] = scale_walk(x, size, pd.Timedelta(days=1), pd.Timestamp("2001-01-01"), seal)[0]
    S["C6"] = np.exp(sum(np.log(S[k]) for k in ("C0", "C1", "C2", "C3")) / 4)
    B = {}
    for k, s in S.items():
        a, b = (ylo / s).shift(1).rolling(250, min_periods=125).quantile(.1), (yhi / s).shift(1).rolling(250, min_periods=125).quantile(.9)
        g = pd.DataFrame({"lo": a * s, "hi": b * s, "y_lo": ylo, "y_hi": yhi})
        B[k] = g[g.index >= start]
    pd.DataFrame(S).to_parquet(HERE / "cache/scale_IHSG.parquet")
    return B, px


if __name__ == "__main__":
    dv = dvol()
    T = crypto("BTCUSDT", ["close", "high", "low"], False, dv) + crypto("ETHUSDT", ["close"], False, dv) + crypto("BTCUSDT", ["close1", "close4"], True, dv)
    T.append(compare("IHSG 1d low+high", ihsg()[0], .1, 1, 1, "y_lo", "y_hi"))
    t = pd.concat(T)
    t.to_csv(HERE / "ranges.csv", index=False)
    print(t.drop(columns=["by_year", "IS_%"]).round(3).to_string(index=False))
