"""Team & Fund Exit on paper: short a coin when its team, a fund or a market maker sells it or sends it to an exchange (round 20).

The rule is the reviewer's "simple form" with his repairs, `scripts/research/round20/review_insider_crypto/r6_team.py` (`run`, holds of
42 and 84 bars, stop 0.5), copied and not changed (tests/test_team_fund_exit.py plays April 2026 again on the same posts and prices):
- Posts: the public web pages of three Telegram channels that label wallets, read with the lab's word rules. A `#` before a name is
  dropped first: `#Bitget` hid a post from the lab.
- Entry: the first 4-hour open (00, 04, ... UTC) at least 10 minutes after the post, on Binance perps that traded over $2m a day in the
  last 30 days. Short the coin with 10% of the account, long bitcoin and ether with 5% each. One trade a coin at a time, 1x at most.
- Exit: half after 7 days, half after 14. Seen 50% above entry at a 4-hour open, the short and its hedge close at the next one.
- The coins sold stay the coins sold: nothing is resized, so a short that goes wrong grows, as in a real account.
- Costs: 0.15% a side for a coin and 0.07% for bitcoin and ether, or the fee plus half the real spread when that is more; real funding.

Not the reviewer's rolling chain: that one picks 5 of 108 versions again every half year, some with ten look-alike coins as hedge. The
simple form has one hedge, no picks, and is the one his luck checks were made on. **The stop is what keeps the account alive**: without
it RAVE (April 2026, 1.01 to 25) takes more than all of it. It was chosen after RAVE was seen, and 2026 lost money.

BlockBeats is left out: the lab read it only up to November 2024, so the record of 2025 and 2026 is these three channels.
A look that a sleeping Mac missed takes the posts of the last 24 hours late (a day late made 22.5% a year in the review); older ones
are left. Its own 100,000 USDT account in `team_fund_exit.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import html
import logging
import re
import time
import urllib.request
from collections.abc import Iterable
from datetime import datetime
from typing import Any

from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import weekend_snapback as ws

log = logging.getLogger(__name__)
RULE, FILE = "crypto-team-fund-exit", "team_fund_exit.json"
BAR = 14_400
WAIT = 600                           # a post younger than this at the open belongs to the next open
HOLD = (42, 84)                      # bars: half out after 7 days, half after 14
STOP, SIZE, MIN_QV = 0.5, 0.1, 2e6
HEDGE = ("BTCUSDT", "ETHUSDT")
FEE, IMPACT, IMPACT_HEDGE = 5e-4, 1e-3, 2e-4
LATE = 6                             # bars a post may be late when the Mac slept
SETTLE = 20
RETRY = {"seen": 120, "posted": 900}  # seconds after a failed look at the prices, and at the posts
HALT = 28.0          # percent under the peak: 1.25 x the reviewer's worst fall of 22.3%; frozen 2026-12-24
TESTED = {"sharpe": 1.49, "year_pct": 32.5, "max_drawdown_pct": 22.3, "window": "2022-12 to 2026-12-22, 2026 -6.3%"}
# Bars are counted since 1970. seen, posted: the last bar whose prices and whose posts were dealt with. busy: {coin: first bar it is free}
BLANK: dict[str, Any] = fb.BLANK | {"balance": fb.EQUITY0, "seen": None, "posted": None, "open": [], "trades": [], "busy": {},
                                    "signals": [], "skipped": 0, "funding": 0.0, "cost": 0.0}

# ── the lab's word rules (insider_crypto/parse.py and zh.py), unchanged ──
HASH = re.compile(r"#(?=[A-Za-z一-鿿])")
LINK = re.compile(r"https?://\S+")
EX = (r"(?:#?\b(?:binance|okx|okex|bybit|coinbase|kraken|kucoin|gate|gateio|gate\.io|htx|huobi|bitget|upbit|bithumb|robinhood|bitfinex"
      r"|mexc|crypto\.com|ceff?u|cexs?|exchanges?|galaxy digital otc)\b)")
BULL = re.compile(
    r"\b(bought|buys?|buying|accumulat\w+|scooped|grabbed|longed|longing|went long|opened? (?:an? )?(?:\w+ )?longs?|long(?:s)? on"
    r"|increas\w+ (?:his|her|its|their|the)? ?long|added to (?:his|her|its|their|the)? ?long)\b"
    rf"|withdr\w+.{{0,120}}?{EX}|withdr\w+.{{0,60}}from", re.IGNORECASE | re.DOTALL)
BEAR = re.compile(
    r"\b(sold|sells?|selling|dump\w*|shorted|shorting|went short|opened? (?:an? )?(?:\w+ )?shorts?|short(?:s)? on|unloaded|offload\w*)\b"
    rf"|(?:deposit\w*|transferr\w+|moved|sent).{{0,120}}?(?:to|into) (?:\w+ )?{EX}", re.IGNORECASE | re.DOTALL)
TEAM = re.compile(
    r"\b(team|foundation|project|treasury|insiders?|deployer|developers?|devs?|co-?founders?|founders?|investors?|vesting|unlocked"
    r"|ventures?|capital|vc|a16z|andreessen|jump|wintermute|dwf|paradigm|multicoin|polychain|pantera|dragonfly|amber|cumberland|galaxy"
    r"|flowtraders|flow traders|gsr|market maker)\b", re.IGNORECASE)
PERP = re.compile(r"\blong|\bshort", re.IGNORECASE)
TICK = re.compile(r"\$([A-Za-z][A-Za-z0-9]{1,14})\b")
NOT = {"USDT", "USDC", "USD", "DAI", "USDE", "USDS", "FDUSD", "TUSD", "PYUSD", "USD1", "SUSDE", "XAUT", "PAXG", "GOLD", "USDH", "BUSD"}
SAME = {"STETH": "ETH", "WETH": "ETH", "WSTETH": "ETH", "WBTC": "BTC", "CBBTC": "BTC", "WEETH": "ETH", "WHYPE": "HYPE", "UBTC": "BTC",
        "UETH": "ETH", "KPEPE": "PEPE", "KBONK": "BONK", "KSHIB": "SHIB", "JITOSOL": "SOL"}
ZH_EX = (r"(?:binance|币安|okx|欧易|okex|bybit|coinbase|kraken|kucoin|gate|htx|huobi|火币|bitget|upbit|bithumb|robinhood|bitfinex|mexc"
         r"|crypto\.com|ceffu|cex|交易所|ftx|crypto com)")
ZH_BEAR = re.compile(
    r"卖出|出售|抛售|清仓|减持|做空|砸盘|抛出|售出|割肉|空单|空头"
    rf"|(?:存入|转入|充值|充入|转移|转至|打入|转账|发送|转到|转出).{{0,60}}?{ZH_EX}"
    rf"|向\s?{ZH_EX}.{{0,20}}?(?:存入|转入|充值|充入|转移|转账|打入)", re.IGNORECASE)
ZH_BULL = re.compile(
    r"买入|增持|购入|建仓|做多|抄底|加仓|囤积|购买|多单|多头"
    rf"|(?:从|自)\s?.{{0,30}}?{ZH_EX}.{{0,30}}?(?:提取|提出|提币|转出|提走|提现|取出)|(?:提取|提出|提币|提走|提现)", re.IGNORECASE)
ZH_TEAM = re.compile(
    r"团队|基金会|项目方|投资方|投资机构|机构|创始人|创投|部署者|开发者|做市商|解锁|归属|国库|jump|wintermute|dwf|a16z|paradigm|multicoin"
    r"|polychain|pantera|dragonfly|amber|cumberland|galaxy|三箭|alameda|ftx", re.IGNORECASE)
ZH_PERP = re.compile("做多|做空|多单|空单|多头|空头|杠杆")
ZH_TICK = re.compile(r"(?:枚|个|颗)\s?\$?([A-Za-z][A-Za-z0-9]{1,11})(?![a-z])|\$([A-Za-z][A-Za-z0-9]{1,11})\b")
ZH_SEEN = re.compile(r"监测|鲸|聪明钱|地址|链上|Arkham|Etherscan|数据显示|钱包", re.IGNORECASE)
ZH_NOT = NOT | {"NFT", "BLOCKBEATS", "ETF", "CEX", "DEX", "TVL"}
MAJORS = {"BTC", "ETH", "SOL", "USDC", "FDUSD", "TUSD", "BUSD", "USDE", "USD1"}  # the reviewer never shorts these


def sold(parts: Iterable[str], bull: re.Pattern[str], bear: re.Pattern[str], perp: re.Pattern[str], tick: re.Pattern[str],
         no: set[str]) -> list[str]:
    """The coins that a post says were sold. A coin counts once, by the first sentence that names it and has a side."""
    seen, out = set(), []
    for s in parts:
        b, a = bull.search(s), bear.search(s)
        if not (a or b):
            continue
        short = bool(a and (not b or a.start() <= b.start()))
        for m in tick.finditer(s):
            c = next(g for g in m.groups() if g).upper()
            c = SAME.get(c, c)
            if c in no or c in seen:
                continue
            seen.add(c)
            if short and not perp.search(s):
                out.append(c)
    return out


def english(x: str) -> list[str]:
    """Coins that a team or fund sold or sent to an exchange, by a post of Lookonchain or OnchainLens."""
    x = HASH.sub("", x)
    if re.search(r"ETFs?\b.*NetFlow", x, re.DOTALL) or "WeeklyReport" in x:
        return []
    x = LINK.sub(" ", x)
    return sold(re.split(r"(?<=[.!?])\s+(?=[A-Z@#$0-9])|\n+", x), BULL, BEAR, PERP, TICK, NOT) if TEAM.search(x) else []


def chinese(x: str) -> list[str]:
    """The same for a Chinese channel: the first four sentences decide."""
    x = re.sub(r"https?://\S+|原文链接|BlockBeats 消息，[\d 月日]+，", " ", HASH.sub("", x))
    if not (ZH_SEEN.search(x) and ZH_TEAM.search(x)) or re.search(r"增发|铸造|销毁|ETF|清算|爆仓|黑客|攻击", x[:60]):
        return []
    return sold([p for p in re.split(r"[。\n]", x) if p.strip()][:4], ZH_BULL, ZH_BEAR, ZH_PERP, ZH_TICK, ZH_NOT)


CHANNELS = {"lookonchainchannel": english, "OnchainLens": english, "ai_9684xtpa": chinese}

# ── public data ──
MSG = re.compile(r'data-post="[^"/]+/(\d+)"(.*?)<time datetime="([^"]+)" class="time"', re.DOTALL)
TXT = re.compile(r'js-message_text"[^>]*>(.*?)</div>', re.DOTALL)


def page(channel: str, before: int | None = None) -> str:
    """The public web preview of a channel: about 20 posts, the newest or those before an id. No account, no key."""
    url = f"https://t.me/s/{channel}" + (f"?before={before}" if before else "")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-research-reader"}), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def posts(channel: str, since: float, until: float) -> list[tuple[float, int, str]]:
    """(second, id, text) of every post after `since` up to `until`. The text is data: only the word rules above look at it."""
    got: dict[int, tuple[float, int, str]] = {}
    before = None
    for _ in range(10):
        rows = []
        for i, body, t in MSG.findall(page(channel, before)):
            m = TXT.findall(body)  # the last one: a quoted post stands before the answer
            text = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", m[-1]))) if m else ""
            rows.append((datetime.fromisoformat(t).timestamp(), int(i), text))
        if not any(x for _, _, x in rows):
            raise RuntimeError(f"t.me/s/{channel} gave no readable posts")
        got |= {i: (t, i, x) for t, i, x in rows}
        if min(rows)[0] <= since:
            return sorted(r for r in got.values() if since < r[0] <= until)
        before = min(i for _, i, _ in rows)
        time.sleep(0.5)
    raise RuntimeError(f"t.me/s/{channel} has more than 10 pages of new posts")


def listed() -> dict[str, str]:
    """{coin: its Binance USDT perp} of what trades now. 1000PEPE is PEPE."""
    out: dict[str, str] = {}
    for s in sorted(s["symbol"] for s in cn.get("exchangeInfo")["symbols"] if s.get("contractType") == "PERPETUAL"
                    and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING" and s.get("underlyingType", "COIN") == "COIN"):
        out.setdefault(re.sub(r"^1(?:000)+", "", s[:-4]), s)
    if not out.keys() >= {"BTC", "ETH"} or len(out) < 100:
        raise RuntimeError(f"Binance listed only {len(out)} coin perps")
    return out


def prices() -> dict[str, dict[str, float]]:
    q = ws.quotes()
    if not q.keys() >= set(HEDGE) or len(q) < 100:
        raise RuntimeError(f"Binance quoted only {len(q)} perps")
    return q


def volume(sym: str, b: int) -> float:
    """Average dollars a day over the 180 bars before `b`, as the review counts them; 0 when the last day had no trades."""
    rows = {int(r[0]) // (BAR * 1000): float(r[7]) for r in cn.klines(sym, "4h", (b - 180) * BAR, 181)}
    if not rows:
        raise RuntimeError(f"no 4-hour bars for {sym}")
    return sum(v for x, v in rows.items() if x < b) / 30 if any(rows.get(x) for x in range(b - 5, b + 1)) else 0.0


# ── the account ──
def side_cost(sym: str, quote: dict[str, float] | None) -> float:
    return FEE + max(IMPACT_HEDGE if sym in HEDGE else IMPACT, quote["spread_pct"] / 200 if quote else 0.0)


def pay(L: dict[str, Any], t: dict[str, Any], sym: str, dollars: float, cost: float = 0.0) -> None:
    """Book a gain (or funding) and a cost on a trade and on the account."""
    t["pnl"] += dollars - cost
    t["cost"] += cost
    L["balance"] += dollars - cost
    L["cost"] += cost
    L["coins"][sym] = L["coins"].get(sym, 0.0) + dollars - cost


def mark(L: dict[str, Any], q: dict[str, dict[str, float]]) -> float:
    """Every leg at the middle price of this moment. A perp that is gone keeps its last price. Returns the account's value."""
    legs = [leg for t in L["open"] for leg in t["legs"]]
    for leg in legs:
        leg["price"] = ws.mid(q[leg["sym"]]) if leg["sym"] in q else leg["price"]
    return L["balance"] + sum(leg["qty"] * (leg["price"] - leg["entry"]) for leg in legs)


