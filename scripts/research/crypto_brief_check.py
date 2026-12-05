"""How did the crypto brief's verdicts do? Runs src/edgewise/brief/crypto.py's checks for EVERY past day and measures what came next.

Same code as the live brief: `btc_checks`, `alt_checks`, `group_votes`, `verdict` run over the whole history in one pass
(every check is causal: a day's row uses only bars closed by that day). Nothing is tuned: the thresholds are the fixed ones
in config/crypto_brief.yaml, and the two periods (up to the end of 2022, and 2023 onwards) were fixed before the run, so the
second period is a stability check, not a tuned out-of-sample test.

Entry is the NEXT day's open after the verdict. Return k = close of day t+k / open of day t+1 - 1, for k = 7 and 30.
- BTC: Binance spot BTCUSDT daily bars (data.binance.vision archive, cached by scripts/research/crypto_pit_data.py).
- Alts: an equal-weight basket of the 50 most traded coins except BTC, point-in-time (each month's list is ranked from the
  30 days BEFORE it, delisted coins included; crypto_pit_data.pit_members). The basket is bought at t+1 open and held, no
  rebalance; a coin that is delisted before the exit is closed at its last close; a coin with no bar at t+1 is skipped.
  If the point-in-time bars are not on disk the script falls back to today's top 50 and says so (survivorship bias).
- Funding: Binance USDT-M BTCUSDT settlements from the archive, from 2020-01-01. Fear & Greed: alternative.me, from 2018-02-01.
  Before those dates the two checks are null and their groups do not vote.

Per verdict (bull / bear / mixed) and period: days, runs (unbroken stretches of that verdict; daily windows overlap, so
runs is the honest sample size), mean next-7 and next-30-day return, and the share of windows that ended up. The baseline is
every day of the same period that has a verdict. Also printed: run-start returns and coverage of each check.

Usage:
  .venv/bin/python -I scripts/research/crypto_brief_check.py            # print
  .venv/bin/python -I scripts/research/crypto_brief_check.py --write    # also rewrite `evidence` in config/crypto_brief.yaml
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from edgewise.brief import crypto

PERIODS = {"to 2022": (pd.Timestamp("2000-01-01", tz="UTC"), pd.Timestamp("2022-12-31", tz="UTC")),
           "2023 on": (pd.Timestamp("2023-01-01", tz="UTC"), pd.Timestamp("2100-01-01", tz="UTC"))}
VERDICTS = ("bull", "bear", "mixed")
TOP = 50


def pit_alts() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, bool]:
    """(opens, closes, member mask, survivorship) for the alt basket; closes also hold BTCUSDT and ETHUSDT."""
    import crypto_pit_data as cpd

    have = len(list((cpd.CACHE / "spot_1d").glob("*.parquet"))) if (cpd.CACHE / "spot_1d").exists() else 0
    if have >= 100:
        lists = {m: [s for s in syms if s != "BTCUSDT"][:TOP] for m, syms in cpd.pit_members(TOP + 1).items()}
        names = sorted({s for v in lists.values() for s in v} | {"BTCUSDT", "ETHUSDT"})
        bars = {s: cpd.load(s, "1d") for s in names}
        bars = {s: b for s, b in bars.items() if b is not None and len(b)}
        surv = False
    else:  # fallback: today's top 50 (survivorship bias), bars from Binance
        from edgewise.data import crypto_universe, market

        top = [r["symbol"].partition(":")[2] for r in crypto_universe.top(TOP + 1) if r["base"] != "BTC"][:TOP]
        names = sorted(set(top) | {"BTCUSDT", "ETHUSDT"})
        bars = {s: market.load_ohlcv(f"BINANCE:{s}", "1d", start="2017-08-17") for s in names}
        lists, surv = None, True
    idx = pd.date_range(min(b.index[0] for b in bars.values()), max(b.index[-1] for b in bars.values()), freq="D")
    opens = pd.DataFrame({s: b["open"] for s, b in bars.items()}).reindex(idx)
    closes = pd.DataFrame({s: b["close"] for s, b in bars.items()}).reindex(idx)
    opens, closes = opens.where(opens > 0), closes.where(closes > 0)  # a zero price is a missing bar, not a trade
    member = pd.DataFrame(False, index=idx, columns=closes.columns)
    if lists is None:
        member.loc[:, [c for c in closes.columns if c in top]] = True
    else:
        month = idx.strftime("%Y-%m")
        for m, syms in lists.items():
            member.loc[month == m, [s for s in syms if s in member.columns]] = True
    return opens, closes, member, surv


def forward(opens: pd.Series | pd.DataFrame, closes: pd.Series | pd.DataFrame, k: int) -> pd.Series | pd.DataFrame:
    """Return of buying at the next day's open and holding to the close k days after the verdict day."""
    return closes.ffill().shift(-k) / opens.shift(-1) - 1


def runs_of(s: pd.Series, k: str) -> pd.Series:
    """True on the first day of each unbroken stretch where `s == k`."""
    on = s == k
    return on & ~on.shift(1, fill_value=False)


def pct(x: float, nd: int = 2) -> float:
    return round(100 * float(x), nd)


