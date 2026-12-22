"""Daily facts about each coin, known at that day's 24:00 UTC. load(mode) cuts at the seal: mode 'design' or 'full'."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts/research/round17"))
import book as K  # noqa: E402

SEAL = pd.Timestamp("2024-01-01", tz="UTC")


def flow_book(seal=SEAL):
    """Round 17's frozen primary: (Book, weights)."""
    B = K.Book(seal=seal)
    return B, sum(B.weights({"taker7": 1, "fund3": -1}, t, h) for t in (40, 80) for h in (7, 14)) / 4


def spot(mode, idx, cols):
    out = {"close": {}, "qv": {}, "n": {}, "tbq": {}}
    for key in cols:
        s = key.split(":")[1]
        for name in (s, s.replace("1000000", "", 1), s.replace("1000", "", 1)):
            got = [pd.read_parquet(p) for m in (["design"] if mode == "design" else ["design", "sealed"])
                   if (p := HERE / f"cache/spot_{m}/{name}.parquet").exists()]
            if got:
                d = pd.concat(got)
                for k in out:
                    out[k][key] = d[k][~d.index.duplicated()]
                break
    return {k: pd.DataFrame(v).reindex(index=idx, columns=cols) for k, v in out.items()}


def supply(idx, cols):
    """Tokens released in the last 30 and next 30 days over tokens already out. Schedule as DefiLlama shows it today."""
    last, nxt = {}, {}
    for ln in (ROOT / "scripts/research/round8/unlock-cliffs/mapping.tsv").read_text().splitlines():
        a = ln.split("\t")
        p = ROOT / f"data/cache/defillama_emissions/{a[0]}.json"
        key = next((f"binance:{x}" for x in a if x.endswith("USDT")), None)
        if ln.startswith("#") or key not in cols or not p.exists():
            continue
        j = json.loads(p.read_text())
        ser = []
        for part in j["documentedData"]["data"]:
            d = pd.DataFrame(part["data"])
            if len(d):
                ser.append(pd.Series(d["unlocked"].to_numpy(float), pd.to_datetime(d["timestamp"], unit="s", utc=True).dt.floor("D")).groupby(level=0).last())
        if not ser:
            continue
        full = pd.date_range(min(x.index[0] for x in ser), max(max(x.index[-1] for x in ser), idx[-1] + pd.Timedelta(days=31)))
        tot = sum(x.reindex(full).ffill().fillna(0) for x in ser)
        tot = tot.where(tot > 0)
        last[key], nxt[key] = tot / tot.shift(30) - 1, tot.shift(-30) / tot - 1
    return {"last30": pd.DataFrame(last).reindex(index=idx, columns=cols), "next30": pd.DataFrame(nxt).reindex(index=idx, columns=cols)}


