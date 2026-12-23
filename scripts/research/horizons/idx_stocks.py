"""IDX stocks: ranges and directions over six spans. `python idx_stocks.py build|long|design|check|test|control|fit`. Rules: PREREG.md, IDX amendments."""
import glob
import json
import sys
import time
from multiprocessing import Pool

import common as c
import numpy as np
import pandas as pd
from common import hz

from lemma.research import stock_horizons as sh

OUT = c.ROOT / "data/results/research/horizons"
R18 = c.ROOT / "scripts/research/round18/idx_new"
BRIEF = c.ROOT / "data/cache/brief"
COLS = ["date", "code", "prev", "close", "volume", "value", "fbuy", "fsell"]
STEP = {"1d": 3, "1w": 4, "1m": 5, "3m": 10, "1y": 10, "3y": 10}
SHORT, LONG = ("1d", "1w", "1m", "3m"), ("1y", "3y")
LAYOUTS = ("one", "liq", "vol", "liq_floor")
D_END, T_FROM = pd.Timestamp("2024-06-30"), pd.Timestamp("2024-07-01")
LD_END, LT_FROM = pd.Timestamp("2016-12-31"), pd.Timestamp("2017-01-01")
SOLD = {"TURI", "FREN", "MASA", "MFIN", "EDGE"}  # taken private or merged: the last price was paid
S0 = ["r1m", "r3m", "r12m", "d200", "vol", "slope", "vix"]
S1 = S0 + list(sh.EXTRA)
S2 = ["vol", "slope", "vix", *sh.MARKET]
SETS = {"S0": S0, "S1": S1, "S2": S2, "S3": S1 + list(sh.MARKET)}
PROFIT = ["ey", "surprise"]
ONLY = 1e9  # k so large that a stock's own history counts for nothing


def official():
    fs = [*sorted(glob.glob(str(R18 / "cache/ss_2*.parquet"))), BRIEF / "idx_official.parquet"]
    t = pd.concat([pd.read_parquet(f, columns=COLS) for f in fs], ignore_index=True)
    t["date"] = pd.to_datetime(t["date"]).astype("datetime64[ns]")
    return t.drop_duplicates(["date", "code"], keep="last")


def ihsg():
    a, b = pd.read_parquet(BRIEF / "index_history.parquet")["close"], pd.read_parquet(BRIEF / "idx_index.parquet")
    b = b.set_index(pd.DatetimeIndex(b["date"]))["close"]
    a.index = pd.DatetimeIndex(a.index).astype("datetime64[ns]")
    b.index = b.index.astype("datetime64[ns]")
    return pd.concat([a[a.index < b.index[0]], b]).astype(float)


def outcomes(x):
    """The path a holder is given after trading ends. Returns it and, per stock, the first date it is no longer listed."""
    last = x.apply(pd.Series.last_valid_index)
    path, gone = x.ffill(), {}
    for k, d in last[last < x.index[-10]].items():
        gone[k] = x.index[x.index.get_loc(d) + 1]
        if k not in SOLD:
            path.loc[gone[k]:, k] += np.log(0.1)
    return path, gone


def profit(m, x):
    """Profit yield and surprise as ranks, from round 18's monthly exchange table (loader reused)."""
    sys.path.insert(0, str(R18))
    import xlib
    r = xlib.ratios({"R": x}, pd.Timestamp("2027-01-01"))
    r = {k: r[k] for k in ("ttm", "dttm")}
    listed = pd.concat([pd.read_parquet(f, columns=["date", "code", "listed"]) for f in
                        [*sorted(glob.glob(str(R18 / "cache/ss_2*.parquet"))), BRIEF / "idx_official.parquet"]])
    listed["date"] = pd.to_datetime(listed["date"]).astype("datetime64[ns]")
    cap = listed.drop_duplicates(["date", "code"], keep="last").pivot(index="date", columns="code", values="listed").reindex_like(x) * m["raw"] / 1e9
    on = sh.active(m["traded"])
    return {"ey": (r["ttm"] / cap).where(on).rank(axis=1, pct=True), "surprise": (r["dttm"] / cap).where(on).rank(axis=1, pct=True)}


