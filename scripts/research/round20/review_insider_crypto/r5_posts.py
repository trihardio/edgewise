"""Reviewer's own reader of the four Telegram feeds (word lists are mine, not the lab's): spot sells and exchange deposits by teams, funds, investors and market makers."""
import json, re
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
L = H.parent / "insider_crypto/data"
SKIP = {"BTC", "WBTC", "ETH", "WETH", "STETH", "SOL", "USDT", "USDC", "DAI", "FDUSD", "USDE", "USD1", "PYUSD", "TUSD", "BUSD", "USDS", "CBBTC", "USD", "ETF", "CEX", "DEX", "TVL", "NFT", "FDV", "PNL", "AI", "OTC", "ATH", "CEO", "KOL", "APY", "TGE", "DAO", "VC", "US", "UTC"}
EXN = r"binance|okx|bybit|coinbase|kraken|kucoin|gate(?:\.io)?|bitget|htx|huobi|upbit|bithumb|mexc|bitfinex|crypto\.com|robinhood|\bcexs?\b|exchanges?|币安|欧易|火币|交易所|抹茶"
SELL = r"\b(?:sold|sells?|selling|dump(?:s|ed|ing)?|unload(?:s|ed|ing)?|offload(?:s|ed|ing)?|cash(?:ed|es|ing)? out)\b"
SEND = r"\b(?:deposit(?:s|ed|ing)?|transfer(?:s|red|ring)?|mov(?:es|ed|ing)|sent|sends?)\b"
WHO = r"\b(?:team|foundation|project|treasury|founder|co-?founder|deployer|investor|funds?|capital|ventures?|vc|market ?maker|labs?|insiders?|institutions?|a16z|paradigm|wintermute|dwf|jump|amber|cumberland|galaxy|multicoin|polychain|pantera|dragonfly|alameda|ftx|three arrows|3ac|gsr|flow traders|blockchain capital|hashed|delphi|arrington)\b"
PERP = r"\bshort(?:s|ed|ing)?\b|\blong(?:s|ed|ing)?\b|perp|leverag|liquidat|\b\d+x\b|hyperliquid|margin"
ZSELL, ZSEND = r"卖出|抛售|出售|减持|清仓|售出|抛出|套现", r"转入|存入|转至|充值|充入|转移至|转到|转出至|发送至"
ZWHO = r"团队|项目方|基金会|金库|创始人|投资人|投资者|投资机构|投资方|机构|基金|资本|做市商|部署者|实验室|Labs|Capital|Ventures|Wintermute|DWF|Jump|Amber|Cumberland|Galaxy|Multicoin|Polychain|Pantera|Dragonfly|Alameda|FTX|三箭|GSR|a16z|Paradigm|Flow Traders|Hashed"
ZPERP = r"做空|做多|空单|多单|合约|杠杆|爆仓|开空|开多|永续|清算"
MUL = {"k": 1e3, "m": 1e6, "b": 1e9, "万": 1e4, "亿": 1e8, "": 1}


def usd(s):
    v = [float(a.replace(",", "")) * MUL[b.lower()] for a, b in re.findall(r"\$\s?([\d,]+(?:\.\d+)?)\s?([KMBkmb]?)", s) if a.strip(",")]
    v += [float(a.replace(",", "")) * MUL[b] for a, b in re.findall(r"([\d,]+(?:\.\d+)?)\s?(万|亿)?\s?(?:美元|美金|USDT)", s) if a.strip(",")]
    return max(v, default=np.nan)


def read(ch, x):
    """(coin, dollars, names a team or fund) of every spot sell in a post."""
    zh = ch in ("theblockbeats", "ai_9684xtpa")
    who = bool(re.search(WHO, x, re.I) or zh and re.search(ZWHO, x))
    out = {}
    for s in re.split(r"\n+|(?<=[.!?;])\s+|[。；！？]", x):
        if re.search(PERP, s, re.I) or zh and re.search(ZPERP, s):
            continue
        m = [k.start() for k in re.finditer(SELL + ("|" + ZSELL if zh else ""), s, re.I)]
        if not m:
            m = [k.start() for k in re.finditer(SEND + ("|" + ZSEND if zh else ""), s, re.I)] if re.search(EXN, s, re.I) else []
            if m and re.search(r"withdr|from (?:binance|okx|bybit|coinbase|kraken|kucoin|gate|bitget)", s, re.I) or zh and re.search(r"提出|提取|提币|从(?:币安|Binance|OKX|欧易|Bybit|Coinbase)", s, re.I):
                m = []
        if not m:
            continue
        tick = [(k.start(), k.group(1).upper()) for k in re.finditer(r"\$([A-Za-z][A-Za-z0-9]{1,14})\b", s)]
        if zh:
            tick += [(k.start(1), k.group(1).upper()) for k in re.finditer(r"(?:枚|万|亿)\s?\$?([A-Za-z][A-Za-z0-9]{1,14})\b", s)]
        if ch == "OnchainLens":
            tick += [(k.start(1), k.group(1)) for k in re.finditer(r"[\d,.]+[KMB]?\s\$?([A-Z][A-Z0-9]{1,14})\b", s)]
        tick = sorted({t for t in tick if t[1] not in SKIP})
        if not tick:
            continue
        # what was bought with the money is not sold
        cut = re.search(r"\b(?:to buy|and bought|for|swap(?:ped)? (?:for|into)|into)\s[^$]*\$[A-Za-z]|买入|换成|兑换|购买", s[m[0]:])
        lim = m[0] + cut.start() if cut and not zh else (m[0] + cut.start() if cut else 10**9)
        for p, c in tick:
            if p < lim:
                out.setdefault(c, usd(s))
    return [(c, v, who) for c, v in out.items()]


if __name__ == "__main__":
    rows = []
    for ch in ("theblockbeats", "lookonchainchannel", "OnchainLens", "ai_9684xtpa"):
        seen = set()
        for line in (L / f"tg_{ch}.jsonl").open(encoding="utf8"):
            p = json.loads(line)
            if p["id"] in seen or not p["x"]:
                continue
            seen.add(p["id"])
            rows += [(ch, p["id"], p["t"], p["edited"], *e) for e in read(ch, p["x"])]
    E = pd.DataFrame(rows, columns=["ch", "id", "t", "edited", "coin", "usd", "team"])
    E["t"] = pd.to_datetime(E.t).dt.tz_localize(None)
    E = E[E.t >= "2022-12-01"].sort_values("t").reset_index(drop=True)
    E.to_parquet(H / "data/my_events.parquet")
    print(len(E), E.groupby("ch").team.agg(["size", "sum"]).to_dict(), "coins", E.coin.nunique())
    print(E[E.team].groupby(E.t.dt.year).size().to_dict(), "edited among team", round(float(E[E.team].edited.mean()), 3))
    print(E[E.team].coin.value_counts().head(25).to_dict())
    for i in E[E.team].sample(6, random_state=2).itertuples():
        print(i.ch, i.id, i.coin, i.usd)
