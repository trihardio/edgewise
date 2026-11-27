"""Prints every table of the note 'IDX sector contribution to index moves'. Re-run: .venv/bin/python scripts/research/idx_sector_contribution.py"""
from __future__ import annotations

import pandas as pd

from edgewise.quant import sectors as S
from edgewise.research import stock

DRIVERS = {"CL=F": "Oil", "GC=F": "Gold", "HG=F": "Copper", "USDIDR=X": "USDIDR", "^GSPC": "S&P500", "^VIX": "VIX", "^TNX": "US10y"}
SPLIT = 0.7


def short(s: str) -> str:
    return {"Consumer Non-Cyclicals": "ConsNonCyc", "Consumer Cyclicals": "ConsCyc", "Properties & Real Estate": "PropRE",
            "Transportation & Logistics": "TranspLog", "Infrastructures": "Infra", "Basic Materials": "BasicMat"}.get(s, s)


def table(df: pd.DataFrame, fmt: str = "{:7.1f}") -> str:
    df = df.copy()
    df.index = [short(i) for i in df.index]
    return df.to_string(float_format=lambda v: fmt.format(v))


def main() -> None:
    ctx = stock.context()
    p, dates = ctx.p, ctx.dates
    smap = S.sector_map()
    caps = p["raw_close"] * p["listed"]
    last = caps.iloc[-1].dropna()
    print(f"== COVERAGE: {len(dates)} sessions {dates[0].date()}..{dates[-1].date()}; tickers with a cap on the last day {len(last)}, "
          f"in sector map {int(last.index.isin(list(smap)).sum())}, cap share mapped {100 * last[last.index.isin(list(smap))].sum() / last.sum():.2f}%")
    cut = int(len(dates) * SPLIT)
    print(f"IS/OOS split at session {cut} of {len(dates)}: IS ends {dates[cut - 1].date()}, OOS starts {dates[cut].date()}")
    d = S.daily(p["close"], caps, smap)
    out = S.contribution(p["close"], caps, smap, liquid=ctx.f["liquid"].iloc[-1])

    print("\n== 1. SECTOR WEIGHTS (% of total market cap, year-end session)")
    print(table(pd.DataFrame(out["weights"]) * 100, "{:6.1f}"))

    print("\n== 2. CONTRIBUTION to cap-weighted market return (return points, summed daily, not compounded)")
    c = pd.DataFrame({k: v for k, v in out["contribution"].items() if k != "market"}) * 100
    c.loc["MARKET (sum)"] = pd.Series(out["contribution"]["market"]) * 100
    print(table(c, "{:6.1f}"))

    print("\n== 3. VARIANCE SHARE of daily market return (%), against average weight")
    wavg = d["sector_w"].mean() * 100
    v = pd.DataFrame({"var_share": pd.Series(out["variance_share"]) * 100, "avg_weight": wavg})
    v["ratio"] = v["var_share"] / v["avg_weight"]
    print(table(v, "{:6.1f}"))
    print("top 15 single stocks: ticker, sector, weight now %, variance share %")
    for r in out["top_stocks"]:
        print(f"  {r['ticker']:5s} {short(r['sector']):11s} {100 * r['weight']:5.1f} {100 * r['variance_share']:5.1f}")
    print(f"  top 15 total variance share {100 * out['top_stocks_total']:.1f}%  (sum of weights {100 * sum(r['weight'] for r in out['top_stocks']):.1f}%)")
    top5 = S.variance_share(d["stock"], d["market"]).sort_values(ascending=False).head(5).sum()
    print(f"  top 5 total variance share {100 * top5:.1f}%")

    print("\n== 4. VALIDATION: reconstruction vs real index (ctx.index close)")
    idx_ret = ctx.index["close"].pct_change()
    val = S.validate(d["market"], idx_ret)
    print({k: round(v, 3) for k, v in val.items()})
    for y, g in pd.concat([d["market"], idx_ret], axis=1, keys=["r", "i"], sort=True).dropna().groupby(lambda t: t.year):
        print(f"  {y}: corr {g['r'].corr(g['i']):.3f}  recon {100 * ((1 + g['r']).prod() - 1):6.1f}%  index {100 * ((1 + g['i']).prod() - 1):6.1f}%")

    print("\n== 5. SECTOR BETA to reconstructed market; mean sector return (%) on market's best / worst 10% days")
    bu = pd.DataFrame(S.beta_updown(d["sector_ret"], d["market"])).T
    print(table(bu, "{:7.2f}"))
    print(f"  market best-10% day mean {100 * d['market'][d['market'] >= d['market'].quantile(.9)].mean():.2f}%, "
          f"worst-10% {100 * d['market'][d['market'] <= d['market'].quantile(.1)].mean():.2f}%")

    print("\n== 6. LEAD-LAG: sector return (block k) -> IHSG return (block k+1); r [95% CI], n")
    secs = d["sector_ret"].drop(columns=[S.UNCLASSIFIED], errors="ignore")
    for block, name in ((1, "day t -> day t+1"), (5, "week -> next week (non-overlapping 5-session blocks)")):
        rows = S.leadlag(secs, idx_ret.reindex(secs.index), SPLIT, block)
        print(f"-- {name}")
        nsig = 0
        for r in rows:
            i, o = r["is"], r["oos"]
            sig = (i["lo"] > 0 or i["hi"] < 0)
            nsig += sig
            both = sig and (o["lo"] > 0 or o["hi"] < 0) and i["r"] * o["r"] > 0
            print(f"  {short(r['sector']):11s} IS {i['r']:+.3f} [{i['lo']:+.3f},{i['hi']:+.3f}] n{i['n']:4d} | OOS {o['r']:+.3f} [{o['lo']:+.3f},{o['hi']:+.3f}] n{o['n']:4d} {'<-- IS sig, OOS sig same sign' if both else ('IS sig' if sig else '')}")
        print(f"  IS-significant {nsig} of {len(rows)} (about {0.05 * len(rows):.1f} expected by chance)")

    print("\n== 7. OUTSIDE DRIVERS -> sector return of the NEXT session (move final before the IDX open)")
    cols = {}
    for k, nm in DRIVERS.items():
        o = ctx.outside[k]
        assert (o["date"].isna() | (o["date"] < o.index)).all(), k  # bar date strictly before the IDX session date
        x = o["close"] / o["prev"] - 1
        cols[nm] = x.where(o["date"].ne(o["date"].shift(1)), 0.0) * 100  # repeated bar (holiday) = no news
    drv = pd.DataFrame(cols)
    print("driver bar date is before the IDX session date for every row: checked (assert).")
    rows = S.outside_drivers(secs * 100, drv, SPLIT)
    df = pd.DataFrame(rows)
    for col, fmt, title in (("beta", "{:7.3f}", "IS beta (sector % per +1% in driver)"), ("t", "{:7.1f}", "IS t-stat"),
                            ("r2_is", "{:7.3f}", "IS R-squared"), ("r2_oos_fit", "{:7.3f}", "OOS R-squared of the IS line (negative = worse than the mean)")):
        print(f"-- {title}")
        print(table(df.pivot(index="sector", columns="driver", values=col)[list(DRIVERS.values())], fmt))
    print("-- IS beta sign kept out-of-sample (OOS slope same sign): count of 7 drivers per sector")
    print(df.groupby("sector")["sign_agree"].sum().rename(index=short).to_string())
    sig = df[(df["t"].abs() > 2) & df["sign_agree"]]
    print(f"cells with |IS t|>2 and same OOS sign: {len(sig)} of {len(df)} (chance alone: ~{0.05 * len(df) * 0.5:.1f})")
    print(sig.assign(sector=sig["sector"].map(short))[["sector", "driver", "beta", "t", "r2_is", "r2_oos_fit", "beta_oos"]].round(3).to_string(index=False))
    e = df[(df["sector"] == "Energy") & (df["driver"] == "Oil")].iloc[0]
    print(f"OIL -> ENERGY: IS beta {e['beta']:.3f} t {e['t']:.1f} R2 {e['r2_is']:.4f}; OOS slope {e['beta_oos']:.3f} OOS R2 own {e['r2_oos_own']:.4f}, "
          f"OOS R2 of IS line {e['r2_oos_fit']:.4f}")
    x = pd.concat([drv["Oil"], secs["Energy"] * 100], axis=1, sort=True).dropna()
    full = S.corr_ci(x["Oil"], x["Energy"])
    print(f"  oil (known before open) -> Energy same session: full-sample r {full['r']:+.3f} [{full['lo']:+.3f},{full['hi']:+.3f}] n{full['n']}")
    for y, g in x.groupby(x.index.year):
        print(f"    {y}: r {g['Oil'].corr(g['Energy']):+.3f} n{len(g)}")

    print("\n== 8. BREADTH: % of stocks above own 50-day average, today (all stocks; 'liquid' = Brief liquidity mask)")
    b_all = out["breadth"]
    b = S.breadth(p["close"], smap)
    print(f"whole market: all-stocks {100 * b['all']['share']:.1f}% (n {b['all']['stocks']}); liquid {100 * b_all['all']['share']:.1f}% (n {b_all['all']['stocks']})")
    bb = pd.DataFrame({"all%": {k: 100 * v["share"] for k, v in b["sectors"].items()}, "n": {k: v["stocks"] for k, v in b["sectors"].items()},
                       "liquid%": {k: 100 * v["share"] for k, v in b_all["sectors"].items()}, "n_liq": {k: v["stocks"] for k, v in b_all["sectors"].items()}})
    print(table(bb, "{:7.1f}"))


if __name__ == "__main__":
    main()