def write_rows(x, path, on, raw, value, wide, series, ix, spans, tag):
    r2 = x.diff() ** 2
    # the same four averages as hz.parts, which takes one series at a time
    part = {"fast": r2.ewm(alpha=0.06, min_periods=20).mean(), "medium": r2.ewm(halflife=63, min_periods=60).mean(),
            "slow": r2.ewm(halflife=756, min_periods=120).mean(), "all": r2.expanding(120).mean()}
    v60 = value.rolling(60, min_periods=20).median()
    wide = part | {"raw": raw, "v60": v60} | wide
    ok = on & part["slow"].notna() & (part["slow"] > 0) & (part["fast"] > 0)
    for name in spans:
        h, st = hz.SPANS[name], STEP[name]
        o = ok.to_numpy()[::st]
        i, j = np.nonzero(o)
        d = pd.DataFrame({k: f.to_numpy()[::st][i, j].astype(np.float32) for k, f in wide.items()})
        y = (path.shift(-h) - path).to_numpy()[::st][i, j]
        im = (ix.shift(-h) - ix).to_numpy()[::st][i]
        for k, s in series.items():
            d[k] = s.to_numpy()[::st][i].astype(np.float32)
        d["key"], d["date"] = x.columns.to_numpy()[j], x.index[::st][i]
        d["end"] = pd.Series(x.index, x.index).shift(-h).to_numpy()[::st][i]
        d["y"], d["beat"] = np.where(d["end"].notna(), y, np.nan), np.where(d["end"].notna(), y - im, np.nan)
        d.to_parquet(OUT / f"{tag}_rows_{name}.parquet", index=False)
        print(tag, name, len(d), d["key"].nunique(), d["date"].min().date(), flush=True)


def build():
    m = sh.panel(official())
    x, idx = m["x"], ihsg()
    path, gone = outcomes(x)
    ix = np.log(idx.reindex(idx.index.union(x.index)).ffill().reindex(x.index))
    px = pd.read_parquet(BRIEF / "week_daily.parquet", columns=["US10Y", "US3M", "VIX"])
    slope, vix = px["US10Y"] - px["US3M"], np.log(px["VIX"])
    wide = {k: pd.DataFrame(np.nan, x.index, x.columns) for k in S0 if k not in ("slope", "vix")}
    for k in x:
        s = x[k].dropna()
        if len(s) > 120:
            g = hz.signals(s, hz.parts(s))
            for q in wide:
                wide[q][k] = g[q].reindex(x.index)
    ref = hz.signals(ix, hz.parts(ix), False, slope, vix)
    extra = sh.extra_signals(m, idx)
    wide |= {k: extra[k] for k in sh.EXTRA} | profit(m, x)
    series = {k: extra[k] for k in sh.MARKET} | {k: ref[k] for k in ("slope", "vix")}
    print("gone", {k: str(v.date()) for k, v in gone.items()})
    write_rows(x, path, sh.active(m["traded"]), m["raw"], m["value"], wide, series, ix, hz.SPANS, "idx")
    for name in hz.SPANS:  # what share of outcomes a stop in trading touches
        d = pd.read_parquet(OUT / f"idx_rows_{name}.parquet", columns=["key", "date", "end"]).dropna()
        g = d["key"].map(gone)
        still = m["traded"].to_numpy()[x.index.get_indexer(d["end"]), x.columns.get_indexer(d["key"])]
        print(f"{name}: removed before the outcome {100 * (g <= d['end']).mean():.3f}%, no trade on the outcome day {100 * (~still).mean():.2f}%")


