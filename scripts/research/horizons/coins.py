"""One coin: ranges and directions over six spans. `python coins.py build|design|young|test|fit`. Rules: PREREG.md, amendment C1."""
import json
import sys
import time
from multiprocessing import Pool

import common as c
import numpy as np
import pandas as pd
from common import hz

from lemma.research import coin_horizons as ch

OUT = c.ROOT / "data/results/research/horizons"
BV = c.ROOT / "data/cache/binance_vision"
PANEL, STORE = OUT / "coins_panel.parquet", OUT / "coins_choice.json"
SPANS, STEP, LOOK, YOUNG = hz.SPANS_CRYPTO, 5, ch.LOOK, ch.YOUNG
D_END, T_FROM = "2022-06-30", "2022-07-01"
ONLY = 1e9  # k for "family only"
MIXES = [*c.MIXES, (0, 0, "none")]
S1 = ["r1m", "r3m", "r12m", "d200", "vol"]
S0 = [*S1, "slope", "vix"]
S6 = ["rel1m", "rel3m", "rel12m", "dayvol", "age", "size"]
S2 = [*S1, "btc_r1m", "btc_r3m", "btc_d200", "btc_vol"]
S3 = [*S2, *S6]
S4 = [*S3, "fund7", "prem7"]
SETS = {"S0": S0, "S1": S1, "S2": S2, "S3": S3, "S4": S4, "S5": [*S4, "breadth", "rank1m", "rank3m"], "S6": S6,
        "S7": [*S0, *S3[5:]]}
PLAIN = ("1y", "3y")  # under 3 separate design periods: volatility alone (amendment C2)
N01 = np.array([-1.2816, -0.6745, 0.0, 0.6745, 1.2816])
SCHEMES = ("one", "age", "dayvol", "size")
SIGS = list(dict.fromkeys(s for v in SETS.values() for s in v))


# ── data ────────────────────────────────────────────────────────────────────────────────────────────
def bars(sym):
    """[(key, daily frame with x and value)]: one per life of the pair; a gap of over 3 days ends a life."""
    d = pd.read_parquet(BV / f"spot_1d/{sym}.parquet", columns=["close", "volume"])
    d.index = d.index.tz_localize(None).normalize()
    life = (pd.Series(d.index, d.index).diff().dt.days > 3).cumsum()
    out = []
    for i, g in d.groupby(life):
        g = g.asfreq("D")
        g["close"], g["volume"] = g["close"].ffill(), g["volume"].fillna(0)
        out.append((sym if i == 0 else f"{sym}#{i + 1}", pd.DataFrame({"x": np.log(g["close"]), "value": g["close"] * g["volume"]})))
    return out


def carry(sym, idx):
    """funding(7) and basis(7) of the strategy language, from the archive, at each bar's close."""
    close, out = idx + pd.Timedelta(days=1), []
    for kind in ("funding", "premium_1h"):
        f = BV / kind / f"{sym}.parquet"
        if not f.exists():
            out.append(None)
            continue
        d = pd.read_parquet(f)
        if kind == "funding":
            s, side, t = d["rate"], "left", d.index
        else:
            d = d[d["p_high"] != d["p_low"]]
            s, side, t = d["p_close"], "right", d.index + pd.Timedelta(hours=1)
        t = t.tz_localize(None).to_numpy()
        cum = np.r_[0.0, s.to_numpy().cumsum()]
        hi, lo = (np.searchsorted(t, (close - pd.Timedelta(days=n)).to_numpy(), side=side) for n in (0, 7))
        with np.errstate(invalid="ignore", divide="ignore"):
            v = 100 * (cum[hi] - cum[lo]) / (21 if kind == "funding" else np.where(hi > lo, hi - lo, np.nan))
        out.append(pd.Series(v, idx).where((close - pd.Timedelta(days=7) >= t[0]) & (hi > lo)) if len(t) else None)
    return out