def close(L: dict[str, Any], t: dict[str, Any], halves: int, q: dict[str, dict[str, float]], now: float, why: str) -> None:
    """Close one or both halves that are left, the short and its hedge together."""
    for leg in t["legs"]:
        part = leg["qty"] * halves / len(t["left"])
        pay(L, t, leg["sym"], part * (leg["price"] - leg["entry"]), abs(part) * leg["price"] * side_cost(leg["sym"], q.get(leg["sym"])))
        leg["qty"] -= part
    t["left"] = sorted(t["left"])[halves:]
    t["exits"].append({"t": now, "halves": halves, "price": t["legs"][0]["price"], "why": why})
    if not t["left"]:
        L["open"].remove(t)
        L["trades"].append({"symbol": f"BINANCE:{t['legs'][0]['sym']}.P", "side": "short", "closed": now, "entry": t["legs"][0]["entry"],
                            **{k: t[k] for k in ("opened", "post", "late", "exits")},
                            **{k: round(t[k], 4) for k in ("size", "funding", "cost", "pnl")},
                            "ret_pct": round(100 * t["pnl"] / t["size"], 4)})


def book(L: dict[str, Any], q: dict[str, dict[str, float]], now: float) -> None:
    """Bring the account's value, its peak and the day's row up to date."""
    L["equity"] = mark(L, q)
    L["peak"] = max(L["peak"], L["equity"])
    held = cn.positions([leg for t in L["open"] for leg in t["legs"]], L["equity"])
    L["positions"] = {s: p for s, p in held.items() if p["qty"] > 0}
    short = [p for p in held.values() if p["qty"] < 0]
    cr.record(L, now, -sum(p["qty"] * p["price"] for p in short), len(short))