def build_long():
    t = pd.read_parquet(c.ROOT / "data/cache/horizons/idx_long.parquet")
    p = t.pivot(index="date", columns="code", values="close").astype(float)
    v = t.pivot(index="date", columns="code", values="volume").astype(float)
    p, v = p.where(p > 0), v.where(p > 0)
    day = (v > 0).sum(axis=1) >= 0.2 * p.notna().sum(axis=1)  # Yahoo fills holidays with flat bars
    p, v = p[day], v[day]
    r = np.log(p.ffill()).diff()
    bad = (r > np.log(1.36)) | (r < np.log(0.64))
    print("days dropped", int((~day).sum()), "moves beyond the limits set to zero", int(bad.sum().sum()), "by year",
          bad.sum(axis=1).groupby(bad.index.year).sum().to_dict())
    x = r.where(~bad, 0.0).fillna(0).cumsum().where(p.ffill().notna())
    ix = np.log(ihsg())
    ix = ix.reindex(ix.index.union(x.index)).ffill().reindex(x.index)
    write_rows(x, x, sh.active(v > 0), p, p * v, {}, {}, ix, LONG, "long")


def fam_loss(d, h, mm, years, mix):
    """Loss of family-only quantiles, for the many mixes."""
    s = hz.sigma(d, h, mix).to_numpy()
    y, z = d["y"].to_numpy(), d["y"].to_numpy() / s
    out = np.full(len(d), np.nan)
    date, end = d["date"].to_numpy(), d["end"].to_numpy()
    for yr in years:
        t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr + 1}-01-01")
        past, now = (end < t0) & np.isfinite(z), (date >= t0) & (date < t1) & mm
        if past.sum() >= 100 and now.any():
            out[now] = c.pinball(y[now], np.quantile(z[past], c.LV) * s[now][:, None])
    return out


def setting(name, mode):
    if name in LONG:
        return "long", LD_END, LT_FROM, range(2002, 2017) if mode == "design" else range(2017, 2027)
    return "idx", D_END, T_FROM, range(2020, 2025) if mode == "design" else range(2024, 2027)


def frame(name, mode, layout, tag=None, cols=()):
    t, d_end, t_from, years = setting(name, mode)
    d = pd.read_parquet(OUT / f"{tag or t}_rows_{name}.parquet",
                        columns=["key", "date", "end", "y", "fast", "medium", "slow", "all", "raw", "v60", *cols])
    d = sh.floored(d)
    d["code"], d["key"] = d["key"], pd.factorize(d["key"], sort=True)[0]  # whole numbers compare 50 times faster than text
    d["fam"] = sh.family_of(d["v60"], d["raw"], np.sqrt(d["slow"]), layout)
    done = d["end"].notna() & d["y"].notna()
    return d, (done & (d["end"] <= d_end) if mode == "design" else done & (d["date"] >= t_from)).to_numpy(), years


def range_design(job):
    name, layout = job
    d, mm, years = frame(name, "design", layout)
    h, got, total = hz.SPANS[name], {}, []
    for fam, g in d.groupby("fam", sort=True):
        g, m = g.reset_index(drop=True), mm[g.index]
        res = [(np.nanmean(q), mix) for mix in c.MIXES for q in [fam_loss(g, h, m, years, mix)] if np.isfinite(q).sum() >= 100]
        if not res:
            continue
        best = min(res)
        g["s"], ks = hz.sigma(g, h, best[1]), []
        for k in (0, 10, 40, ONLY):
            q = c.walk(g, h, min(STEP[name], h), "s", k, years)
            ok = m & np.isfinite(q[:, 0])
            ks.append((c.pinball(g["y"].to_numpy()[ok], q[ok]).mean(), k, int(ok.sum()), ok, q))
        b = min(ks, key=lambda a: a[0])
        got[fam] = {"mix": best[1], "k": b[1]}
        total.append((b[0] * b[2], b[2]))
    n = sum(t[1] for t in total)
    return name, layout, sum(t[0] for t in total) / n, n, got


def dir_design(job):
    name, layout, target, sname, ridge = job
    d, mm, years = frame(name, "design", layout, "idx", dict.fromkeys(["beat", *SETS[sname]]))
    d["y"] = d[target]
    diff, w = [], []
    for _, g in d.groupby("fam", sort=True):
        g, m = g.reset_index(drop=True), mm[g.index]
        base, mod = c.chance(g, SETS[sname], hz.SPANS[name], min(STEP[name], hz.SPANS[name]), years, ridge)
        ok, up = m & np.isfinite(mod), (g["y"] > 0).to_numpy(float)
        diff.append(((base - up) ** 2 - (mod - up) ** 2)[ok])
        w.append(((base - up) ** 2)[ok])
    return name, target, sname, ridge, 100 * np.concatenate(diff).sum() / np.concatenate(w).sum(), sum(map(len, diff))