def macro():
    from lemma.brief import week
    px = week.finished(pd.read_parquet(week.PRICES), week._fetched())
    return px["US10Y"] - px["US3M"], np.log(px["VIX"])


def btc_signals(b):
    """Bitcoin's own state, from at most LOOK of its log closes."""
    return hz.signals(b, hz.parts(b), crypto=True)[["r1m", "r3m", "d200", "vol"]].add_prefix("btc_")


def extra_signals(x, p, value, b, b_value, funding=None, premium=None):
    """Signals against Bitcoin, each known at that close. `x`, `b`: log closes; `value`: close x volume."""
    day = np.sqrt(p["slow"])
    b, b_value = b.reindex(x.index), b_value.reindex(x.index)
    f = {f"rel{n}": ((x.diff(d) - b.diff(d)) / (day * np.sqrt(d))).clip(-6, 6) for n, d in (("1m", 30), ("3m", 91), ("12m", 365))}
    f |= {"dayvol": np.log(day), "age": pd.Series(np.log(np.arange(1, len(x) + 1)), x.index),
          "size": np.log(value.rolling(30, 20).mean() / b_value.rolling(30, 20).mean())}
    for name, s in (("fund7", funding), ("prem7", premium)):
        f[name] = s.reindex(x.index) if s is not None else np.nan
    return pd.DataFrame(f, index=x.index)


def features(g, bt, fund, prem, slope, vix):
    x = g["x"]
    p = ch.parts(x)
    s = hz.signals(x, p, True, slope, vix).drop(columns="r5y")
    return p.join(s).join(extra_signals(x, p, g["value"], bt["x"], bt["value"], fund, prem))


def coin(sym):
    bt, end = bars("BTCUSDT")[0][1], pd.Timestamp("2026-11-27")
    slope, vix = macro()
    lists = {pd.Period(m, "M"): set(v) for m, v in json.loads((BV / "pit_top250.json").read_text()).items()}
    out = []
    for key, g in bars(sym):
        if len(g) < 21:
            continue
        fund, prem = carry(sym, g.index)
        pick = np.flatnonzero((g.index.to_numpy().astype("datetime64[D]").astype(int) % STEP == 0) & (np.arange(len(g)) >= 20))
        head = features(g.iloc[:LOOK], bt, fund, prem, slope, vix).iloc[pick[pick < LOOK]]
        late = [features(g.iloc[i - LOOK + 1:i + 1], bt, fund, prem, slope, vix).iloc[[-1]] for i in pick[pick >= LOOK]]
        f = pd.concat([head, *late]) if late else head
        if sym == "BTCUSDT":
            f = f.join(pd.concat([btc_signals(g["x"].iloc[max(0, i - LOOK + 1):i + 1]).iloc[[-1]] for i in pick]))
        x, dead = g["x"], g.index[-1] < end - pd.Timedelta(days=7)
        for n, h in SPANS.items():
            to = f.index + pd.Timedelta(days=h)
            y = x.reindex(to).to_numpy()
            gone = dead & (to > x.index[-1])
            y = np.where(gone, x.iloc[-1], y)
            f[f"y_{n}"] = np.where(to <= end, y - x.loc[f.index].to_numpy(), np.nan)
            f[f"b_{n}"] = bt["x"].reindex(to).to_numpy() - bt["x"].reindex(f.index).to_numpy()
            f[f"gone_{n}"] = gone
        f["bars"] = pick + 1
        f["member"] = [sym in lists.get(pd.Period(d, "M"), ()) for d in f.index]
        jump = x.diff().abs()
        out.append(f.assign(key=key, date=f.index, dead=dead, jump=float(jump.max())).reset_index(drop=True))
    return pd.concat(out, ignore_index=True) if out else None


