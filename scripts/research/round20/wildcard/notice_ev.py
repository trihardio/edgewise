"""Binance notices -> events (tag, coin, release time, before/after value). Coins from the title, or from the table in the text for rule changes."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).parent / "data"; S = Path(__file__).parents[1] / "statarb/data"
C = pd.read_csv(S / "coins.csv"); base = {}
for i, s in enumerate(C.symbol):
    b = re.sub(r"^(1000000|100000|10000|1000|1M)", "", s[:-4]) if s.endswith("USDT") else s; base.setdefault(b, i); base.setdefault(s[:-4], i)
AMB = set("AI ID U T S G W IP ME NFT VIP APR APY AMA SEA CIS EU UK API USD WIN ONE SUN GAS FUN HOT KEY ACE HIGH TRADE MOVE PEOPLE REAL SUPER POWER PORTAL OM A B C D F H M Q X Y Z IO RE HOME LIVE NEW BNB BTC ETH USDC TRY EUR BANK CAKE MASK TON NOT OG DATA FOR UP DOWN".split())
def coins(t):
    a = set(re.findall(r"\(([A-Z0-9]{1,12})\)", t)); w = set(re.findall(r"\b[A-Z0-9]{2,16}\b", t)); r = {x for x in a if x in base}
    for x in w:
        y = re.sub(r"(USDT|USDC|BUSD|FDUSD)$", "", x)
        if (y in base and y not in AMB) or (y != x and y in base): r.add(y)
    return {x for x in r if x not in ("USDC", "BTCDOM", "DEFI", "FOOTBALL", "BLUEBIRD")}
TAG = dict(upgrade=r"network upgrade|hard fork|mainnet (upgrade|swap)|will support the .*(upgrade|fork)", learn=r"learn & earn|learn and earn|complete.*quiz", creator=r"creatorpad|creator pad|binance square",
    contest=r"competition|tournament|trade .*share|and share|prize pool|to win", earn=r"simple earn|locked staking|flexible products|locked products|savings|defi staking|on-chain yields|staking", loan=r"loanable|flexible loan|crypto loan|vip loan|binance loans",
    margin_add=r"margin (will )?add|margin adds|adds? .*(on|to) (cross|isolated)? ?margin|new pairs on margin|isolated margin", coll=r"collateral ratio", lev=r"margin tiers?|leverage", tick=r"tick size", fundclock=r"funding rate|settlement freq", spot_pair=r"adds? .*trading pair|new trading pair|opens? trading for|lists? .*pairs",
    pair_off=r"removal of (spot )?trading pairs", delist=r"will delist|delisting", airdrop=r"airdrop", launchpool=r"launchpool", swap=r"token swap|rebrand|redenominat|contract swap", monitoring=r"monitoring tag", futures_new=r"futures will launch|will launch .*perpetual", wallet=r"wallet maintenance|deposits and withdrawals|deposits? .*(suspen|resum)",
    autoinvest=r"auto-invest", convert=r"convert", options=r"options", completes=r"^binance completes", will_list=r"will list|^binance lists?", bot=r"trading bot|grid", copy=r"copy trading", burn=r"burn")
T = pd.concat([pd.read_csv(f, sep="\t", header=None, names=["cat", "ms", "code", "title"], quoting=3, dtype=dict(code=str)) for f in sorted((D / "notice").glob("*.tsv")) if f.stem.isdigit()]).drop_duplicates("code").dropna(subset=["title"])
def body(code):
    f = D / "notice/body" / f"{code}.txt"; return f.read_text(encoding="utf8") if f.exists() else ""
num = lambda s: float(s.replace(",", "").rstrip("%x"))
def table(txt, kind):
    """Rows of the before/after table: ratio (45%|55%), tick (0.001|0.0001)."""
    p = [q.strip().replace("&nbsp;", "").replace("\xa0", "") for q in txt.split("|")]; p = [q for q in p if q]; out = []
    for a, b, c in zip(p, p[1:], p[2:]):
        if kind == "coll" and re.fullmatch(r"[A-Z0-9]{1,12}", a) and re.fullmatch(r"[\d.]+%", b) and re.fullmatch(r"[\d.]+%", c): out.append((a, num(b), num(c)))
        if kind == "tick" and re.fullmatch(r"[A-Z0-9]{3,20}", a) and re.fullmatch(r"0?\.?\d[\d.]*", b) and re.fullmatch(r"0?\.?\d[\d.]*", c): out.append((re.sub("(USDT|USDC|BUSD)$", "", a), num(b), num(c)))
    return out
def events():
    r = []
    for x in T.itertuples():
        t = x.title; low = t.lower(); tags = [k for k, p in TAG.items() if re.search(p, low)] or ["other"]; cs = coins(t); txt = body(x.code) if {"coll", "tick", "lev", "loan", "fundclock", "margin_add"} & set(tags) else ""
        for k in tags:
            if k in ("coll", "tick") and txt:
                tb = table(txt, k)
                for a, b, c in tb:
                    if a in base and b != c: r.append((k + ("_up" if c > b else "_dn"), base[a], x.ms, x.code, b, c, len(tb)))
                continue
            use = cs
            if k in ("lev", "fundclock", "loan") and not cs and txt:
                h = txt.split("Please Note")[0]; use = {re.sub("USDT$", "", y) for y in re.findall(r"\b([A-Z0-9]{2,16}USDT)\b", h)} if k != "loan" else {y for y in re.findall(r"(?<=[|,: ])([A-Z0-9]{2,10})(?=[|,. ])", h)} - AMB
            for a in use:
                if a in base: r.append((k, base[a], x.ms, x.code, np.nan, np.nan, len(use)))
    e = pd.DataFrame(r, columns="tag i ms code before after n".split()).drop_duplicates(["tag", "i", "ms"]); return e
if __name__ == "__main__":
    e = events(); e["y"] = pd.to_datetime(e.ms, unit="ms").dt.year; e.to_parquet(D / "notice_ev.parquet"); print(len(T), "notices", len(e), "events"); print(e[e.y >= 2020].pivot_table(index="tag", columns="y", values="i", aggfunc="size", fill_value=0).to_string())