def look(L: dict[str, Any], b: int, now: float) -> None:
    """What is held: funding, the stop at every open since the last look, the halves that are due, and the stop rule of the account."""
    L["since"], q = L["since"] or now, {}
    if L["open"]:
        q = prices()
        coins = sorted({t["legs"][0]["sym"] for t in L["open"]})
        if lost := {*coins} - q.keys():
            lost &= set(listed().values())
        if lost:
            raise RuntimeError(f"no quote for {', '.join(sorted(lost))}, which still trades")
        n = min(b - L["seen"], 1_400)
        opens = cn.every(lambda s: {int(r[0]) // (BAR * 1000): float(r[1]) for r in cn.klines(s, "4h", (b - n) * BAR, n + 1)}, coins,
                         "4-hour bars")
        paid = min(t["paid"] for t in L["open"])
        stamps = cn.funding({*coins, *HEDGE}, paid)
        if dry := [s for s in stamps if s in q and paid // (2 * BAR) < now // (2 * BAR) and not any(x[0] > paid for x in stamps[s])]:
            raise RuntimeError(f"the funding of {', '.join(dry[:5])} is not posted")  # every perp pays at least each 8 hours
        for t in L["open"]:
            for leg in t["legs"]:
                f = -sum(leg["qty"] * (m or leg["price"]) * rate for s, rate, m in stamps[leg["sym"]] if t["paid"] < s <= now)
                pay(L, t, leg["sym"], f)
                t["funding"], L["funding"] = t["funding"] + f, L["funding"] + f
            t["paid"] = now
        mark(L, q)
        for t in L["open"]:
            row = opens[t["legs"][0]["sym"]] | ({} if b in opens[t["legs"][0]["sym"]] else {b: t["legs"][0]["price"]})
            hit = next((x for x in range(L["seen"] + 1, b + 1) if row.get(x, 0.0) / t["legs"][0]["entry"] - 1 > STOP), None)
            if hit is not None and t["stop"] is None:
                t["stop"], t["left"] = hit, [min(h, hit + 1) for h in t["left"]]
        for t in list(L["open"]):
            if halves := sum(h <= b for h in t["left"]):
                close(L, t, halves, q, now, "time" if t["stop"] is None else "stop")
    if mark(L, q) <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        for t in list(L["open"]):
            close(L, t, len(t["left"]), q, now, "stop rule")
    L["busy"] = {c: x for c, x in L["busy"].items() if x > b}
    L["seen"] = b
    book(L, q, now)


def take(L: dict[str, Any], b: int, now: float) -> None:
    """The posts that came in since the last look: short what a team or a fund sold."""
    last = b - 1 if L["posted"] is None else L["posted"]
    first = max(last, b - LATE - 1)
    L["skipped"] += first - last
    found = [(t, ch, i, c) for ch, read in CHANNELS.items() for t, i, x in posts(ch, first * BAR - WAIT, b * BAR - WAIT) for c in read(x)]
    if found:
        perps, q = listed(), prices()
        for t, ch, i, coin in sorted(found, key=lambda f: f[0]):
            sym, value = perps.get(coin), mark(L, q)
            if coin in MAJORS or sym not in q:
                why = "not a coin it can short on Binance"
            elif volume(sym, b) <= MIN_QV:
                why = "trades under $2m a day"
            elif L["busy"].get(coin, 0) > b:
                why = "already traded in the last 14 days"
            elif value <= 0 or sum(p["size"] * len(p["left"]) / len(HOLD) for p in L["open"]) / value + SIZE > 1.0001:
                why = "the account is full"
            else:
                why, size = None, SIZE * value
                legs = [{"sym": s, "qty": part * size / ws.mid(q[s]), "entry": ws.mid(q[s]), "price": ws.mid(q[s])}
                        for s, part in ((sym, -1.0), (HEDGE[0], 0.5), (HEDGE[1], 0.5))]
                new = {"opened": now, "post": f"https://t.me/{ch}/{i}", "late": b - int(-(-(t + WAIT) // BAR)), "size": size, "legs": legs,
                       "left": [b + h for h in HOLD], "stop": None, "paid": now, "pnl": 0.0, "cost": 0.0, "funding": 0.0, "exits": []}
                L["open"].append(new)
                L["busy"][coin] = b + max(HOLD)
                for leg in legs:
                    pay(L, new, leg["sym"], 0.0, abs(leg["qty"]) * leg["price"] * side_cost(leg["sym"], q[leg["sym"]]))
            L["signals"].append({"t": t, "post": f"https://t.me/{ch}/{i}", "coin": coin, "refused": why})
        L["signals"] = L["signals"][-100:]
        book(L, q, now)
    L["posted"] = b


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: one look every 4 hours. Between them it returns without network."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    b = int(now // BAR)
    if now % BAR < SETTLE:
        return
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if L["killed"] or now < L["next_try"] or L["seen"] == L["posted"] == b or bot.lid_closed():
            return
        for step, key in ((look, "seen"), (take, "posted")):  # a channel that does not answer must not hold up a stop
            if L[key] == b or L["killed"]:
                continue
            new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
            try:
                step(new, b, now)
                new["error"], new["next_try"], L = None, 0.0, new
                bot._write(FILE, L)
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("team and fund exit paper job failed")
                L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY[key]
                bot._write(FILE, L)
                break


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the closed trades and the last posts with what was done. No network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    held = cn.positions([leg for t in L["open"] for leg in t["legs"]], L["equity"])
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "WIN", "venue": "crypto", "halt_pct": HALT,
        "positions": [{"symbol": f"BINANCE:{s}.P", "side": "long" if p["qty"] > 0 else "short", **p}
                      for s, p in sorted(held.items(), key=lambda kv: -abs(kv[1]["weight"]))],
        "open": [{"symbol": f"BINANCE:{t['legs'][0]['sym']}.P", "entry": t["legs"][0]["entry"], "price": t["legs"][0]["price"],
                  "stop": t["legs"][0]["entry"] * (1 + STOP), "due": [h * BAR for h in t["left"]],
                  **{k: t[k] for k in ("opened", "post", "size", "pnl")}} for t in L["open"]],
        "signals": L["signals"][-30:][::-1], "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]), "skipped_bars": L["skipped"]}
