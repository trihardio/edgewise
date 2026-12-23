"""GMX v2 accounts as a table of token positions, marked to market on Binance 4-hour opens.

build(): one row per change over $10,000: grid bar (the first 4-hour open AFTER the change), account id, coin id, change in tokens (signed).
Skill of an account at a month start uses only profit marked up to that moment. Nothing about an account is looked up today.
"""
import json
import warnings

import numpy as np
import pandas as pd

from ev import D, panel

warnings.filterwarnings("ignore")
G = D / "gmx"
START = pd.Timestamp("2023-07-01")


def names(net):
    out = {}
    for m in json.loads((D / f"gmx_markets_{net}.json").read_text())["markets"]:
        n = m["name"].split("/")[0].strip().upper()
        out[m["marketToken"].lower()] = {"WBTC.B": "BTC", "WETH": "ETH", "WAVAX": "AVAX", "KPEPE": "PEPE", "KBONK": "BONK", "KSHIB": "SHIB", "KFLOKI": "FLOKI"}.get(n, n)
    return out


def load():
    F = []
    for net in ("arbitrum", "avalanche"):
        p = sorted(G.glob(f"{net}_*.parquet"))
        if not p:
            continue
        d = pd.concat([pd.read_parquet(x) for x in p], ignore_index=True)
        d["coin"] = d.m.str.lower().map(names(net))
        d["key"] = net[:2] + d.a + d.m + d.c + d.l.astype(str)
        F.append(d.drop(columns=["m", "c"]))
    d = pd.concat(F).sort_values("t", kind="stable").reset_index(drop=True)
    return d


def build():
    o, f, q = panel()
    o = o[o.index >= START]
    d = load()
    print("rows", len(d), "accounts", d.a.nunique(), "no name", round(d.coin.isna().mean(), 4), "not on the panel", d[d.coin.notna() & ~d.coin.isin(o.columns)].coin.value_counts().head(5).to_dict())
    d = d[d.coin.isin(o.columns)].copy()
    coins = sorted(d.coin.unique())
    P = o[coins].ffill().to_numpy(float)
    d["b"] = o.index.searchsorted(pd.to_datetime(d.t, unit="s") + pd.Timedelta(minutes=5))  # first open 5+ minutes after the change
    d = d[d.b < len(o)]
    d["c"] = d.coin.map({c: i for i, c in enumerate(coins)}).astype("int16")
    d["ai"], acc = pd.factorize(d.a)
    d["k"] = pd.factorize(d.key)[0]
    d["s"] = np.where(d.s < 10000, 0, d.s)
    px = P[np.maximum(d.b.to_numpy() - 1, 0), d.c.to_numpy()]
    d = d.sort_values(["k", "t"], kind="stable")
    s = d.s.to_numpy()
    k = d.k.to_numpy()
    px = P[np.maximum(d.b.to_numpy() - 1, 0), d.c.to_numpy()]
    new = np.r_[True, k[1:] != k[:-1]]
    qty = np.zeros(len(d))
    cur = prev = 0.0
    for i in range(len(d)):  # tokens held: bought at the price of the day, sold in proportion
        if new[i]:
            cur = prev = 0.0
        cur = cur + (s[i] - prev) / px[i] if s[i] >= prev else cur * s[i] / prev
        prev = s[i]
        qty[i] = cur if np.isfinite(cur) else 0.0
    dq = qty - np.where(new, 0, np.r_[0, qty[:-1]])
    d["dq"] = dq * np.where(d.l, 1, -1)
    d = d.sort_values("t", kind="stable")[["t", "b", "ai", "c", "dq", "p"]].reset_index(drop=True)
    d.to_parquet(D / "gmx_moves.parquet")
    pd.Series(acc).to_frame("a").to_parquet(D / "gmx_accounts.parquet")
    json.dump(coins, open(D / "gmx_coins.json", "w"))
    return d, o, coins


if __name__ == "__main__":
    d, o, coins = build()
    P = o[coins].ffill()
    g = d.assign(u=(d.dq.abs() * P.to_numpy()[np.minimum(d.b, len(P) - 1), d.c])).groupby("c").u.agg(["sum", "size"])
    g.index = [coins[i] for i in g.index]
    print(g.sort_values("sum", ascending=False).head(12).assign(sum=lambda x: (x["sum"] / 1e9).round(1)).T.to_string())
    n = pd.Series(1, pd.to_datetime(d.t, unit="s")).resample("QE").sum()
    print(n.to_dict().values())
    print("self-check: net open position in $M by coin, last bar")
    net = np.zeros((1, len(coins)))
    np.add.at(net[0], d.c.to_numpy(), d.dq.to_numpy())
    print({coins[i]: round(net[0, i] * P.iloc[-1, i] / 1e6, 1) for i in np.argsort(-np.abs(net[0] * np.nan_to_num(P.iloc[-1].to_numpy())))[:8]})