def build():
    ever = {s for v in json.loads((BV / "pit_top250.json").read_text()).values() for s in v} | {"VENUSDT", "NBTUSDT", "RGTUSDT"}
    with Pool(3) as pool:
        got = [f for f in pool.map(coin, sorted(ever), chunksize=8) if f is not None]
    d = pd.concat(got, ignore_index=True)
    d = d.merge(d.loc[d["key"] == "BTCUSDT", ["date", *[s for s in SIGS if s.startswith("btc_")]]], on="date", how="left",
                suffixes=("_x", "")).drop(columns=[f"{s}_x" for s in SIGS if s.startswith("btc_")], errors="ignore")
    m = d[d["member"] & (d["bars"] >= 200)]
    d = d.merge((m["d200"] > 0).groupby(m["date"]).mean().rename("breadth").reset_index(), on="date", how="left")
    for n in ("1m", "3m"):
        d[f"rank{n}"] = d[f"rel{n}"].where(d["member"]).groupby(d["date"]).rank(pct=True)
    d.to_parquet(PANEL)
    print(len(d), d["key"].nunique(), "dead", d.loc[d["dead"], "key"].nunique(), "members", int(d["member"].sum()))
    print(d[d["member"]].groupby(d["date"].dt.year).agg(rows=("key", "size"), coins=("key", "nunique")).T.to_string())



# ── range ───────────────────────────────────────────────────────────────────────────────────────────
def frame(name, extra=()):
    """The panel for one span, with y, the date it is final, and what may be fitted (listed, 120 days old)."""
    cols = ["key", "date", "bars", "member", "dead", "fast", "medium", "slow", "all", "dayvol", "size", f"y_{name}", f"b_{name}",
            f"gone_{name}", *extra]
    d = pd.read_parquet(PANEL, columns=list(dict.fromkeys(cols))).rename(columns={f"y_{name}": "y", f"b_{name}": "b", f"gone_{name}": "gone"})
    return d.assign(end=d["date"] + pd.Timedelta(days=SPANS[name]), fit=d["member"] & (d["bars"] >= YOUNG), flat=1.0)


def labels(d, scheme, edges):
    if scheme == "one":
        return np.zeros(len(d), int)
    v = d["bars"] if scheme == "age" else d[scheme]
    return np.where(v.isna(), 1, np.digitize(v.fillna(0), edges[scheme]))


def walk(d, h, scale, k, years, shape="raw"):
    """common.walk for one family of coins: own history cut to LOOK days, family numbers from rows that may be fitted."""
    s = d[scale].to_numpy(float)
    if shape == "plain":
        return N01 * s[:, None]
    z, out = d["y"].to_numpy() / s, np.full((len(d), 5), np.nan)
    date, end, fit, code = d["date"].to_numpy(), d["end"].to_numpy(), d["fit"].to_numpy(), pd.factorize(d["key"])[0]
    for yr in years:
        t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr + 1}-01-01")
        past, now = (end < t0) & np.isfinite(z), (date >= t0) & (date < t1)
        if (past & fit).sum() < 100 or not now.any():
            continue
        fam = np.quantile(z[past & fit], c.LV)
        q = np.tile(fam - fam[2] if shape == "zero" else fam, (len(d), 1))
        if k != ONLY:
            mine = past & (date >= t0 - np.timedelta64(LOOK, "D"))
            for m, v in pd.Series(z[mine]).groupby(code[mine]):
                if len(v) >= 30:
                    q[now & (code == m)] = c.quant(v.to_numpy(), len(v) * min(STEP, h) / h, fam, k)
        out[now] = q[now] * s[now][:, None]
    return out


def period(d, mode):
    done = d["y"].notna()
    return (done & (d["end"] <= D_END) if mode == "design" else done & (d["date"] >= T_FROM)).to_numpy()


YEARS = {"design": range(2018, 2023), "test": range(2022, 2027)}