def features(B, mode):
    P = {k: v for k, v in B.P.items()}
    idx, cols = P["close"].index, P["close"].columns
    R = {p.stem: pd.read_parquet(p).reindex(index=idx, columns=cols).astype(float) for p in (HERE / f"cache/facts_{mode}").glob("*.parquet")}
    s = lambda k, n: R[k].rolling(n, min_periods=int(n * .8)).sum()  # noqa: E731
    m = lambda x, n: x.rolling(n, min_periods=int(n * .7)).mean()  # noqa: E731
    F = {}
    for a in ("asia", "eu", "us"):
        F[f"ses_{a}30"] = s(f"s_{a}", 30)
    F["ses_us_minus_asia30"] = F["ses_us30"] - F["ses_asia30"]
    v = s("r2", 14)
    F["skew14"] = s("r3", 14) / v**1.5
    F["skew7"] = s("r3", 7) / s("r2", 7) ** 1.5
    F["downvar14"] = s("r2dn", 14) / v
    F["lagbeta30"] = s("rb1", 30) / s("b2", 30)
    F["absorb7"] = s("sf_dn", 7) / s("qv_dn", 7)
    F["chase7"] = s("sf_up", 7) / s("qv_up", 7)
    F["absorb_minus_chase7"] = F["absorb7"] - F["chase7"]
    F["impact14"] = np.log(s("absr", 14) / s("qv", 14))
    F["flowcorr14"] = s("rsf", 14) / np.sqrt(v * s("sf2", 14))
    F["nbuy7"] = s("nbuy", 7)
    F["us_vol_share14"] = s("qv_us", 14) / s("qv", 14)
    F["flow_us7"] = s("sf_us", 7) / s("qv_us", 7)
    F["flow_asia7"] = s("sf_asia", 7) / s("qv_asia", 7)
    F["taker_chg"] = m(P["taker"], 3) - m(P["taker"], 28)
    F["taker28"] = m(P["taker"], 28)
    F["prem7"] = m(R["prem"], 7)
    F["prem_chg"] = m(R["prem"], 3) - m(R["prem"], 21)
    F["fund_chg"] = B.F["fund3"] - m(P["fund"], 21)
    oi, oiv = R["oi_last"], R["oiv_mean"]
    F["oi_chg7"] = np.log(oi / oi.shift(7))
    F["oi_chg30"] = np.log(oi / oi.shift(30))
    F["oi_over_vol7"] = np.log(m(oiv, 7) / m(P["qv"], 7))
    F["oi_over_vol_chg"] = F["oi_over_vol7"] - np.log(m(oiv, 30) / m(P["qv"], 30)).shift(7)
    F["retail7"], F["toppos7"], F["topacc7"] = (m(np.log(R[k]), 7) for k in ("ls_mean", "ttp_mean", "tta_mean"))
    F["retail_chg7"] = np.log(R["ls_last"] / R["ls_last"].shift(7))
    F["top_minus_retail7"] = F["toppos7"] - F["retail7"]
    F["top_minus_retail_chg"] = F["top_minus_retail7"] - m(np.log(R["ttp_mean"]) - np.log(R["ls_mean"]), 30)
    S = spot(mode, idx, cols)
    st = S["tbq"] / S["qv"]
    F["spot_taker7"] = m(st, 7)
    F["spot_taker28"] = m(st, 28)
    F["spot_minus_perp_taker7"] = m(st - P["taker"], 7)
    F["spot_share7"] = np.log(m(S["qv"], 7) / m(P["qv"], 7))
    F["spot_share_chg"] = F["spot_share7"] - np.log(m(S["qv"], 60) / m(P["qv"], 60))
    ts = S["qv"].rolling(7, min_periods=5).sum() / S["n"].rolling(7, min_periods=5).sum()
    F["spot_tradesize_chg"] = np.log(ts / ts.shift(7).rolling(60, min_periods=30).mean())
    c = P["close"]
    r = c.pct_change(fill_method=None).clip(-.5, 1)
    btc = r["binance:BTCUSDT"]
    beta = (r.rolling(60, min_periods=30).cov(btc)).div(btc.rolling(60, min_periods=30).var(), axis=0)
    e = r - beta.shift(1).mul(btc, axis=0)
    e = e.sub(e.where(B.med.rank(axis=1, ascending=False) <= 100).mean(axis=1), axis=0)     # less BTC, less the average alt
    for n, sk in ((14, 0), (30, 0), (30, 7), (60, 7), (90, 14)):
        x = e.shift(sk).rolling(n - sk, min_periods=int((n - sk) * .8))
        F[f"rmom{n}_{sk}"] = x.mean() / x.std()
    F["dow8"] = sum(e.shift(7 * k - 1).rolling(1).sum() for k in range(1, 9)) / 8     # same weekday as tomorrow
    F["eweek_abs"] = e.abs().rolling(7).mean() / e.abs().rolling(60, min_periods=30).mean()
    F["amihud30"] = np.log(m(r.abs() / P["qv"], 30))
    for k in ("ret30", "ret90", "resid30", "vol30", "taker7", "fund3", "high90", "clv", "volshock", "age"):
        F["old_" + k] = B.F[k]
    return F