def design():
    with Pool(3) as p:
        rg = p.map(range_design, [(n, lay) for n in hz.SPANS for lay in LAYOUTS], chunksize=1)
        t = pd.DataFrame([r[:4] for r in rg], columns=["span", "layout", "loss", "n"]).pivot(index="span", columns="layout", values="loss").loc[list(hz.SPANS)]
        rel = 100 * (t.div(t["one"], axis=0) - 1)
        print("loss against one family, %\n", rel.round(2).to_string())
        layout = rel.mean().idxmin()
        print("layout", layout, rel.mean().round(3).to_dict())
        dr = p.map(dir_design, [(n, layout, tg, s, r) for n in SHORT for tg in ("y", "beat") for s in SETS for r in (.1, 1.)], chunksize=1)
    v = pd.DataFrame(dr, columns=["span", "target", "set", "ridge", "gain", "n"])
    print("Brier gain on design, %\n", v.pivot_table(index=["span", "target"], columns=["set", "ridge"], values="gain").loc[list(SHORT)].round(2).to_string())
    best = v.loc[v.groupby(["span", "target"])["gain"].idxmax()]
    pick = {"layout": layout, "range": {n: got for n, lay, _, _, got in rg if lay == layout},
            "dir": {f"{r.span}:{r.target}": {"set": r.set, "ridge": r.ridge, "design_gain": round(r.gain, 3)} for r in best.itertuples()}}
    for tg in ("y", "beat"):
        pick["dir"][f"1y:{tg}"] = pick["dir"][f"3m:{tg}"]
    (OUT / "idx_choice.json").write_text(json.dumps(pick, indent=1), encoding="utf-8")
    print(json.dumps(pick["range"]), "\n", json.dumps(pick["dir"]))


def scores(d, ok, q, q0, q1, days):
    y = d["y"].to_numpy()[ok]
    L = [c.pinball(y, a[ok]) for a in (q, q0, q1)]
    r0, r1 = (c.boot(d["date"][ok], L[i] - L[0], days) for i in (1, 2))
    return {"n": int(ok.sum()), "stocks": d["key"][ok].nunique(), "blocks": r0[2], "from": str(d["date"][ok].min())[:7], "to": str(d["end"][ok].max())[:7],
            "gain_B0": 100 * (1 - L[0].mean() / L[1].mean()), "B0_lo": r0[0] > 0, "gain_B1": 100 * (1 - L[0].mean() / L[2].mean()),
            "B1_lo": r1[0] > 0, **{k: 100 * float(((y >= a[ok, 0]) & (y <= a[ok, 4])).mean()) for k, a in (("held", q), ("held_B0", q0), ("held_B1", q1))}}


def range_test(job):
    name, pick, tag, mode = job
    d, mm, years = frame(name, mode, pick["layout"], tag)
    h, st = hz.SPANS[name], min(STEP[name], hz.SPANS[name])
    if tag:  # 1 and 3 years on the exchange data: history before 2020 is Yahoo.s, then these rows once their outcome is finished
        src, _, _ = frame(name, "test", pick["layout"])
        src, mm = src[src["date"] < "2020-01-01"], d["end"].notna().to_numpy()
        years = range(2020, 2027)
    Q = [np.full((len(d), 5), np.nan) for _ in range(3)]
    for fam, g in d.groupby("fam", sort=True):
        ch, i = pick["range"][name].get(fam) or next(iter(pick["range"][name].values())), g.index.to_numpy()
        if tag:
            g = pd.concat([src[src["fam"] == fam], g])
            g["key"] = pd.factorize(g["code"])[0]
        g = g.reset_index(drop=True)
        g["s"], g["flat"], g["B1"] = hz.sigma(g, h, tuple(ch["mix"])), 1.0, np.sqrt(h * g["fast"])
        for a, s, k in zip(Q, ("s", "flat", "B1"), (ch["k"], 0, 0)):
            a[i] = c.walk(g, h, st, s, k, years)[-len(i):]
    good = mm & np.isfinite(Q[0][:, 0]) & np.isfinite(Q[1][:, 0]) & np.isfinite(Q[2][:, 0])
    out = []
    for fam in ["ALL", *np.unique(d["fam"])]:
        ok = good & ((d["fam"] == fam).to_numpy() | (fam == "ALL"))
        if ok.sum() >= 100:
            out.append({"data": tag or setting(name, "test")[0], "span": name, "family": fam} | scores(d, ok, *Q, h * 7 / 5))
    return out


