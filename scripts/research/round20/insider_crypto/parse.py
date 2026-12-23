"""Lookonchain and OnchainLens posts -> events (time, coin, side, actor, dollars). Fixed word rules, written before any return was looked at."""
import re

import pandas as pd

from ev import D, posts

EX = r"(?:#?\b(?:binance|okx|okex|bybit|coinbase|kraken|kucoin|gate|gateio|gate\.io|htx|huobi|bitget|upbit|bithumb|robinhood|bitfinex|mexc|crypto\.com|ceff?u|cexs?|exchanges?|galaxy digital otc)\b)"
BULL = re.compile(rf"\b(bought|buys?|buying|accumulat\w+|scooped|grabbed|longed|longing|went long|opened? (?:an? )?(?:\w+ )?longs?|long(?:s)? on|increas\w+ (?:his|her|its|their|the)? ?long|added to (?:his|her|its|their|the)? ?long)\b|withdr\w+.{{0,120}}?{EX}|withdr\w+.{{0,60}}from", re.I | re.S)
BEAR = re.compile(rf"\b(sold|sells?|selling|dump\w*|shorted|shorting|went short|opened? (?:an? )?(?:\w+ )?shorts?|short(?:s)? on|unloaded|offload\w*)\b|(?:deposit\w*|transferr\w+|moved|sent).{{0,120}}?(?:to|into) (?:\w+ )?{EX}", re.I | re.S)
TEAM = re.compile(r"\b(team|foundation|project|treasury|insiders?|deployer|developers?|devs?|co-?founders?|founders?|investors?|vesting|unlocked|ventures?|capital|vc|a16z|andreessen|jump|wintermute|dwf|paradigm|multicoin|polychain|pantera|dragonfly|amber|cumberland|galaxy|flowtraders|flow traders|gsr|market maker)\b", re.I)
SMART = re.compile(r"\b(smart|win rate|won|profit\w*|made over|100% win)\b", re.I)
TICK = re.compile(r"\$([A-Za-z][A-Za-z0-9]{1,14})\b")
USD = re.compile(r"\(?~?\$([\d,.]+)\s?([KMB])\b", re.I)
NOT = {"USDT", "USDC", "USD", "DAI", "USDE", "USDS", "FDUSD", "TUSD", "PYUSD", "USD1", "SUSDE", "XAUT", "PAXG", "GOLD", "USDH", "BUSD"}
SAME = {"STETH": "ETH", "WETH": "ETH", "WSTETH": "ETH", "WBTC": "BTC", "CBBTC": "BTC", "WEETH": "ETH", "WHYPE": "HYPE", "UBTC": "BTC", "UETH": "ETH", "KPEPE": "PEPE", "KBONK": "BONK", "KSHIB": "SHIB", "JITOSOL": "SOL"}


def num(a):
    m = re.search(r"\d+(?:\.\d+)?", a.replace(",", ""))
    return float(m.group()) if m else 0.0


def usd(s):
    v = [num(a) * dict(K=1e3, M=1e6, B=1e9)[b.upper()] for a, b in USD.findall(s)]
    return max(v, default=0.0)


def events(ch):
    out = []
    for i, t, ed, x in posts(ch)[["id", "t", "edited", "x"]].itertuples(index=False):
        if re.search(r"ETFs?\b.*NetFlow", x, re.S) or "WeeklyReport" in x:
            continue
        x = re.sub(r"https?://\S+", " ", x)
        seen = set()
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z@#$0-9])|\n+", x):
            b, a = BULL.search(s), BEAR.search(s)
            if not (a or b):
                continue
            side = 1 if b and not a else -1 if a and not b else (1 if b.start() < a.start() else -1)
            for c in dict.fromkeys(SAME.get(k.upper(), k.upper()) for k in TICK.findall(s)):
                if c in NOT or c in seen:
                    continue
                seen.add(c)
                perp = bool(re.search(r"\blong|\bshort", s, re.I))
                out.append((ch, i, t, ed, c, side, usd(s), bool(TEAM.search(x)), bool(SMART.search(x)), perp, len(seen) == 1, s[:160].replace("\n", " ")))
    return pd.DataFrame(out, columns="ch id t edited coin side usd team smart perp first s".split())


if __name__ == "__main__":
    import sys
    E = pd.concat([events(c) for c in sys.argv[1:]])
    E.to_parquet(D / "tg_events.parquet")
    print(len(E), E.t.min(), E.t.max(), "edited", round(E.edited.mean(), 3))
    print(E.groupby(["side", "team"]).size().to_dict(), "perp", E.perp.mean().round(2))
    print(E.coin.value_counts().head(14).to_dict())
    for r in E.sample(14, random_state=int(E.shape[0])).itertuples():
        print(r.side, r.coin, int(r.usd / 1e3), "T" if r.team else "-", "|", r.s[:120])