def range_job(job):
    """Design: the best mix, k and shape for one family and span, and its loss a row."""
    scheme, fam, name, edges = job
    h, d = SPANS[name], frame(name)
    d = d[labels(d, scheme, edges) == fam].reset_index(drop=True)
    ok, y = period(d, "design") & d["fit"].to_numpy(), d["y"].to_numpy()

    def loss(mix, k, shape):
        d["s"] = hz.sigma(d, h, mix)
        q = walk(d, h, "s", k, YEARS["design"], shape)
        i = ok & np.isfinite(q[:, 0])
        return c.pinball(y[i], q[i]).mean() if i.sum() >= 500 else np.inf
    got = [(loss(m, ONLY, "raw"), m, ONLY, "raw") for m in MIXES]
    m = min(got)[1]
    got += [(loss(m, k, "raw"), m, k, "raw") for k in (0, 10, 40)] + [(loss(m, ONLY, "zero"), m, ONLY, "zero")]
    b = min(got)
    if not np.isfinite(b[0]):
        return scheme, fam, name, None, None
    d["s"] = hz.sigma(d, h, b[1])
    q = walk(d, h, "s", b[2], YEARS["design"], b[3])
    i = ok & np.isfinite(q[:, 0])
    return scheme, fam, name, {"mix": b[1], "k": b[2], "shape": b[3]}, d.loc[i, ["key", "date"]].assign(L=c.pinball(y[i], q[i]))


# ── direction ───────────────────────────────────────────────────────────────────────────────────────
def direction(d, cols, h, years, ridge):
    """(baseline, model) chance for rows that may be fitted; the baseline counts a coin's last LOOK days only, like the page."""
    base = np.full(len(d), np.nan)
    date, end, code = d["date"].to_numpy(), d["end"].to_numpy(), pd.factorize(d["key"])[0]
    up, ok = (d["y"] > 0).to_numpy(float), d["y"].notna().to_numpy()
    for yr in years:
        t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr + 1}-01-01")
        past, now = (end < t0) & ok, (date >= t0) & (date < t1)
        if past.sum() < 200:
            continue
        fam, mine = up[past].mean(), past & (date >= t0 - np.timedelta64(LOOK, "D"))
        n = np.bincount(code[mine], minlength=code.max() + 1) * min(STEP, h) / h
        u = np.bincount(code[mine], up[mine], minlength=code.max() + 1) * min(STEP, h) / h
        base[now] = ((u + 10 * fam) / (n + 10))[code[now]]
    if cols is None:
        return base, None
    b0, half = c.chance(d, cols, h, STEP, years, ridge)
    return base, (base + 2 * half - b0) / 2


def target(d, what):
    d = d[d["fit"]]
    if what == "beat":
        d = d[d["key"] != "BTCUSDT"].assign(y=lambda t: t["y"] - t["b"])
    return d.reset_index(drop=True)


def dir_job(job):
    what, name, scheme, edges = job
    h, d = SPANS[name], target(frame(name, SIGS), what)
    lab, out = labels(d, scheme, edges), []
    ok, up = period(d, "design"), (d["y"] > 0).to_numpy(float)
    for sname, cols in SETS.items():
        for ridge in (0.1, 1):
            base, mod = np.full(len(d), np.nan), np.full(len(d), np.nan)
            for f in np.unique(lab):
                i = lab == f
                base[i], mod[i] = direction(d[i].reset_index(drop=True), cols, h, YEARS["design"], ridge)
            i = ok & np.isfinite(mod)
            if i.sum() < 500:
                continue
            out.append({"what": what, "span": name, "scheme": scheme, "set": sname, "ridge": ridge, "n": int(i.sum()),
                        "gain": 100 * (1 - ((mod - up)[i] ** 2).mean() / ((base - up)[i] ** 2).mean()),
                        "hit": 100 * ((mod > .5) == (up > 0))[i].mean(), "hit_base": 100 * ((base > .5) == (up > 0))[i].mean()})
    return out


