"""Round 11: one pre-registered look at new drivers for the IHSG next-session call. The rules are in PREREG.md.

    .venv/bin/python scripts/research/idx_brief_r11/r11.py checks    # timing, future-proof, shuffled dates, planted signal
    .venv/bin/python scripts/research/idx_brief_r11/r11.py design    # 2010-2019 only (short history: the first 60%)
    .venv/bin/python scripts/research/idx_brief_r11/r11.py test      # once, for survivors only; refuses to run twice

Data: the snapshots in data/cache/brief_r11/ (taken 2026-12-09 06:44 Jakarta), so every run reads the same bars.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import binomtest

warnings.filterwarnings("ignore")
from edgewise.brief import predict as P

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "data" / "cache" / "brief_r11"
JKT, NY = "Asia/Jakarta", "America/New_York"
ASIA_OPEN = {"^N225": ("Asia/Tokyo", "09:00"), "^KS11": ("Asia/Seoul", "10:00"), "^TWII": ("Asia/Taipei", "09:00")}  # Seoul: its late-open days
GROUPS = {"G1 Asia opening gap": ["m_asia_open"], "G2 S&P futures after the cash close": ["m_es_post"],
          "G3 Palm oil": ["e_cpo_r5", "m_cpo"], "G4 Bank Indonesia policy rate": ["e_bi_chg", "e_bi_chg60"]}
SHORT = {"S1 S&P futures in Asian hours": "m_es_asia", "S2 call at 09:05": "o_gap"}
OPEN_FROM = pd.Timestamp("2025-01-01")
# The baseline is the model as it stood before this round (D-072), pinned here so a later change to predict.NIGHT
# cannot move it.
OLD_NIGHT = ["m_spx", "m_ndx", "m_eem", "m_eido", "m_vix", "m_usdidr", "m_dxy", "m_wti", "m_us10y"]


def base_cols(f: pd.DataFrame, when: str) -> list[str]:
    return [k for k in P.COMPACT + (OLD_NIGHT if when == "morning" else []) if k in f.columns]


def base_wf(f: pd.DataFrame, when: str) -> pd.DataFrame:
    return P.walk_forward(f, when, "next", cols=base_cols(f, when))
MARGIN = pd.Timedelta(minutes=30)  # every input must print at least this long before the decision


# ── sources ──────────────────────────────────────────────────
def sources() -> dict[str, Any]:
    y = pd.read_parquet(OUT / "yahoo_ohlc.parquet")
    today = pd.Timestamp("2026-12-09")
    y = y[(y["date"] < today) & y["close"].notna()]

    def one(sym: str) -> pd.DataFrame:
        return y[y["symbol"] == sym].drop_duplicates("date").set_index("date").sort_index()[["open", "close"]]

    b = pd.read_parquet(OUT / "bis_policy_id.parquet")
    bi = pd.Series(pd.to_numeric(b["OBS_VALUE"], errors="coerce").to_numpy(), index=pd.to_datetime(b["TIME_PERIOD"])).dropna().sort_index()
    jk = pd.read_parquet(OUT / "snap_outside_daily.parquet").reset_index()
    jk = jk[jk["symbol"] == "^JKSE"].drop_duplicates("date").set_index("date").sort_index()[["open", "close"]]
    jk.index = pd.DatetimeIndex(jk.index)
    off = pd.read_parquet(OUT / "snap_idx_index.parquet").drop_duplicates("date", keep="last").set_index("date")
    close = pd.to_numeric(off["close"], errors="coerce")
    close.index = pd.DatetimeIndex(close.index)
    return {"px": pd.read_parquet(OUT / "snap_predict_daily.parquet"), "close": close[close > 0].sort_index(),
            "asia": {s: one(s) for s in ASIA_OPEN}, "es": one("ES=F")["close"], "cpo": one("CPO=F")["close"], "bi": bi,
            "es1h": pd.read_parquet(OUT / "lse_sp500_1h.parquet").set_index("time").sort_index(), "jk": jk}


def utc(dates: Any, hhmm: str, tz: str) -> pd.DatetimeIndex:
    return (pd.DatetimeIndex(dates) + pd.Timedelta(f"{hhmm}:00")).tz_localize(tz, ambiguous="NaT", nonexistent="shift_forward").tz_convert("UTC")


def build(src: dict[str, Any]) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """The baseline frame plus every new column, and for each new column the UTC time its last input printed."""
    px = src["px"]
    f = P.features(px, src["close"])
    d = pd.DatetimeIndex(f.index)
    nxt = pd.DatetimeIndex(np.r_[d[1:].values, (d[-1] + pd.tseries.offsets.BDay(1)).to_datetime64()])  # T, as in features()
    seen: dict[str, pd.Series] = {}

    gaps, opens = [], []
    for sym, (tz, hhmm) in ASIA_OPEN.items():
        s = src["asia"][sym]
        gap = (s["open"] / s["close"].shift(1) - 1).reindex(nxt)  # only a bar dated exactly T
        gaps.append(gap.to_numpy())
        t = utc(nxt, hhmm, tz).tz_localize(None).values.astype("datetime64[s]")
        opens.append(np.where(gap.notna().to_numpy(), t, np.datetime64("NaT")).astype("datetime64[s]"))
    with np.errstate(all="ignore"):
        f["m_asia_open"] = np.nan_to_num(np.nanmean(np.array(gaps), axis=0))
    latest = np.array(opens).view("int64").max(axis=0).view("datetime64[s]")  # NaT is the smallest integer, so it never wins
    seen["m_asia_open"] = pd.Series(pd.DatetimeIndex(latest).tz_localize("UTC"), index=d)

    def night(s: pd.Series) -> tuple[np.ndarray, np.ndarray]:
        a, (b, when) = P._asof(s, d, strict=True)[0], P._asof(s, nxt, strict=True)
        return b / a - 1, when

    # PREREG amendment 1: the futures' premium over the cash index on the last US date, against its median on the
    # five US dates before (the first version, futures move minus cash move, carried yesterday's drift with a minus sign)
    basis = np.log(src["es"] / px["^GSPC"]).dropna()
    post, when = P._asof(basis - basis.shift(1).rolling(5).median(), nxt, strict=True)
    fresh = when != P._asof(basis, d, strict=True)[1]  # a US session finished between the evening and the morning
    f["m_es_post"] = np.where(fresh, np.nan_to_num(post), 0.0)
    seen["m_es_post"] = pd.Series(utc(pd.DatetimeIndex(when), "17:00", NY), index=d)

    cpo = src["cpo"]
    r5, when5 = P._asof(cpo.pct_change(5), d, strict=True)
    f["e_cpo_r5"] = r5
    seen["e_cpo_r5"] = pd.Series(utc(pd.DatetimeIndex(when5), "17:00", NY), index=d)
    m_cpo, whenc = night(cpo)
    f["m_cpo"] = m_cpo
    seen["m_cpo"] = pd.Series(utc(pd.DatetimeIndex(whenc), "17:00", NY), index=d)

    bi = src["bi"]
    rate, whenb = P._asof(bi, d, strict=False)  # a change dated D was announced that afternoon
    rate = pd.Series(rate, index=d)
    f["e_bi_chg"], f["e_bi_chg60"] = rate.diff().fillna(0.0), (rate - rate.shift(60)).fillna(0.0)
    seen["e_bi_chg"] = seen["e_bi_chg60"] = pd.Series(utc(pd.DatetimeIndex(whenb), "15:00", JKT), index=d)

    h = src["es1h"]
    start, end, hc = h.index, h.index + pd.Timedelta(hours=1), h["close"].to_numpy(float)
    spx_bar = pd.DatetimeIndex(P._asof(px["^GSPC"], nxt, strict=True)[1])  # the S&P bar m_spx ends on
    ref_t = utc(spx_bar, "16:00", NY)
    k = np.searchsorted(end.values, ref_t.tz_localize(None).values.astype(end.values.dtype), side="right") - 1
    ok = (k >= 0) & ((ref_t - end[np.clip(k, 0, None)]) <= pd.Timedelta(hours=3))
    ref = np.where(ok, hc[np.clip(k, 0, None)], np.nan)
    now_t = utc(nxt, "00:00", "UTC")
    j = start.get_indexer(now_t)
    now = np.where(j >= 0, hc[np.clip(j, 0, None)], np.nan)
    val = np.where(np.isfinite(now) & np.isfinite(ref), now / ref - 1, 0.0)  # no bar in Asian hours: no news
    inside = (nxt >= (start[0] + pd.Timedelta(days=1)).tz_localize(None).normalize()) & (nxt <= end[-1].tz_localize(None).normalize())
    f["m_es_asia"] = np.where(inside, val, np.nan)
    seen["m_es_asia"] = pd.Series(now_t + pd.Timedelta(hours=1), index=d).where(j >= 0)

    jk = src["jk"]
    og = (jk["open"].reindex(nxt).to_numpy() / jk["close"].reindex(d).to_numpy() - 1)
    f["o_gap"] = np.where(nxt >= OPEN_FROM, og, np.nan)
    seen["o_gap"] = pd.Series(utc(nxt, "09:00", JKT), index=d)
    f.attrs["nxt"] = nxt
    return f, seen


def columns(f: pd.DataFrame, when: str, group: str | None = None) -> list[str]:
    extra = [c for c in GROUPS.get(group or "", []) if when == "morning" or c.startswith("e_")]
    return base_cols(f, when) + extra


# ── measurement ──────────────────────────────────────────────
def pair(base: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    d = pd.DataFrame({"pb": base["p"], "pn": new["p"], "y": base["y"]}).dropna()
    d = d[d["y"] != 0]
    up = (d["y"] > 0).astype(float)
    d["up"], d["db"] = up, (d["pb"] - up) ** 2 - (d["pn"] - up) ** 2  # > 0: the new model is closer
    return d


def boot5(x: np.ndarray, block: int = 10, runs: int = 5000, seed: int = 7) -> float:
    rng = np.random.default_rng(seed)
    n = len(x)
    starts = rng.integers(0, n, size=(runs, int(np.ceil(n / block))))
    idx = ((starts[:, :, None] + np.arange(block)[None, None, :]) % n).reshape(runs, -1)[:, :n]
    return float(np.quantile(x[idx].mean(axis=1), 0.05))


def design_row(d: pd.DataFrame) -> dict[str, Any]:
    a, b = d[d.index < "2015-01-01"], d[d.index >= "2015-01-01"]
    row = {"n": len(d), "brier_base": float(((d["pb"] - d["up"]) ** 2).mean()), "dbrier": float(d["db"].mean()),
           "dbrier_2010_14": float(a["db"].mean()), "dbrier_2015_19": float(b["db"].mean()), "boot5": boot5(d["db"].to_numpy()),
           "hit_base": float(((d["pb"] > 0.5) == (d["up"] > 0)).mean()), "hit_new": float(((d["pn"] > 0.5) == (d["up"] > 0)).mean())}
    row["survives"] = bool(row["dbrier"] > 0 and row["dbrier_2010_14"] > 0 and row["dbrier_2015_19"] > 0 and row["boot5"] > 0)
    return row


def mcnemar(d: pd.DataFrame) -> dict[str, Any]:
    hb, hn = (d["pb"] > 0.5) == (d["up"] > 0), (d["pn"] > 0.5) == (d["up"] > 0)
    gain, loss = int((~hb & hn).sum()), int((hb & ~hn).sum())
    p = float(binomtest(gain, gain + loss, 0.5).pvalue) if gain + loss else 1.0
    return {"n": len(d), "hit_new": float(hn.mean()), "hit_base": float(hb.mean()), "always_up": float(d["up"].mean()),
            "base_wrong_new_right": gain, "base_right_new_wrong": loss, "p": p,
            "by_year": [{"year": int(y), "n": len(g), "hit_new": float(((g["pn"] > 0.5) == (g["up"] > 0)).mean()),
                         "hit_base": float(((g["pb"] > 0.5) == (g["up"] > 0)).mean()), "always_up": float(g["up"].mean())}
                        for y, g in d.groupby(d.index.year)],
            "gate": bool(p < 0.05 and gain > loss and hn.mean() > d["up"].mean())}


def logit(p: pd.Series) -> np.ndarray:
    q = np.clip(p.to_numpy(float), 1e-6, 1 - 1e-6)
    return np.log(q / (1 - q))


def short_rows(f: pd.DataFrame, col: str) -> pd.DataFrame:
    wf = base_wf(f, "morning")
    d = pd.DataFrame({"pb": wf["p"], "y": wf["y"], "x": f[col]}).dropna()
    return d[d["y"] != 0]


def second_stage(fit: pd.DataFrame, score: pd.DataFrame) -> pd.DataFrame:
    """p = logistic(a + b·logit(p_base) + c·z(feature)), fitted on `fit` only; returned for `score`."""
    mu, sd = fit["x"].mean(), fit["x"].std() or 1.0
    w = P._fit(np.c_[logit(fit["pb"]), np.clip((fit["x"] - mu) / sd, -5, 5)], (fit["y"] > 0).to_numpy(float), 0.02)
    z = np.c_[logit(score["pb"]), np.clip((score["x"] - mu) / sd, -5, 5), np.ones(len(score))] @ w
    out = score.assign(pn=1 / (1 + np.exp(-z)))
    out["up"] = (out["y"] > 0).astype(float)
    out["db"] = (out["pb"] - out["up"]) ** 2 - (out["pn"] - out["up"]) ** 2
    out.attrs["w"] = [float(v) for v in w]
    return out


# ── modes ────────────────────────────────────────────────────
def checks() -> None:
    src = sources()
    f, seen = build(src)
    d, nxt = pd.DatetimeIndex(f.index), f.attrs["nxt"]
    morning, evening = utc(nxt, "08:45", JKT), utc(d, "16:30", JKT)
    print("1. timing: the last input of each column against its decision time (UTC)")
    for col, t in seen.items():
        cut = evening if col.startswith("e_") else utc(nxt, "09:05", JKT) if col == "o_gap" else morning
        m = t.notna().to_numpy()
        slack = (cut[m] - pd.DatetimeIndex(t[m])).min()
        assert slack >= (pd.Timedelta(minutes=5) if col == "o_gap" else MARGIN), (col, slack)
        print(f"   {col:12s} rows {int(m.sum()):5d} smallest gap between the print and the decision: {slack}")

    print("2. future-proof: sources changed after session k must not move earlier rows")
    rng = np.random.default_rng(3)

    def bump(v: Any, keep: np.ndarray) -> Any:  # each row where `keep` is False gets its own factor, so ratios move too
        return v.mul(np.where(keep, 1.0, rng.uniform(1.2, 1.8, len(v))), axis=0)

    for k in (len(d) - 60, len(d) - 400, len(d) - 1500):
        dk = d[k]
        late = {**src, "asia": {s: bump(v, v.index <= dk) for s, v in src["asia"].items()},
                "es": bump(src["es"], src["es"].index < dk), "cpo": bump(src["cpo"], src["cpo"].index < dk),
                "bi": src["bi"].where(src["bi"].index <= dk, src["bi"] + 1.0), "jk": bump(src["jk"], src["jk"].index <= dk)}
        h = src["es1h"]
        cut = utc([dk], "08:45", JKT)[0]  # the morning decision of session k itself
        late["es1h"] = bump(h, (h.index + pd.Timedelta(hours=1)) <= cut)
        g, _ = build(late)
        for col in [c for v in GROUPS.values() for c in v] + list(SHORT.values()):
            upto = d[k] if col.startswith("e_") else d[k - 1]
            a, b = f.loc[:upto, col], g.loc[:upto, col]
            assert np.allclose(a.fillna(-9), b.fillna(-9)), col
            moved = int((~np.isclose(f[col].fillna(-9), g[col].fillna(-9))).sum())
            print(f"   cut {dk.date()} {col:12s} rows up to {upto.date()} unchanged; {moved} later rows moved")

    fd = f[f.index < P.TEST_FROM]
    print("3. shuffled dates (design rows only): the rule must not pass a group whose rows are permuted")
    rng = np.random.default_rng(7)
    for when in ("morning", "evening"):
        base = base_wf(fd, when)
        for group, cols in GROUPS.items():
            use = [c for c in cols if when == "morning" or c.startswith("e_")]
            if not use:
                continue
            sh = fd.copy()
            sh[use] = sh[use].to_numpy()[rng.permutation(len(sh))]
            row = design_row(pair(base, P.walk_forward(sh, when, "next", cols=base_cols(sh, when) + use)))
            assert not row["survives"], (when, group)
            print(f"   {when:7s} {group:36s} dBrier {row['dbrier']:+.5f} boot5 {row['boot5']:+.5f} survives {row['survives']}")

    print("4. planted signal (design rows only): found when planted on the column, not when planted on the next session's value")
    noise = np.random.default_rng(0).normal(0, 0.006, len(fd))
    for group, cols in GROUPS.items():
        for col in cols:
            x = fd[col].fillna(0)
            fake = fd.copy()
            fake["y_next"] = 0.004 * np.sign(x) + noise
            wf = P.walk_forward(fake, "morning", "next", cols=base_cols(fake, "morning") + [col]).dropna()
            wf = wf[(x.reindex(wf.index) != 0).to_numpy()]  # days without the driver carry no planted signal to find
            hit = float(((wf["p"] > 0.5) == (wf["y"] > 0)).mean())
            fake["y_next"] = 0.004 * np.sign(x.shift(-1).fillna(0)) + noise
            wf2 = P.walk_forward(fake, "morning", "next", cols=base_cols(fake, "morning") + [col]).dropna()
            wf2 = wf2[(x.shift(-1).reindex(wf2.index).fillna(0) != 0).to_numpy()]
            hit2 = float(((wf2["p"] > 0.5) == (wf2["y"] > 0)).mean())
            auto = float(np.corrcoef(x.iloc[:-1], x.shift(-1).iloc[:-1])[0, 1])
            print(f"   {col:12s} planted: hit {hit:.3f} on {len(wf)} days | planted one session ahead: hit {hit2:.3f} (the column's own lag-1 correlation {auto:+.2f})")
            assert hit > 0.60 or len(wf) < 200, col  # under 200 driver days the hit rate is printed, not asserted
            if abs(auto) < 0.2 and len(wf2) >= 200:  # an overlapping column predicts its own next value honestly; check 2 covers those
                assert hit2 < 0.56, col
    print("all checks passed")


def design() -> None:
    f, _ = build(sources())
    fd = f[f.index < P.TEST_FROM]  # nothing dated 2020 or later enters this run
    out: dict[str, Any] = {"rows": len(fd), "to": fd.index[-1].date().isoformat(), "full": {}, "short": {}}
    for when in ("morning", "evening"):
        base = base_wf(fd, when)
        for group in GROUPS:
            cols = columns(fd, when, group)
            if cols == base_cols(fd, when):
                continue
            row = design_row(pair(base, P.walk_forward(fd, when, "next", cols=cols)))
            out["full"][f"{when}|{group}"] = row
            print(f"{when:7s} {group:36s} n {row['n']} dBrier {row['dbrier']:+.5f} (2010-14 {row['dbrier_2010_14']:+.5f}, 2015-19 {row['dbrier_2015_19']:+.5f}) "
                  f"boot5 {row['boot5']:+.5f} hit {row['hit_base']:.3f} -> {row['hit_new']:.3f} survives {row['survives']}")
    for group, col in SHORT.items():
        d = short_rows(f, col)
        n60 = int(0.6 * len(d))
        des = d.iloc[:n60]
        half = n60 // 2
        s = second_stage(des.iloc[:half], des.iloc[half:])
        row = {"sessions": len(d), "design": n60, "design_from": des.index[0].date().isoformat(), "design_to": des.index[-1].date().isoformat(),
               "scored": len(s), "dbrier": float(s["db"].mean()), "boot5": boot5(s["db"].to_numpy()),
               "hit_base": float(((s["pb"] > 0.5) == (s["up"] > 0)).mean()), "hit_new": float(((s["pn"] > 0.5) == (s["up"] > 0)).mean()),
               "always_up": float(s["up"].mean()), "weights": s.attrs["w"]}
        row["survives"] = bool(row["dbrier"] > 0 and row["boot5"] > 0)
        out["short"][group] = row
        print(f"short   {group:36s} design {row['design_from']} to {row['design_to']} ({n60} of {len(d)}), scored on its second half ({len(s)}): "
              f"dBrier {row['dbrier']:+.5f} boot5 {row['boot5']:+.5f} hit {row['hit_base']:.3f} -> {row['hit_new']:.3f} (always up {row['always_up']:.3f}) survives {row['survives']}")
    (HERE / "design.json").write_text(json.dumps(out, indent=1))


def test() -> None:
    path = HERE / "test.json"
    if path.exists():
        raise SystemExit("test.json exists: the test was read once already")
    des = json.loads((HERE / "design.json").read_text())
    f, _ = build(sources())
    out: dict[str, Any] = {"read_at": pd.Timestamp.now(tz=JKT).isoformat(), "full": {}, "short": {}}
    for when in ("morning", "evening"):
        keep = [k.split("|")[1] for k, v in des["full"].items() if k.startswith(when) and v["survives"]]
        if not keep:
            out["full"][when] = {"survivors": [], "gate": False, "note": "nothing reached the test"}
            print(f"{when}: no group survived the design period; the test period was not read")
            continue
        cols = base_cols(f, when) + [c for g in keep for c in GROUPS[g] if when == "morning" or c.startswith("e_")]
        d = pair(base_wf(f, when), P.walk_forward(f, when, "next", cols=cols))
        res = mcnemar(d[d.index >= P.TEST_FROM])
        out["full"][when] = {"survivors": keep, "columns": cols, **res}
        print(when, keep, {k: v for k, v in res.items() if k != "by_year"})
        for y in res["by_year"]:
            print("   ", y)
    for group, col in SHORT.items():
        if not des["short"][group]["survives"]:
            out["short"][group] = {"gate": False, "note": "did not survive its design 60%; its test 40% was not read"}
            print(f"{group}: did not survive its design 60%; its test 40% was not read")
            continue
        d = short_rows(f, col)
        n60 = int(0.6 * len(d))
        s = second_stage(d.iloc[:n60], d.iloc[n60:])
        res = mcnemar(s)
        out["short"][group] = {"test_from": s.index[0].date().isoformat(), "test_to": s.index[-1].date().isoformat(), "weights": s.attrs["w"], **res}
        print(group, out["short"][group]["test_from"], "to", out["short"][group]["test_to"], {k: v for k, v in res.items() if k != "by_year"})
        for y in res["by_year"]:
            print("   ", y)
    path.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"checks": checks, "design": design, "test": test}[sys.argv[1]]()
