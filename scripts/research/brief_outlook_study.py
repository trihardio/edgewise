"""IHSG outlook study: reproduces every table in vault/40-Backtests/2026-11-25 IDX Brief outlook study.md.

    .venv/bin/python scripts/research/brief_outlook_study.py

Reads the cached brief data only (data/cache/brief, no downloads). Two decision moments: 16:30 Jakarta on day D and
08:45 Jakarta before session D+1. Every feature comes from brief/outlook.frame(), which uses the brief's no-lookahead
primitives (data.known_at, data.decision_time). In-sample 2022-06-01..2025-05-31 is split in halves; out-of-sample
(2025-06-01 on) was already looked at once by D-038, so its figures here are a second look.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.stats import norm

from edgewise.brief import build, data, outlook

warnings.filterwarnings("ignore")
PERIODS = {"IS-1": ("2022-06-01", "2023-11-30"), "IS-2": ("2023-12-01", "2025-05-31"), "IS": ("2022-06-01", "2025-05-31"),
           "OOS": ("2025-06-01", "2099-01-01")}
SHOW = ("IS-1", "IS-2", "IS", "OOS")


def per(idx: pd.DatetimeIndex, name: str) -> np.ndarray:
    lo, hi = PERIODS[name]
    return np.asarray((idx >= lo) & (idx <= hi))


def md(df: pd.DataFrame, floatfmt: str = "{:.3g}") -> str:
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join([df.index.name or ""] + cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for k, r in df.iterrows():
        cells = [("" if pd.isna(v) else floatfmt.format(v)) if isinstance(v, (float, np.floating)) else str(v) for v in r]
        out.append("| " + " | ".join([str(k)] + cells) + " |")
    return "\n".join(out)


# ── 0. bar sanity ──────────────────────────────────────────────────────────────────────────────────
def sanity(ctx: build.Context) -> None:
    print("\n## 0. Bar sanity\n")
    ix = ctx.index
    prev = ix["close"].shift(1)
    t = pd.DataFrame({
        "sessions": ix["close"].groupby(ix.index.year).size(),
        "close missing": ix["close"].isna().groupby(ix.index.year).sum(),
        "high = low": (ix["high"] == ix["low"]).groupby(ix.index.year).sum(),
        "open = prior close": pd.Series(np.isclose(ix["open"], prev, rtol=1e-6), index=ix.index).groupby(ix.index.year).sum(),
        "open outside high-low": ((ix["open"] > ix["high"] * 1.0001) | (ix["open"] < ix["low"] * 0.9999))
        .groupby(ix.index.year).sum()})
    t.index.name = "IHSG (year)"
    print(md(t, "{:.0f}"))
    s = pd.read_parquet(data.CACHE / "idx_official.parquet", columns=["date", "open", "volume"])
    s = s[pd.to_numeric(s["volume"], errors="coerce") > 0]
    has = (pd.to_numeric(s["open"], errors="coerce") > 0).groupby(pd.DatetimeIndex(s["date"]).to_period("M")).mean()
    has = has[(has.index >= pd.Period("2024-07", "M")) & (has.index <= pd.Period("2025-03", "M"))]
    print("\nShare of traded stocks with an exchange opening price (pre-opening auction), by month:\n")
    print(md((100 * has).round(1).to_frame("% with open").rename_axis("month"), "{:.1f}"))
    out = data.outside().sort_values(["symbol", "date"])
    pc = out.groupby("symbol")["close"].shift(1)
    out["y"] = pd.DatetimeIndex(out["date"]).year
    out["stale"] = out.groupby("symbol")["close"].diff() == 0
    out["zero"] = (out[["open", "high", "low", "close"]] <= 0).any(axis=1)
    out["open=prev"] = np.isclose(out["open"], pc, rtol=1e-7)
    g = out.groupby("symbol").agg(bars=("close", "size"), first=("date", "min"), last=("date", "max"),
                                  stale_close=("stale", "sum"), zero=("zero", "sum"), open_eq_prev=("open=prev", "sum"))
    g["first"], g["last"] = g["first"].astype(str).str[:10], g["last"].astype(str).str[:10]
    g.index.name = "outside symbol"
    print("\nOutside markets (whole cache): bars, unchanged closes, zero prices, open = prior close\n")
    print(md(g, "{:.0f}"))


# ── 1. range bands ─────────────────────────────────────────────────────────────────────────────────
def ito(f: pd.DataFrame, i: int, sig: str, levels=(0.5, 0.8)) -> dict[str, float] | None:
    """Lognormal step (Ito): log move ~ N(-s^2/2, s^2); the day's extreme by the reflection principle
    P(max > a) = 2(1 - Phi(a/s)), so a side tail q sits at z = Phi^-1(1 - q/2)."""
    s, c = float(f[sig].iat[i]), float(f["close"].iat[i])
    if not np.isfinite(s) or s <= 0:
        return None
    out = {}
    for b in levels:
        z = norm.ppf(1 - (1 - b) / 4)
        out[f"low{int(b * 100)}"] = c * np.exp(-s * s / 2 - z * s)
        out[f"high{int(b * 100)}"] = c * np.exp(-s * s / 2 + z * s)
    return out


def score_bands(f: pd.DataFrame, b: pd.DataFrame, rows: np.ndarray) -> dict[str, float]:
    x = f[rows]
    bb = b[rows]
    ok = x["y_lo"].notna() & bb["low80"].notna()
    x, bb = x[ok], bb[ok]
    lo, hi, c = (1 + x["y_lo"]) * x["close"], (1 + x["y_hi"]) * x["close"], x["close"]
    r = {"n": len(x)}
    for lv in (50, 80):
        q = (100 - lv) / 200
        L, H = bb[f"low{lv}"], bb[f"high{lv}"]
        r[f"held{lv}%"] = 100 * float(((lo >= L) & (hi <= H)).mean())
        r[f"width{lv}%"] = 100 * float(((H - L) / c).mean())
        # pinball (quantile) loss of the two bounds, in basis points of the close: lower = sharper and calibrated
        pl = np.maximum(q * (lo - L), (q - 1) * (lo - L)) + np.maximum((1 - q) * (hi - H), -q * (hi - H))
        r[f"loss{lv}bp"] = 1e4 * float((pl / c).mean())
    return r


def range_study(ctx: build.Context, f: pd.DataFrame) -> None:
    print("\n## 1. Next-session range: coverage (both low and high inside), mean width, pinball loss\n")
    n = len(f)
    methods: dict[str, pd.DataFrame] = {}
    cur = ctx.bands.rename(columns=lambda k: k)
    methods["ATR empirical (current brief)"] = cur[["low50", "high50", "low80", "high80"]]

    def run(fn) -> pd.DataFrame:
        return pd.DataFrame([fn(i) or {} for i in range(n)], index=f.index).reindex(
            columns=["low50", "high50", "low80", "high80"])

    for sig in ("sig_atr", "sig_close_to_close", "sig_ewma", "sig_parkinson", "sig_garman_klass", "sig_yang_zhang"):
        methods[f"{sig[4:]} empirical"] = run(lambda i, s=sig: outlook.bands(f, i, s))
    for sig in ("sig_close_to_close", "sig_ewma", "sig_parkinson"):
        methods[f"{sig[4:]} Ito (lognormal, no fit)"] = run(lambda i, s=sig: ito(f, i, s))
    vb = pd.cut(f["vix_level"], [0, 19.99, 25.99, 999], labels=["VIX<20", "VIX20-25", "VIX26+"])

    def cond(i: int, sig: str, key: pd.Series) -> dict | None:
        k = key.iat[i]
        got = outlook.bands(f, i, sig, mask=key == k) if pd.notna(k) else None
        return got or outlook.bands(f, i, sig)

    methods["atr empirical, by VIX bucket (16:30)"] = run(lambda i: cond(i, "sig_atr", vb))
    night = f["m_spx"].where(f["m_spx"] != 0)  # 0 = no US session that night: unconditional band
    nb = pd.cut(night, [-9, -0.01, -0.0025, 0.0025, 0.01, 9], labels=["<-1", "-1..-.25", "flat", ".25..1", ">1"])
    ab = pd.cut(night.abs(), [-1, 0.005, 0.015, 9], labels=["<0.5", "0.5-1.5", ">1.5"])
    methods["atr empirical, by S&P night bucket (08:45)"] = run(lambda i: cond(i, "sig_atr", nb))
    methods["atr empirical, by abs S&P night (08:45)"] = run(lambda i: cond(i, "sig_atr", ab))
    for p in SHOW:
        rows = per(f.index, p)
        t = pd.DataFrame({k: score_bands(f, b, rows) for k, b in methods.items()}).T
        t.index.name = f"{p} ({PERIODS[p][0]} to {min(PERIODS[p][1], str(f.index[-2].date()))})"
        print(md(t, "{:.1f}"), "\n")
    # same rows only: GK and YZ exist from 2025 (open fix), so compare everything on their rows
    common = methods["yang_zhang empirical"]["low80"].notna().to_numpy() & per(f.index, "OOS")
    t = pd.DataFrame({k: score_bands(f, b, common) for k, b in methods.items()}).T
    t.index.name = "OOS, only sessions where every method has a band"
    print(md(t, "{:.1f}"), "\n")
    globals()["_methods"] = methods


# ── 2. single features ─────────────────────────────────────────────────────────────────────────────
CLOSE_FEATS = ["ret1", "ret5", "d20", "d50", "sig_parkinson", "vol_rank", "adv_share", "above20_share", "foreign",
               "foreign5", "foreign20", "foreign_z", "spx", "ndx", "dji", "eido", "vix", "vix_level", "tnx", "dxy", "gold",
               "wti", "copper", "usdidr", "btc", "nikkei", "hsi", "shanghai"]
MORNING_FEATS = ["m_spx", "m_ndx", "m_dji", "m_eido", "m_eido_resid", "m_vix", "m_vix_level", "m_tnx", "m_dxy", "m_gold",
                 "m_wti", "m_copper", "m_usdidr", "m_btc"]
CENTRED = {"vix_level": None, "m_vix_level": None, "sig_parkinson": None, "vol_rank": 0.5, "adv_share": 0.5,
           "above20_share": 0.5}  # no natural zero: split at the past 250 sessions' median (None) or a fixed centre


def centre(f: pd.DataFrame, k: str) -> pd.Series:
    if k not in CENTRED:
        return f[k]
    c = CENTRED[k]
    return f[k] - (f[k].shift(1).rolling(250, min_periods=120).median() if c is None else c)


def single(f: pd.DataFrame, feats: list[str], target: str, label: str, hits: bool = True) -> pd.DataFrame:
    rows = []
    y = f[target]
    for k in feats:
        x = centre(f, k)
        r = {"feature": k}
        ic_is = x[per(f.index, "IS")].corr(y[per(f.index, "IS")], method="spearman")
        pol = 1.0 if (ic_is if np.isfinite(ic_is) else 0) >= 0 else -1.0
        signs = []
        for p in ("IS-1", "IS-2", "OOS"):
            m = per(f.index, p) & x.notna().to_numpy() & y.notna().to_numpy() & (x != 0).to_numpy()
            n = int(m.sum())
            ic = x[m].corr(y[m], method="spearman") if n > 20 else np.nan
            hit = float((np.sign(pol * x[m]) == np.sign(y[m])).mean()) if n else np.nan
            r[f"{p} n"], r[f"{p} IC"] = n, ic
            if hits:  # a sign hit rate means nothing for a size target
                r[f"{p} hit%"] = 100 * hit
            signs.append(np.sign(ic) if np.isfinite(ic) else 0)
        n_is = r["IS-1 n"] + r["IS-2 n"]
        t_is = ic_is * np.sqrt(n_is) if np.isfinite(ic_is) else 0
        r["IS t"] = t_is
        r["holds"] = "yes" if (abs(t_is) >= 2 and len(set(signs)) == 1 and signs[0] != 0) else ""
        rows.append(r)
    t = pd.DataFrame(rows).set_index("feature")
    t.index.name = label
    return t


def baselines(f: pd.DataFrame) -> None:
    print("\n## 2. Baselines\n")
    rows = {}
    for p in SHOW:
        m = per(f.index, p)
        x = f[m]
        rows[p] = {"sessions (close-to-close)": x["y_cc"].notna().sum(), "up close %": 100 * (x["y_cc"] > 0).mean(),
                   "avg move %": 100 * x["y_cc"].mean(), "avg abs move %": 100 * x["y_cc"].abs().mean(),
                   "sessions with a real open": x["y_oc"].notna().sum(),
                   "open-to-close up %": 100 * (x["y_oc"][x["y_oc"].notna()] > 0).mean(),
                   "gap up %": 100 * (x["y_gap"][x["y_gap"].notna()] > 0).mean(),
                   "avg abs gap %": 100 * x["y_gap"].abs().mean(), "avg open-to-close %": 100 * x["y_oc"].mean()}
    t = pd.DataFrame(rows).T
    t.index.name = "period"
    print(md(t, "{:.2f}"))


# ── 3. walk-forward combined model ─────────────────────────────────────────────────────────────────
def walk_forward(f: pd.DataFrame, feats: list[str], target: str, alpha: float = 50.0, start: str = "2022-06-01",
                 min_train: int = 120) -> pd.Series:
    """Ridge on features standardised with the training rows' own mean and sd; refit on the first session of each month
    with every session whose outcome was final before it (expanding window). Returns the prediction per session."""
    X = pd.concat([centre(f, k) for k in feats], axis=1)
    X.columns = feats
    y = f[target]
    pred = pd.Series(np.nan, index=f.index)
    months = f.index.to_period("M")
    first = [i for i in range(1, len(f)) if months[i] != months[i - 1] and f.index[i] >= pd.Timestamp(start)]
    for a, i in enumerate(first):
        j = first[a + 1] if a + 1 < len(first) else len(f)
        tr, ty = X.iloc[:i], y.iloc[:i]  # row i-1's outcome is session i's close, final at i's 16:15
        ok = ty.notna() & (tr.notna().sum(axis=1) >= len(feats) // 2)
        tr, ty = tr[ok], ty[ok]
        if len(tr) < min_train:
            continue
        mu, sd = tr.mean(), tr.std().replace(0, np.nan)
        Z = ((tr - mu) / sd).fillna(0).to_numpy()
        yc = (ty - ty.mean()).to_numpy()
        w = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ yc)
        Zt = ((X.iloc[i:j] - mu) / sd).fillna(0).to_numpy()
        pred.iloc[i:j] = Zt @ w + ty.mean()
    return pred


def model_table(f: pd.DataFrame) -> None:
    print("\n## 4. Walk-forward combined models (ridge, monthly refit, expanding window)\n")
    specs = [("16:30 set -> close-to-close", CLOSE_FEATS, "y_cc", "2022-06-01"),
             ("08:45 set (16:30 + US night) -> close-to-close", CLOSE_FEATS + MORNING_FEATS, "y_cc", "2022-06-01"),
             ("08:45 set -> gap (2025 on)", CLOSE_FEATS + MORNING_FEATS, "y_gap", "2025-01-01"),
             ("08:45 set -> open-to-close (2025 on)", CLOSE_FEATS + MORNING_FEATS, "y_oc", "2025-01-01")]
    rows = []
    for name, feats, tgt, start in specs:
        p = walk_forward(f, feats, tgt, start=start, min_train=60 if tgt != "y_cc" else 120)
        for per_name in SHOW:
            m = per(f.index, per_name) & p.notna().to_numpy() & f[tgt].notna().to_numpy()
            if m.sum() == 0:
                continue
            y, q = f[tgt][m], p[m]
            conf = q.abs() >= q.abs().median()
            rows.append({"model": name, "period": per_name, "n": int(m.sum()),
                         "hit %": 100 * float((np.sign(q) == np.sign(y)).mean()),
                         "always-up %": 100 * float((y > 0).mean()),
                         "confident half hit %": 100 * float((np.sign(q[conf]) == np.sign(y[conf])).mean()),
                         "IC": q.corr(y, method="spearman"), "R2 oos %": 100 * (1 - ((y - q) ** 2).sum() / ((y - y.mean()) ** 2).sum())})
        globals().setdefault("_preds", {})[name] = p
    # the plain rules for comparison
    for name, x, tgt in (("rule: follow S&P night sign", f["m_spx"], "y_cc"), ("rule: follow S&P night sign", f["m_spx"], "y_gap"),
                         ("rule: follow S&P night sign", f["m_spx"], "y_oc"), ("rule: follow EIDO residual sign", f["m_eido_resid"], "y_gap"),
                         ("rule: follow EIDO residual sign", f["m_eido_resid"], "y_oc")):
        for per_name in SHOW:
            m = per(f.index, per_name) & x.notna().to_numpy() & (x != 0).to_numpy() & f[tgt].notna().to_numpy()
            if m.sum() == 0:
                continue
            y = f[tgt][m]
            rows.append({"model": f"{name} -> {tgt[2:]}", "period": per_name, "n": int(m.sum()),
                         "hit %": 100 * float((np.sign(x[m]) == np.sign(y)).mean()), "always-up %": 100 * float((y > 0).mean()),
                         "IC": x[m].corr(y, method="spearman")})
    t = pd.DataFrame(rows).set_index("model")
    print(md(t, "{:.3g}"))


# ── 5. conditional tables (what the view shows) ────────────────────────────────────────────────────
def conditions(f: pd.DataFrame) -> None:
    print("\n## 5. Conditions at 16:30, next session close-to-close (pre-registered list in outlook.CONDITIONS)\n")
    rows = []
    for key, words, fn in outlook.CONDITIONS:
        m_all = fn(f).fillna(False).astype(bool)
        for p in SHOW:
            m = per(f.index, p) & f["y_cc"].notna().to_numpy()
            y, c = f["y_cc"][m], m_all[m]
            rows.append({"condition": words, "period": p, "n": int(c.sum()), "up %": 100 * float((y[c] > 0).mean()) if c.sum() else np.nan,
                         "base up %": 100 * float((y > 0).mean()), "avg %": 100 * float(y[c].mean()) if c.sum() else np.nan,
                         "base avg %": 100 * float(y.mean()), "avg abs move %": 100 * float(y[c].abs().mean()) if c.sum() else np.nan,
                         "base abs move %": 100 * float(y.abs().mean())})
    print(md(pd.DataFrame(rows).set_index("condition"), "{:.3g}"))


# ── 4b. equal-weight night scores (no fitted weights) ──────────────────────────────────────────────
NIGHT_IS = {"m_spx": 1, "m_eido_resid": 1, "m_vix": -1, "m_tnx": -1, "m_dxy": -1, "m_gold": 1, "m_wti": 1, "m_btc": 1}
NIGHT_5 = {"m_spx": 1, "m_eido_resid": 1, "m_vix": -1, "m_dxy": -1, "m_btc": 1}


def night_score(f: pd.DataFrame, parts: dict[str, int]) -> pd.Series:
    z = []
    for k, sgn in parts.items():
        x = f[k]
        past = x.shift(1).expanding(120)
        z.append(sgn * (x - past.mean()) / past.std())
    return pd.concat(z, axis=1).mean(axis=1)


def night_scores(f: pd.DataFrame) -> None:
    print("\n## 4b. Equal-weight night scores: sign of the mean z-score of the night's moves\n")
    print("IS-selected: every 08:45 feature with |IS t| >= 2 and the same IC sign in both in-sample halves (S&P stands "
          "for Nasdaq and Dow; EIDO's residual for EIDO). Five-part: picked AFTER the out-of-sample signs were seen "
          "(gold, WTI and the 10-year dropped because they flipped there), so its OOS figure is contaminated.\n")
    rows = []
    for name, parts in (("IS-selected (8 parts)", NIGHT_IS), ("five-part (contaminated)", NIGHT_5)):
        s = night_score(f, parts)
        for tgt in ("y_cc", "y_gap", "y_oc"):
            for p in ("IS-1", "IS-2", "OOS"):
                m = per(f.index, p) & s.notna().to_numpy() & f[tgt].notna().to_numpy()
                if m.sum() == 0:
                    continue
                x, y = s[m], f[tgt][m]
                rows.append({"score": name, "target": tgt[2:], "period": p, "n": int(m.sum()),
                             "hit %": 100 * float((np.sign(x) == np.sign(y)).mean()),
                             "always-up %": 100 * float((y > 0).mean()), "IC": x.corr(y, method="spearman")})
    print(md(pd.DataFrame(rows).set_index("score"), "{:.3g}"))


# ── 6. the morning table and the open habit ────────────────────────────────────────────────────────
def morning(f: pd.DataFrame) -> None:
    print("\n## 6. After each kind of S&P 500 night (08:45): close-to-close, gap and open-to-close\n")
    nb = pd.cut(f["m_spx"].where(f["m_spx"] != 0), [-9, -0.01, -0.0025, 0.0025, 0.01, 9],
                labels=["falls 1%+", "falls 0.25-1%", "flat (0.25%)", "rises 0.25-1%", "rises 1%+"])
    for p in ("IS", "OOS"):
        m = per(f.index, p)
        x = f[m]
        g = x.groupby(nb[m], observed=False)
        t = pd.DataFrame({"n": g["y_cc"].count(), "up %": g["y_cc"].apply(lambda s: 100 * (s.dropna() > 0).mean()),
                          "avg %": 100 * g["y_cc"].mean(), "n with open": g["y_oc"].count(),
                          "avg gap %": 100 * g["y_gap"].mean(),
                          "open-to-close up %": g["y_oc"].apply(lambda s: 100 * (s.dropna() > 0).mean()),
                          "avg open-to-close %": 100 * g["y_oc"].mean()})
        t.index.name = f"{p}: S&P 500 night"
        print(md(t, "{:.3g}"), "\n")
    print("Open habit (sessions with a real composite open, 2025 on):\n")
    rows = {}
    for p in ("IS-2", "OOS"):
        m = per(f.index, p) & f["y_oc"].notna().to_numpy()
        x = f[m]
        rows[p] = {"n": len(x), "gap up %": 100 * (x["y_gap"] > 0).mean(), "avg gap %": 100 * x["y_gap"].mean(),
                   "open-to-close up %": 100 * (x["y_oc"] > 0).mean(), "avg open-to-close %": 100 * x["y_oc"].mean()}
    t = pd.DataFrame(rows).T
    t.index.name = "period"
    print(md(t, "{:.3g}"))


def weekdays(f: pd.DataFrame) -> None:
    print("\n## 7. Next session's weekday, close-to-close up rate\n")
    nxt = pd.Series(np.r_[f.index[1:].dayofweek, -1], index=f.index)
    rows = {}
    for p in ("IS-1", "IS-2", "OOS"):
        m = per(f.index, p) & f["y_cc"].notna().to_numpy()
        g = f["y_cc"][m].groupby(nxt[m])
        rows[p + " up %"] = 100 * g.apply(lambda s: (s > 0).mean())
        rows[p + " n"] = g.size()
    t = pd.DataFrame(rows)
    t.index = [["Mon", "Tue", "Wed", "Thu", "Fri"][k] for k in t.index]
    t.index.name = "next session"
    print(md(t, "{:.3g}"))


def main() -> None:
    ctx = build.Context.load()
    f = outlook.frame(ctx)
    print(f"# IHSG outlook study: {len(f)} sessions, {f.index[0].date()} to {f.index[-1].date()}")
    sanity(ctx)
    range_study(ctx, f)
    baselines(f)
    print("\n## 3. Single features: Spearman IC and sign hit rate per period (polarity from the full in-sample IC)\n")
    feats_tried = len(CLOSE_FEATS) + len(MORNING_FEATS)
    print(f"Features tried: {len(CLOSE_FEATS)} at 16:30 and {len(MORNING_FEATS)} at 08:45 ({feats_tried}), each against "
          "4 targets. 'holds' = |IS t| >= 2 and the same IC sign in IS-1, IS-2 and OOS.\n")
    for tgt, label in (("y_cc", "close-to-close"), ("y_oc", "open-to-close (2025 on)"), ("y_gap", "gap (2025 on)")):
        print(f"\n### Target: next session {label}\n")
        print(md(single(f, CLOSE_FEATS + MORNING_FEATS, tgt, "feature"), "{:.3g}"))
    f["y_abs"] = f["y_cc"].abs()
    print("\n### Target: next session size of move |close-to-close|\n")
    print(md(single(f, CLOSE_FEATS + MORNING_FEATS, "y_abs", "feature", hits=False), "{:.3g}"))
    model_table(f)
    night_scores(f)
    conditions(f)
    morning(f)
    weekdays(f)


if __name__ == "__main__":
    main()