def design():
    d = pd.read_parquet(PANEL, columns=["date", "bars", "member", "dayvol", "size"])
    m = d[d["member"] & (d["bars"] >= YOUNG) & (d["date"] <= D_END)]
    edges = {"age": [365, 1095], "dayvol": np.log(np.exp(m["dayvol"].quantile([1 / 3, 2 / 3])).round(3)).tolist(),
             "size": m["size"].quantile([1 / 3, 2 / 3]).round(1).tolist()}
    names = [n for n in SPANS if n not in PLAIN]
    jobs = [(s, f, n, edges) for s in SCHEMES for f in range(1 if s == "one" else 3) for n in [*names, "1y"]]
    with Pool(3) as pool:
        got = pool.map(range_job, jobs, chunksize=1)
        picks = {f"{s}:{f}:{n}": ch_ for s, f, n, ch_, _ in got}
        L = {}
        for s, _f, n, _c, r in got:
            if r is not None:
                L.setdefault((s, n), []).append(r)
        L = {k: pd.concat(v).set_index(["key", "date"])["L"] for k, v in L.items()}
        tab = pd.DataFrame(index=SCHEMES, columns=names, dtype=float)
        for n in names:
            both = pd.concat({s: L[s, n] for s in SCHEMES if (s, n) in L}, axis=1).dropna()
            tab[n] = 100 * (1 - both.mean() / both["one"].mean())
        best = tab.mean(axis=1).idxmax()
        scheme = best if tab.loc[best].mean() >= 0.3 else "one"  # amendment C3
        print("scheme gain over one family, %\n", tab.round(2).to_string(), "\nedges", edges, "->", scheme)
        for k, v in picks.items():
            if k.startswith((scheme, "one")):
                print(k, v)
        dj = [(w, n, s, edges) for w in ("up", "beat") for n in [*names, "1y"] for s in dict.fromkeys(("one", best))]
        t = pd.DataFrame([r for rs in pool.map(dir_job, dj, chunksize=1) for r in rs])
    t.to_csv(OUT / "coins_design_direction.csv", index=False)
    ch_dir = {}
    for (w, n), g in t[t["scheme"] == scheme].groupby(["what", "span"], sort=False):
        g = g.sort_values("gain", ascending=False)
        rest = g[g["set"] != "S5"]
        b = g.iloc[0] if g.iloc[0]["set"] != "S5" or g.iloc[0]["gain"] > rest.iloc[0]["gain"] + 0.3 else rest.iloc[0]
        ch_dir[f"{w}:{n}"] = {k: b[k] for k in ("scheme", "set", "ridge")}
        print(w, n, b["set"], b["ridge"], f"gain {b['gain']:.2f} hit {b['hit']:.1f} base {b['hit_base']:.1f}", "| best a set:", g.groupby("set")["gain"].max().round(2).to_dict())
    STORE.write_text(json.dumps({"scheme": scheme, "edges": edges, "range": picks, "direction": ch_dir}, indent=1, default=float), encoding="utf-8")
    print("versions", len(jobs) * (len(MIXES) + 4), "range,", len(t), "direction")



# ── the test, read once ─────────────────────────────────────────────────────────────────────────────
def choice(picks, name, f):
    """The design choice of a family and span; a plain span has none, a span without one borrows the next shorter."""
    order = list(SPANS)
    for n in order[order.index(name)::-1]:
        got = picks["range"].get(f"{picks['scheme']}:{f}:{n}")
        if got and n not in PLAIN:
            return got
    raise KeyError(f"no choice for family {f} at {name}")


def stand_in(d, w, years):
    """Long-run variance of a coin under YOUNG days: its own, blended with the median of finished rows (refreshed in January)."""
    v, young = d["all"].copy(), (d["bars"] < YOUNG).to_numpy()
    for yr in years:
        t0, t1 = pd.Timestamp(yr, 1, 1), pd.Timestamp(yr + 1, 1, 1)
        i = young & ((d["date"] >= t0) & (d["date"] < t1)).to_numpy()
        fam = d.loc[d["fit"] & (d["date"] < t0), "all"].median()
        v[i] = (v[i] * d["bars"][i] + fam * w) / (d["bars"][i] + w)
    return d.assign(**{k: d[k].where(~young, v) for k in ("medium", "slow", "all")})


