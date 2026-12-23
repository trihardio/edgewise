"""Chinese on-chain flashes (BlockBeats, ai_9684xtpa) -> the same event table. Rules are the English ones translated; the headline decides."""
import re

import pandas as pd

from ev import posts
from parse import NOT, SAME, num

EXN = r"(?:binance|币安|okx|欧易|okex|bybit|coinbase|kraken|kucoin|gate|htx|huobi|火币|bitget|upbit|bithumb|robinhood|bitfinex|mexc|crypto\.com|ceffu|cex|交易所|ftx|crypto com)"
BEAR = re.compile(rf"卖出|出售|抛售|清仓|减持|做空|砸盘|抛出|售出|割肉|空单|空头|(?:存入|转入|充值|充入|转移|转至|打入|转账|发送|转到|转出).{{0,60}}?{EXN}|向\s?{EXN}.{{0,20}}?(?:存入|转入|充值|充入|转移|转账|打入)", re.I)
BULL = re.compile(rf"买入|增持|购入|建仓|做多|抄底|加仓|囤积|购买|多单|多头|(?:从|自)\s?.{{0,30}}?{EXN}.{{0,30}}?(?:提取|提出|提币|转出|提走|提现|取出)|(?:提取|提出|提币|提走|提现)", re.I)
TEAM = re.compile(r"团队|基金会|项目方|投资方|投资机构|机构|创始人|创投|部署者|开发者|做市商|解锁|归属|国库|jump|wintermute|dwf|a16z|paradigm|multicoin|polychain|pantera|dragonfly|amber|cumberland|galaxy|三箭|alameda|ftx", re.I)
SMART = re.compile(r"聪明钱|胜率|获利|盈利")
TICK = re.compile(r"(?:枚|个|颗)\s?\$?([A-Za-z][A-Za-z0-9]{1,11})(?![a-z])|\$([A-Za-z][A-Za-z0-9]{1,11})\b")
USD = re.compile(r"([\d,.]+)\s?(万|亿)?\s?(?:美元|美金|美刀|刀|USD\b|U\b)")
SEEN = re.compile(r"监测|鲸|聪明钱|地址|链上|Arkham|Etherscan|数据显示|钱包", re.I)
BAD = NOT | {"NFT", "BLOCKBEATS", "ETF", "CEX", "DEX", "TVL"}


def events_zh(ch):
    out = []
    for i, t, ed, x in posts(ch)[["id", "t", "edited", "x"]].itertuples(index=False):
        x = re.sub(r"https?://\S+|原文链接|BlockBeats 消息，[\d 月日]+，", " ", x)
        if not SEEN.search(x) or re.search(r"增发|铸造|销毁|ETF|清算|爆仓|黑客|攻击", x[:60]):
            continue
        parts = [p for p in re.split(r"[。\n]", x) if p.strip()]
        seen = set()
        for s in parts[:4]:
            b, a = BULL.search(s), BEAR.search(s)
            if not (a or b):
                continue
            side = 1 if b and not a else -1 if a and not b else (1 if b.start() < a.start() else -1)
            v = [num(p) * dict(万=1e4, 亿=1e8).get(u, 1) for p, u in USD.findall(s)]
            for k in TICK.findall(s):
                c = SAME.get((k[0] or k[1]).upper(), (k[0] or k[1]).upper())
                if c in BAD or c in seen:
                    continue
                seen.add(c)
                out.append((ch, i, t, ed, c, side, max(v, default=0.0), bool(TEAM.search(x)), bool(SMART.search(x)), bool(re.search("做多|做空|多单|空单|多头|空头|杠杆", s)), len(seen) == 1, s[:90]))
    return pd.DataFrame(out, columns="ch id t edited coin side usd team smart perp first s".split())


if __name__ == "__main__":
    import sys
    for c in sys.argv[1:]:
        E = events_zh(c)
        print(c, len(E), E.t.min(), E.t.max(), E.groupby(["side", "team"]).size().to_dict(), E.coin.value_counts().head(12).to_dict())
        for r in E[~E.coin.isin(["BTC", "ETH", "SOL"])].sample(12, random_state=3).itertuples():
            print(r.side, r.coin, int(r.usd / 1e3), "T" if r.team else "-", "P" if r.perp else "-", "|", r.s[:62])