def measure(ver: pd.Series, r7: pd.Series, r30: pd.Series) -> tuple[list[dict], dict, list[dict], list[dict]]:
    """(rows, baselines, run-start rows, medians and run-level means) over the two fixed periods. Percent figures, two decimals."""
    rows, base, starts, meds = [], {}, [], []
    for pname, (a, b) in PERIODS.items():
        m = (ver.index >= a) & (ver.index <= b)
        v, x7, x30 = ver[m], r7[m], r30[m]
        v = v.where(x7.notna())  # a day counts once its next 7 days exist
        have = v.notna()
        base[pname] = {"days": int(have.sum()), "next_7d_pct": pct(x7[have].mean()),
                       "up_7d_pct": pct((x7[have] > 0).mean(), 1),
                       "next_30d_pct": pct(x30[have].mean()),
                       "up_30d_pct": pct((x30[have & x30.notna()] > 0).mean(), 1),
                       "median_7d_pct": pct(x7[have].median()), "median_30d_pct": pct(x30[have].median())}
        for k in VERDICTS:
            sel = v == k
            if not sel.any():
                continue
            s7, s30 = x7[sel], x30[sel & x30.notna()]
            rows.append({"period": pname, "verdict": k, "days": int(sel.sum()), "runs": int(runs_of(v, k).sum()),
                         "next_7d_pct": pct(s7.mean()), "up_7d_pct": pct((s7 > 0).mean(), 1),
                         "next_30d_pct": pct(s30.mean()) if len(s30) else None,
                         "up_30d_pct": pct((s30 > 0).mean(), 1) if len(s30) else None})
            rid = (v != v.shift(1)).cumsum()  # one id per unbroken stretch
            r7m, r30m = (x[sel & x.notna()].groupby(rid).mean() for x in (x7, x30))  # one mean per run
            meds.append({"period": pname, "verdict": k, "median_7d_pct": pct(s7.median()),
                         "median_30d_pct": pct(s30.median()) if len(s30) else None,
                         "run_mean_7d_pct": pct(r7m.mean()), "run_se_7d_pct": pct(r7m.std() / len(r7m) ** 0.5),
                         "run_mean_30d_pct": pct(r30m.mean()) if len(r30m) else None,
                         "run_se_30d_pct": pct(r30m.std() / len(r30m) ** 0.5) if len(r30m) > 1 else None})
            st = runs_of(v, k)
            st7, st30 = x7[st], x30[st & x30.notna()]
            starts.append({"period": pname, "verdict": k, "runs": int(st.sum()),
                           "run_start_7d_pct": pct(st7.mean()),
                           "run_start_30d_pct": pct(st30.mean()) if len(st30) else None,
                           "run_start_30d_up_pct": pct((st30 > 0).mean(), 1) if len(st30) else None})
    return rows, base, starts, meds


BLOCK, DRAWS = 60, 5_000  # fixed before the results were seen: blocks of twice the longer holding time