def predict(d, name, picks, lab, years, w=0):
    """Every range for every row: the served one (q), the fitted one, and the baselines."""
    h, out = SPANS[name], {k: np.full((len(d), 5), np.nan) for k in ("q", "fitted", "B0", "B1", "B0p", "B1p")}
    for f in np.unique(lab):
        i = np.flatnonzero(lab == f)
        g, ch_ = d.iloc[i].reset_index(drop=True), choice(picks, name, f)
        if w:
            g = stand_in(g, w, years)
        g["s"], g["fastest"], g["whole"] = hz.sigma(g, h, tuple(ch_["mix"])), np.sqrt(h * g["fast"]), np.sqrt(h * g["all"])
        out["fitted"][i] = walk(g, h, "s", ch_["k"], years, ch_["shape"])
        out["q"][i] = walk(g, h, "whole", ONLY, years, "plain") if name in PLAIN else out["fitted"][i]
        for b, col, k in (("B0", "flat", 0), ("B1", "fastest", 0), ("B0p", "flat", ONLY), ("B1p", "fastest", ONLY)):
            out[b][i] = walk(g, h, col, k, years)
    return out


def held(y, q):
    return 100 * float(((y >= q[:, 0]) & (y <= q[:, 4])).mean()) if len(y) else np.nan


def score(d, h, out, i):
    y, L = d["y"].to_numpy()[i], {k: c.pinball(d["y"].to_numpy()[i], v[i]) for k, v in out.items()}
    r = {"n": int(i.sum()), "periods": float((d["end"][i].max() - d["date"][i].min()).days / h), "held": held(y, out["q"][i]),
         "above_mid": 100 * float((y > out["q"][i, 2]).mean())}
    for b in ("B0", "B1", "B0p", "B1p"):
        r[f"gain_{b}"] = 100 * (1 - L["q"].mean() / L[b].mean())
    for b in ("B0", "B1"):
        r[f"lo_{b}"] = 100 * c.boot(d["date"][i], L[b] - L["q"], h)[0] / L[b].mean()
        r[f"held_{b}"] = held(y, out[b][i])
    r["range_ok"] = r["gain_B0"] > 0 and r["gain_B1"] > 0 and 75 <= r["held"] <= 85
    return r | {"held_fitted": held(y, out["fitted"][i]), "gain_fitted": 100 * (1 - L["q"].mean() / L["fitted"].mean())}


def young_job(job):
    """Design only: pinball loss and held80 of coins with 20 to 119 days, for each weight of the stand-in."""
    name, picks = job
    d, out = frame(name), []
    lab, y = labels(d, picks["scheme"], picks["edges"]), d["y"].to_numpy()
    ok = period(d, "design") & ((d["bars"] >= 20) & (d["bars"] < YOUNG)).to_numpy()
    for w in (0, 30, 60, 120):
        q = predict(d, name, picks, lab, YEARS["design"], w)["q"]
        i = ok & np.isfinite(q[:, 0])
        out.append({"span": name, "w": w, "n": int(i.sum()), "loss": c.pinball(y[i], q[i]).mean(), "held": held(y[i], q[i])})
    return out


def young():
    picks = json.loads(STORE.read_text(encoding="utf-8"))
    with Pool(3) as pool:
        t = pd.DataFrame([r for g in pool.map(young_job, [(n, picks) for n in SPANS if n not in PLAIN], chunksize=1) for r in g])
    print(t.round(4).to_string(index=False))
    rel = t.pivot(index="w", columns="span", values="loss")
    picks["w"] = int((rel / rel.loc[0]).mean(axis=1).idxmin())
    print("stand-in weight", picks["w"])
    STORE.write_text(json.dumps(picks, indent=1), encoding="utf-8")