def dir_test(job):
    name, pick, target, plus = job
    ch, h = pick["dir"][f"{name}:{target}"], hz.SPANS[name]
    cols = SETS[ch["set"]] + (PROFIT if plus else [])
    d, mm, years = frame(name, "test", pick["layout"], "idx", dict.fromkeys(["beat", *cols]))
    mm = mm & (d["date"] >= T_FROM).to_numpy()
    raw_y, d["y"] = d["y"].copy(), d[target]
    base, mod = np.full(len(d), np.nan), np.full(len(d), np.nan)
    for _, g in d.groupby("fam", sort=True):
        base[g.index], mod[g.index] = c.chance(g.reset_index(drop=True), cols, h, min(STEP[name], h), years, ch["ridge"])
    up, out, good = (d["y"] > 0).to_numpy(float), [], mm & np.isfinite(mod)
    lean = pd.Series(mod - base)
    pct = lean.where(good).groupby(d["date"]).rank(pct=True)
    for fam in ["ALL", *np.unique(d["fam"])]:
        ok = good & ((d["fam"] == fam).to_numpy() | (fam == "ALL"))
        if ok.sum() < 100:
            continue
        gain = ((base - up) ** 2 - (mod - up) ** 2)[ok]
        lo, hi, nb = c.boot(d["date"][ok], gain, h * 7 / 5)
        b2 = ((base - up) ** 2)[ok].mean()
        u = up[ok].mean()
        row = {"span": name, "target": target + ("+profit" if plus else ""), "family": fam, "set": ch["set"], "n": int(ok.sum()), "blocks": nb, "up": 100 * u,
               "hit": 100 * ((mod > .5) == (up > 0))[ok].mean(), "hit_base": 100 * max(((base > .5) == (up > 0))[ok].mean(), u, 1 - u),
               "brier_gain": 100 * gain.mean() / b2, "lo": 100 * lo / b2, "hi": 100 * hi / b2}
        a = d["beat"].where(ok & (pct > .9)).groupby(d["date"]).mean() - d["beat"].where(ok & (pct <= .1)).groupby(d["date"]).mean()
        a = a.dropna()
        t_lo, t_hi, _ = c.boot(a.index, a.to_numpy(), h * 7 / 5) if len(a) else (np.nan,) * 3
        out.append(row | {"top_less_bottom": 100 * a.mean(), "tb_lo": 100 * t_lo, "tb_hi": 100 * t_hi})
    if not plus:
        pd.DataFrame({"key": d["code"], "date": d["date"], "fam": d["fam"], "y": raw_y, "beat": d["beat"], "base": base, "mod": mod})[good] \
            .to_parquet(OUT / f"idx_test_dir_{name}_{target}.parquet", index=False)
    return out


def check():
    """The chosen ranges against the baselines on the design years, before the test is read."""
    pick = json.loads((OUT / "idx_choice.json").read_text(encoding="utf-8"))
    with Pool(3) as p:
        t = pd.DataFrame([x for r in p.map(range_test, [(n, pick, None, "design") for n in hz.SPANS], chunksize=1) for x in r])
    t.to_csv(OUT / "idx_design_range.csv", index=False)
    print(t.round(2).to_string(index=False))


