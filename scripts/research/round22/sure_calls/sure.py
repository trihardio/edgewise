"""What the app may say with a true percentage. Feed it daily closes; it answers with a price, the chance it promised in rolling years, and how bad it was when wrong. It refuses
(None) where the promise did not hold.

    floor(closes, "BTC", 7, 99)      -> the price it will not close under seven days from now
    inside(closes, "^GSPC", 20, 95)  -> the two prices it closes between
    touch(closes, "coins", 7, -12)   -> chance that a stop 12% under the price is hit within seven days (highs and lows, not closes)
    leverage(closes, "coins", 7, 5)  -> the most leverage with at most a 5% chance of being wiped out within seven days
    scare(vix, vix3m)                -> the one near-certain call that pays, or None

Markets: ^GSPC ^IXIC ^JKSE GC=F CL=F BTC ETH, and the classes "top 100 coins", "IDX liquid stocks", "US 500 largest" for one coin or stock of that kind; touch() knows "BTC", "coins", "IDX".
Numbers live in sure_calls.json, made by `sure.py build` from the lab's rolling tests. Refit each January. `sure.py today` prints calls from the data on disk; `sure.py check` tests the code."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
_t = {}


def table():
    if not _t:
        _t.update(json.loads((H / "sure_calls.json").read_text(encoding="utf-8")))
    return _t


def swings(closes):
    """Daily swing of the log price, four recipes. At least 60 returns."""
    c = pd.Series(np.asarray(closes, float))
    r2 = np.log(c / c.shift(1)) ** 2
    if r2.notna().sum() < 60:
        return None
    e = {h: r2.ewm(halflife=h, min_periods=60, ignore_na=True).mean().iloc[-1] for h in (10, 30, 120, 500)}
    mid, slow = (e[10] + e[30] + e[120]) / 3, (e[30] + e[120] + e[500]) / 3
    return {"fast": e[10] ** .5, "mid": mid ** .5, "slow": slow ** .5, "floor": max(mid, .6 * slow) ** .5}


def _call(closes, market, h, level, side):
    q = table()["ranges"].get(f"{market}|{h}|{side}|{level}")
    s = swings(closes)
    if q is None or s is None or not q["holds"]:
        return None
    k = s[q["swing"]] * h ** .5
    p = float(np.asarray(closes, float)[-1])
    out = dict(low=p * np.exp(q["lo"] * k), said=level, was=q["was"], worst_year=q["worst_year"], when_wrong=q["when_wrong"], periods=q["periods"])
    if side == "range":
        out["high"] = p * np.exp(q["hi"] * k)
    return out


def floor(closes, market, h, level=99):
    return _call(closes, market, h, level, "floor")


def inside(closes, market, h, level=95):
    return _call(closes, market, h, level, "range")


def touch(closes, market, h, pct):
    """Chance in % that the price trades `pct` % away (minus = under, plus = over) at some moment within h days."""
    q = table()["touch"].get(f"{market}|{h}")
    s = swings(closes)
    if q is None or s is None or pct == 0 or pct <= -100:
        return None
    z = abs(np.log1p(pct / 100)) / (s["mid"] * h ** .5)
    d, c = np.array(q["down" if pct < 0 else "up"]), np.array(table()["chance"])
    return float(100 * np.interp(z, d[::-1], c[::-1]))                 # d falls while the chance rises


def leverage(closes, market, h, chance=5., keep=.01):
    """Long position, isolated margin: wiped out when the price falls 1/leverage less `keep` (maintenance margin)."""
    q = table()["touch"].get(f"{market}|{h}")
    s = swings(closes)
    if q is None or s is None:
        return None
    z = np.interp(chance / 100, table()["chance"], q["down"])
    return float(1 / (1 - np.exp(-z * s["mid"] * h ** .5) + keep))


def scare(vix, vix3m):
    """After a scare: VIX over 25 and already under 0.95 x VIX3M. Then UVXY was lower 126 sessions later on every such day since 2006, but those days are only 15 separate stretches."""
    if not (np.isfinite(vix) and np.isfinite(vix3m)) or vix <= 25 or vix >= .95 * vix3m:
        return None
    return dict(call="UVXY lower in 126 sessions", days=249, right=249, stretches=15, proof=86, worst_on_the_way="VIX over 25 alone: 636% higher (2008)")


def build():
    d = H / "data"
    out = {"made": "2026-12-24", "ranges": {}, "touch": {}, "true_touch": []}
    for w in ("markets", "coins", "idx", "us"):
        fit = json.loads((d / f"s1_{w}_fit.json").read_text(encoding="utf-8"))
        for r in pd.read_csv(d / f"s1_{w}.csv").itertuples():
            k = f"{r.group}|{r.h}|{r.side}|{r.stated}"
            if k not in fit:
                continue
            sw, lo, hi = fit[k]
            # a promise holds when it was kept to 1 point (99), 1.5 (95) or 3 (80, 90) and no calendar year broke it by more than ten times its own miss rate or 15 points
            slack = {99: 1., 95: 1.5}.get(r.stated, 3.)
            worst = float(str(r.worst_year).split(":")[1])
            out["ranges"][k] = dict(swing=sw, lo=lo, hi=hi, was=round(r.got, 1), worst_year=r.worst_year, periods=int(r.blocks), when_wrong=None if pd.isna(r.when_wrong) else round(r.when_wrong, 1),
                                    holds=bool(r.got >= r.stated - slack and worst >= r.stated - 15))
    t = json.loads((d / "s1c_fit.json").read_text(encoding="utf-8"))
    out["chance"], out["touch"] = t["chance"], t["distance"]
    c = pd.read_csv(d / "s1c.csv")
    out["true_touch"] = c[["group", "h", "side", "said", "was"]].round(1).to_dict("records")
    cards = H / "cards.json"
    out["cards"] = json.loads(cards.read_text(encoding="utf-8")) if cards.exists() else []
    (H / "sure_calls.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    r = out["ranges"]
    print(len(r), "range promises,", sum(v["holds"] for v in r.values()), "hold;", len(out["touch"]), "touch curves;", len(out["cards"]), "cards")


def check():
    """The app code gives the same swing and floor as the research code, the chance falls with distance, and thin or unknown input is refused."""
    from s1_ranges import vols
    rng = np.random.default_rng(1)
    c = pd.Series(100 * np.exp(np.cumsum(rng.normal(0, .02, 900))))
    a, b = swings(c), vols(np.log(c / c.shift(1)).to_frame())
    assert all(abs(a[k] - b[k].iloc[-1, 0]) < 1e-12 for k in a)
    assert swings(c[:40]) is None and floor(c, "nothing", 7) is None and touch(c, "BTC", 7, 0) is None
    x = [touch(c, "BTC", 7, -p) for p in (1, 3, 6, 12, 25)]
    assert x == sorted(x, reverse=True) and 0 < x[-1] < x[0] <= 99
    f = floor(c, "BTC", 7, 99)
    assert f["low"] < c.iloc[-1]
    lv = leverage(c, "BTC", 7, 5.)
    assert abs(touch(c, "BTC", 7, -100 * (1 / lv - .01)) - 5) < .2
    assert scare(30, 33) and scare(30, 30) is None and scare(20, 30) is None and scare(float("nan"), 30) is None
    print("ok")


def today():
    root = H.parents[3]
    px = pd.read_parquet(root / "data/cache/brief/predict_daily.parquet")
    coins = pd.read_parquet(H.parents[0] / "picks_coins/data/daily_close.parquet", columns=["binance:BTCUSDT", "binance:SOLUSDT", "binance:DOGEUSDT"])
    for nm, m, s, hs in [(k, k, px[k].dropna(), (1, 5, 20)) for k in ("^GSPC", "^IXIC", "^JKSE", "GC=F", "CL=F")] + [("BTC", "BTC", coins.iloc[:, 0].dropna(), (1, 7)), ("SOL", "top 100 coins", coins.iloc[:, 1].dropna(), (1, 7)), ("DOGE", "top 100 coins", coins.iloc[:, 2].dropna(), (1, 7))]:
        print(f"{nm} {s.iloc[-1]:,.4g} on {str(s.index[-1])[:10]}")
        for h in hs:
            f, r = floor(s, m, h, 99), inside(s, m, h, 95)
            t = f"   {h:2} days: "
            t += f"99% floor {f['low']:,.4g} ({100 * (f['low'] / s.iloc[-1] - 1):.1f}%; kept {f['was']}%, when broken {f['when_wrong']}%)" if f else "99% floor refused"
            t += f" | 95% inside {r['low']:,.4g} to {r['high']:,.4g} (kept {r['was']}%)" if r else " | 95% range refused"
            print(t)
        k = "BTC" if nm == "BTC" else "coins" if m == "top 100 coins" else None
        if k:
            print("   stop 5 / 10 / 20% away hit within 7 days:", " / ".join(f"{touch(s, k, 7, -p):.0f}%" for p in (5, 10, 20)), "| most leverage for a 5% chance of a wipe-out in 7 days:", f"{leverage(s, k, 7, 5):.1f}x")


if __name__ == "__main__":
    {"build": build, "check": check, "today": today}[sys.argv[1]]()