def test_job(job):
    name, picks = job
    h, d = SPANS[name], frame(name)
    lab, y = labels(d, picks["scheme"], picks["edges"]), d["y"].to_numpy()
    out = predict(d, name, picks, lab, YEARS["test"], picks["w"])
    ok = period(d, "test") & np.all([np.isfinite(v[:, 0]) for v in out.values()], axis=0)
    main_, bars_ = ok & d["fit"].to_numpy(), d["bars"].to_numpy()
    vol = np.digitize(d["dayvol"], picks["edges"]["dayvol"])
    groups = {"all": main_, **{f"fam{f}": main_ & (lab == f) for f in np.unique(lab)}, **{f"vol{v}": main_ & (vol == v) for v in range(3)},
              "BTC": main_ & (d["key"] == "BTCUSDT").to_numpy(), "ETH": main_ & (d["key"] == "ETHUSDT").to_numpy(),
              "outside": ok & ~d["member"].to_numpy() & (bars_ >= YOUNG), "young": ok & (bars_ < YOUNG),
              "d50_70": ok & (bars_ >= 50) & (bars_ <= 70)}
    rows = [{"span": name, "group": g, **score(d, h, out, i)} for g, i in groups.items() if i.sum() >= 30]
    cut = np.where(d["gone"], y + np.log(.5), y)[main_]
    side = {"span": name, "gone": 100 * float(d["gone"][main_].mean()), "held_minus50": held(cut, out["q"][main_]),
            "young_no_standin": held(y[ok & (bars_ < YOUNG)], predict(d, name, picks, lab, YEARS["test"], 0)["q"][ok & (bars_ < YOUNG)]),
            **{str(yr): held(y[i], out["q"][i]) for yr in range(2022, 2027) if (i := main_ & (d["date"].dt.year == yr).to_numpy()).sum()}}
    dirs = []
    for what in ("up", "beat"):
        if name == "3y":
            continue
        t, use = target(frame(name, SIGS), what), picks["direction"][f"{what}:{name}"]
        tl, base, mod = labels(t, use["scheme"], picks["edges"]), np.full(len(t), np.nan), np.full(len(t), np.nan)
        for f in np.unique(tl):
            i = tl == f
            base[i], mod[i] = direction(t[i].reset_index(drop=True), SETS[use["set"]], h, YEARS["test"], use["ridge"])
        i = period(t, "test") & np.isfinite(mod)
        up = (t["y"] > 0).to_numpy(float)[i]
        b, m = base[i], mod[i]
        g = (b - up) ** 2 - (m - up) ** 2
        lo, hi, blocks = c.boot(t["date"][i], g, h)
        scale = 100 / ((b - up) ** 2).mean()
        r = {"what": what, "span": name, **use, "n": len(up), "periods": float((t["end"][i].max() - t["date"][i].min()).days / h),
             "blocks": blocks, "share": 100 * up.mean(), "hit": 100 * ((m > .5) == (up > 0)).mean(),
             "hit_base": 100 * ((b > .5) == (up > 0)).mean(), "gain": g.mean() * scale, "lo": lo * scale, "hi": hi * scale}
        r["ok"] = lo > 0 and r["hit"] > max(r["hit_base"], r["share"], 100 - r["share"]) and r["periods"] >= 10
        dirs.append(r)
        t.loc[i, ["key", "date", "y", "b"]].assign(base=b, mod=m).to_parquet(OUT / f"coins_test_{what}_{name}.parquet")
    return rows, side, dirs


def test():
    done = OUT / "coins_test.csv"
    if done.exists():
        sys.exit("the test has been read: coins_test.csv")
    picks = json.loads(STORE.read_text(encoding="utf-8"))
    with Pool(3) as pool:
        got = pool.map(test_job, [(n, picks) for n in SPANS], chunksize=1)
    t, side, dirs = pd.DataFrame([r for g in got for r in g[0]]), pd.DataFrame([g[1] for g in got]), pd.DataFrame([r for g in got for r in g[2]])
    t.to_csv(done, index=False)
    side.to_csv(OUT / "coins_test_side.csv", index=False)
    dirs.to_csv(OUT / "coins_test_direction.csv", index=False)
    pd.set_option("display.width", 250)
    print(t[t["group"] == "all"].drop(columns="group").round(1).to_string(index=False))
    print(dirs.sort_values("what").round(2).to_string(index=False))