def control():
    """After the test: is the Brier gain skill, or only the half blend pulling a noisy own share to the middle? The same chance
    with the family's share in place of the model, and with the family's share alone."""
    pick, out = json.loads((OUT / "idx_choice.json").read_text(encoding="utf-8")), []
    for name in SHORT:
        for target in ("y", "beat"):
            d, _, years = frame(name, "test", pick["layout"], "idx", ["beat"])
            h = hz.SPANS[name]
            d["y"], share = d[target], np.full(len(d), np.nan)
            date, end, up = d["date"].to_numpy(), d["end"].to_numpy(), (d["y"] > 0).to_numpy(float)
            for fam in np.unique(d["fam"]):
                for yr in years:
                    t0, t1 = np.datetime64(f"{yr}-01-01"), np.datetime64(f"{yr + 1}-01-01")
                    f = (d["fam"] == fam).to_numpy()
                    share[f & (date >= t0) & (date < t1)] = up[f & (end < t0) & d["y"].notna().to_numpy()].mean()
            t = pd.read_parquet(OUT / f"idx_test_dir_{name}_{target}.parquet")
            t = t.merge(pd.DataFrame({"key": d["code"], "date": d["date"], "share": share}), on=["key", "date"])
            u, model = (t[target] > 0).to_numpy(float), 2 * t["mod"] - t["base"]
            b = {k: (v - u) ** 2 for k, v in (("base", t["base"]), ("model_half", t["mod"]), ("share_half", (t["base"] + t["share"]) / 2),
                                              ("share", t["share"]), ("model", model))}
            for a, ref in (("model_half", "share_half"), ("model", "share")):
                g = b[ref] - b[a]
                lo, hi, _ = c.boot(t["date"], g.to_numpy(), h * 7 / 5)
                w = b["base"].mean()
                out.append({"span": name, "target": target, "test": f"{a} against {ref}", "gain": 100 * g.mean() / w, "lo": 100 * lo / w, "hi": 100 * hi / w,
                            f"{ref} over base": 100 * (1 - b[ref].mean() / w)})
    t = pd.DataFrame(out)
    t.to_csv(OUT / "idx_control.csv", index=False)
    print(t.round(2).to_string(index=False))


def share_weight(name, layout, mode="design"):
    """Brier loss of the usual share of rises by the weight given to the family, each against k = 10, in %."""
    d, mm, years = frame(name, mode, layout, "idx", ["vix"])
    loss = dict.fromkeys((10, 40, 160, ONLY), 0.0)
    for _, g in d.groupby("fam", sort=True):
        m, g = mm[g.index], g.reset_index(drop=True)
        up = (g["y"] > 0).to_numpy(float)
        for k in loss:
            b = c.chance(g, ["vix"], hz.SPANS[name], min(STEP[name], hz.SPANS[name]), years, k=k)[0]
            loss[k] += np.nansum((b[m] - up[m]) ** 2)
    return {k: 100 * (1 - v / loss[10]) for k, v in loss.items()}