def bull_minus_bear(ver: pd.Series, r7: pd.Series, r30: pd.Series) -> list[dict]:
    """Bull's mean return minus bear's, with a 95% interval from a circular block bootstrap. The days overlap and the
    verdicts come in stretches, so whole blocks are redrawn. One mean per run cannot test this: a run's length depends
    on the prices that came next (a short bull run is often short because price fell), so its average looks ahead."""
    rng, out = np.random.default_rng(0), []
    for pname, (a, b) in PERIODS.items():
        m = (ver.index >= a) & (ver.index <= b)
        for days, r in ((7, r7), (30, r30)):
            ok = ver[m].notna() & r[m].notna()
            v, x = ver[m][ok].to_numpy(), r[m][ok].to_numpy()
            n, gaps = len(x), []
            for _ in range(DRAWS):
                i = ((rng.integers(0, n, -(-n // BLOCK))[:, None] + np.arange(BLOCK)) % n).ravel()[:n]
                up, dn = x[i][v[i] == "bull"], x[i][v[i] == "bear"]
                if len(up) and len(dn):
                    gaps.append(up.mean() - dn.mean())
            lo, hi = np.percentile(gaps, [2.5, 97.5])
            out.append({"period": pname, "days_held": days, "bull_minus_bear_pct": pct(x[v == "bull"].mean() - x[v == "bear"].mean()),
                        "low_pct": pct(lo), "high_pct": pct(hi), "above_zero": bool(lo > 0)})
    return out


def result_of(gaps: list[dict]) -> str:
    held = [d for d in (7, 30) if all(g["above_zero"] for g in gaps if g["days_held"] == d)]
    if held:
        return f"Bull days beat bear days in both periods over {' and '.join(map(str, held))} days."
    return "No edge shown: bull days did not clearly beat bear days in both periods."


def note(who: str, base: dict, gaps: list[dict]) -> str:
    b1, b2 = base["to 2022"], base["2023 on"]
    extra = {"btc": " Funding exists only from 2020 and Fear & Greed from 2018, so those groups did not vote before.",
             "alts": " The basket is the point-in-time top 50 by volume each month, delisted coins included."}[who]
    tests = "; ".join(f"{g['days_held']} days, {g['period']}: {g['bull_minus_bear_pct']:+.2f} points ({g['low_pct']:+.2f} to {g['high_pct']:+.2f})"
                      for g in gaps)
    return (f"Bull minus bear with its 95% range: {tests}. It counts as an edge only when the range is above zero in both periods. "
            f"Mean return after each verdict, bought at the next day's open; all-days baseline: to 2022 7d {b1['next_7d_pct']:+.2f}% "
            f"and 30d {b1['next_30d_pct']:+.2f}%, 2023 on 7d {b2['next_7d_pct']:+.2f}% and 30d {b2['next_30d_pct']:+.2f}%; daily windows "
            f"overlap, so runs shows how few separate stretches there are, and the periods were fixed in advance and nothing was tuned, so 2023 on is a "
            f"stability check, not an out-of-sample test.{extra}")


def coverage(checks: dict[str, pd.DataFrame]) -> pd.DataFrame:
    out = {}
    for cid, df in checks.items():
        v = df["vote"]
        first = v.first_valid_index()
        out[cid] = {"first_vote": f"{first:%Y-%m-%d}" if first is not None else "never",
                    **{p: round(100 * v[(v.index >= a) & (v.index <= b)].notna().mean(), 1) for p, (a, b) in PERIODS.items()}}
    return pd.DataFrame(out).T


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="rewrite `evidence` in config/crypto_brief.yaml")
    args = ap.parse_args()
    import crypto_pit_data as cpd

    cfg = crypto.config()
    t = cfg["thresholds"]
    opens, closes, member, surv = pit_alts()
    btc_c = closes["BTCUSDT"]
    daily = cpd.load("BTCUSDT", "1d")[["open", "high", "low", "close", "volume"]]
    daily = daily.reindex(pd.date_range(daily.index[0], daily.index[-1], freq="D"))
    f = cpd.fetch_funding("BTCUSDT")
    funding = f["rate"] if f is not None else None
    fng = crypto.fng_series(0)
    print(f"BTC bars {daily.index[0]:%Y-%m-%d} to {daily.index[-1]:%Y-%m-%d}; funding {funding.index[0]:%Y-%m-%d}; "
          f"Fear & Greed {fng.index[0]:%Y-%m-%d} to {fng.index[-1]:%Y-%m-%d}; alts {'TODAY TOP 50 (survivorship)' if surv else 'point-in-time top 50'}")

    bc = crypto.btc_checks(daily, funding, fng, t=t)
    bv = crypto.verdict(crypto.group_votes(bc, crypto.BTC_GROUPS), cfg["verdict"])
    ac = crypto.alt_checks(closes, member, btc_c, crypto.verdict_vote(bv["verdict"]).reindex(closes.index), t, cfg["alts"]["min_coins"])
    av = crypto.verdict(crypto.group_votes(ac, crypto.ALT_GROUPS), cfg["verdict"])

    # what came next
    b7, b30 = forward(daily["open"], daily["close"], 7), forward(daily["open"], daily["close"], 30)
    a7, a30 = (forward(opens, closes, k).where(member & opens.shift(-1).notna()).mean(axis=1) for k in (7, 30))
    result = {}
    for who, ver, r7, r30 in (("btc", bv["verdict"], b7, b30), ("alts", av["verdict"], a7, a30)):
        rows, base, starts, meds = measure(ver, r7.reindex(ver.index), r30.reindex(ver.index))
        gaps = bull_minus_bear(ver, r7.reindex(ver.index), r30.reindex(ver.index))
        result[who] = {"result": result_of(gaps), "note": note(who, base, gaps), "rows": rows}
        print(f"\n== {who.upper()} ==  (percent; baseline = every day of the period with a verdict)")
        print(pd.DataFrame(rows).to_string(index=False))
        print("baseline:", base)
        print("medians and run-level means (one mean per run; se = std / sqrt(runs)):", pd.DataFrame(meds).to_string(index=False))
        print("run starts:", pd.DataFrame(starts).to_string(index=False))
        print("bull minus bear, 95% block bootstrap:\n"
              + pd.DataFrame(gaps).to_string(index=False))
    print("\ncoverage, % of days with a vote, BTC:\n" + coverage(bc).to_string())
    print("\ncoverage, alts:\n" + coverage(ac).to_string())
    for who, ver in (("btc", bv), ("alts", av)):
        print(f"\n{who} groups voting per day, mean by period:",
              {p: round(float(ver["groups_voting"][(ver.index >= a) & (ver.index <= b)].mean()), 2) for p, (a, b) in PERIODS.items()})
        print(f"{who} verdict days:", ver["verdict"].value_counts(dropna=False).to_dict())

    if args.write:
        text = crypto.CONFIG.read_text(encoding="utf-8")
        head = text[:text.index("\nevidence:") + 1]
        crypto.CONFIG.write_text(head + yaml.safe_dump({"evidence": result}, sort_keys=False, width=120, allow_unicode=True), encoding="utf-8")
        print(f"\nwrote evidence to {crypto.CONFIG}")


if __name__ == "__main__":
    main()