# ── the file the app reads ──────────────────────────────────────────────────────────────────────────
def record(d, i, q, h, dirs):
    y = d["y"].to_numpy()[i]
    return {"held80": round(held(y, q[i]), 1), "forecasts": int(i.sum()), "periods": int((d["end"][i].max() - d["date"][i].min()).days // h),
            "from": f"{d['date'][i].min():%Y-%m}", "to": f"{d['date'][i].max():%Y-%m}", **dirs}


def fit():
    """The design choices, family numbers on every finished outcome, and the test record. The test is not scored again."""
    picks = json.loads(STORE.read_text(encoding="utf-8"))
    t = pd.read_csv(OUT / "coins_test.csv").set_index(["group", "span"])
    dirs = pd.read_csv(OUT / "coins_test_direction.csv").set_index(["what", "span"])
    assert not dirs["ok"].any() and picks["scheme"] == "one", "a call or a family needs its numbers written here"
    spans = {}
    for name, h in SPANS.items():
        d, plain = frame(name), name in PLAIN
        ch_ = {"mix": [0, 0, "all"], "k": ONLY} if plain else choice(picks, name, 0)
        lab = np.zeros(len(d), int)
        q = predict(d, name, picks, lab, YEARS["test"], picks["w"])["q"]
        ok = period(d, "test") & np.isfinite(q[:, 0])
        old, main_ = d["bars"].to_numpy() >= YOUNG, ok & d["fit"].to_numpy()
        fit_ = d[d["fit"] & d["y"].notna()]
        z = np.quantile((fit_["y"] / hz.sigma(fit_, h, tuple(ch_["mix"]))).dropna(), c.LV)
        z = N01 if plain else z - z[2] if ch_["shape"] == "zero" else z
        r = dirs.loc[("up", name)] if ("up", name) in dirs.index else None
        hits = {"hit": None if plain else round(r["hit"], 1), "hit_base": None if plain else round(max(r["share"], 100 - r["share"]), 1)}
        vol = np.digitize(d["dayvol"], picks["edges"]["dayvol"])
        by = {k: record(d, main_ & (vol == v), q, h, hits) for v, k in enumerate(("calm", "usual", "wild"))}
        by["young"] = record(d, ok & ~old, q, h, {"hit": None, "hit_base": None})
        spans[name] = {"h": h, "mix": list(ch_["mix"]), "k": ch_["k"], "z": [round(float(v), 5) for v in z],
                       "up": round(float((fit_["y"] > 0).mean()), 4), "signals": [], "mu": [], "sd": [], "coef": [],
                       "range_ok": bool(t.loc[("all", name), "range_ok"]) and not plain, "direction_ok": False,
                       "record": record(d, main_, q, h, hits), "by": by} | ({"plain": True} if plain else {})
        assert abs(spans[name]["record"]["held80"] - t.loc[("all", name), "held"]) < 0.11
    good = [n for n, s in spans.items() if n not in PLAIN and 75 <= s["by"]["young"]["held80"] <= 85]
    var = float(frame("1d").loc[lambda d: d["fit"], "all"].median())
    out = {"fitted": f"{pd.Timestamp.now():%Y-%m-%d}", "vol_edges": np.exp(picks["edges"]["dayvol"]).round(3).tolist(),
           "young": {"var": var, "w": picks["w"], "spans": good}, "families": {"coin": {"spans": spans}}}
    hz.CONFIG.mkdir(parents=True, exist_ok=True)
    (hz.CONFIG / "coin.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print({n: (s["mix"], s["z"], s["up"], s["range_ok"], {k: v["held80"] for k, v in s["by"].items()}) for n, s in spans.items()}, out["young"], out["vol_edges"])


if __name__ == "__main__":
    t0 = time.time()
    {"build": build, "design": design, "young": young, "test": test, "fit": fit}[sys.argv[1]]()
    print(f"{time.time() - t0:.0f} s")