def fit():
    """config/horizons/idx_stock.json: every finished outcome, so the app starts from all that is known today."""
    pick, fams = json.loads((OUT / "idx_choice.json").read_text(encoding="utf-8")), {}
    assert pick["layout"] == sh.LAYOUT, "set stock_horizons.LAYOUT to the chosen layout"
    rt, dt = pd.read_csv(OUT / "idx_test_range.csv"), pd.read_csv(OUT / "idx_test_dir.csv")
    k_up = {}
    for name in SHORT:
        w = share_weight(name, pick["layout"])
        k_up[name] = max(w, key=w.get)
        print("own share weight, design gain over k = 10:", name, {f"{k:g}": round(v, 2) for k, v in w.items()})
    for name, h in hz.SPANS.items():
        ch = pick["dir"].get(f"{name}:y")
        cols = SETS[ch["set"]] if ch else []
        d, _, _ = frame(name, "test", pick["layout"], "idx", cols)
        if name in LONG:  # Yahoo before 2020, the exchange with its delisted names after
            old, _, _ = frame(name, "test", pick["layout"])
            z = pd.concat([old[old["date"] < "2020-01-01"], d], ignore_index=True)
        else:
            z = d
        z = z[z["end"].notna() & z["y"].notna()]
        t_from = LT_FROM if name in LONG else T_FROM
        days = np.sort(z.loc[z["date"] >= t_from, "date"].unique())
        periods = int((np.busday_count(days[0].astype("datetime64[D]"), z["end"].max().to_datetime64().astype("datetime64[D]")) * 240 / 261) // h)
        for fam, g in z.groupby("fam", sort=True):
            r = pick["range"][name][fam]
            q = np.quantile(g["y"] / hz.sigma(g, h, tuple(r["mix"])), c.LV)
            up = float((g["y"] > 0).mean())
            mu, sd, coef = [], [], [float(np.log(up / (1 - up)))]
            if cols:
                f = g[g["date"] >= "2020-01-01"]
                x = f[cols].to_numpy(float)
                mu, sd = np.nanmean(x, 0), np.nanstd(x, 0) + 1e-9
                coef = c.logit(np.nan_to_num((x - mu) / sd).clip(-4, 4), (f["y"] > 0).to_numpy(float), np.ones(len(f)), ch["ridge"]).tolist()
            a = rt[(rt["span"] == name) & (rt["family"] == fam)]
            main = a[a["data"] == setting(name, "test")[0]].iloc[0]
            good = bool(((a["gain_B0"] > 0) & (a["gain_B1"] > 0) & a["held"].between(75, 85)).all())
            rec = {"held80": round(main["held"], 1), "forecasts": int(main["n"]), "periods": periods, "from": main["from"], "to": main["to"], "hit": None, "hit_base": None}
            ok = False
            if name in SHORT:
                b = dt[(dt["span"] == name) & (dt["target"] == "y")].set_index("family")
                rec |= {"hit": round(b.loc[fam, "hit"], 1), "hit_base": round(b.loc[fam, "hit_base"], 1)}
                ok = bool(((b["lo"] > 0) & (b["hit"] > b["hit_base"])).loc[["ALL", fam]].all()) and periods >= 10
            fams.setdefault(fam, {"spans": {}})["spans"][name] = {
                "h": h, "mix": r["mix"], "k": r["k"], "z": np.round(q, 4).tolist(), "up": round(up, 4), "flat": round(float((g["y"].abs() < 1e-9).mean()), 4), "k_up": k_up.get(name, 40),
                "signals": cols, "mu": np.round(mu, 5).tolist(), "sd": np.round(sd, 5).tolist(), "coef": np.round(coef, 5).tolist(),
                "range_ok": good, "direction_ok": ok, "record": rec, "survivors_before_2020": name in LONG}
            print(name, fam, "range_ok", good, "direction_ok", ok, rec, np.round(q, 2), round(up, 3))
    out = c.ROOT / "config/horizons/idx_stock.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"fitted": time.strftime("%Y-%m-%d"), "families": fams}, indent=1), encoding="utf-8")


def test():
    pick = json.loads((OUT / "idx_choice.json").read_text(encoding="utf-8"))
    with Pool(3) as p:
        a = p.map(range_test, [(n, pick, None, "test") for n in hz.SPANS] + [(n, pick, "idx", "test") for n in LONG], chunksize=1)
        b = p.map(dir_test, [(n, pick, t, q) for n in (*SHORT, "1y") for t in ("y", "beat") for q in (False, True)], chunksize=1)
    pd.set_option("display.width", 250)
    for nm, r in (("range", a), ("dir", b)):
        t = pd.DataFrame([x for q in r for x in q])
        t.to_csv(OUT / f"idx_test_{nm}.csv", index=False)
        print(t[t["family"] == "ALL"].round(2).to_string(index=False))


if __name__ == "__main__":
    t0 = time.time()
    for step in sys.argv[1:]:
        {"build": build, "long": build_long, "design": design, "check": check, "test": test, "control": control, "fit": fit}[step]()
        print(step, round(time.time() - t0), "s", flush=True)
