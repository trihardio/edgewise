"""Step 1: the event table from Upbit's own trade notices (titles + first_listed_at only, no price is read).

Source: data/cache/news_events/upbit_trade_notices.json (833 notices from the public endpoint
https://api-manager.upbit.com/api/v1/announcements?category=trade, cached by pump round 1). Each notice carries
`first_listed_at` (first publication, to the second, KST +09:00) and `listed_at` (last edit). The event time is
first_listed_at converted to UTC; an edited notice keeps its first publication time, so its edited title still
dates the original notice.

Types (one row per notice and coin):
  LIST_KRW     new trading support / digital asset added, the title names the KRW (원화) market
  LIST_NONKRW  same, title names only BTC and/or USDT markets (control: no won-market retail flow)
  CAUTION      유의 종목 지정 (caution designation); extensions, releases and "kept" notices are excluded
  DELIST       거래지원 종료 (end of trading support) for the coin or its KRW market; BTC/ETH/USDT-market-only
               removals, corrections and liquidation follow-ups are excluded
A ticker repeated in the same type within 30 days is one event (follow-up notices). Stablecoins and gold tokens
are not coins here. Binance USDT-M perp: ticker, 1000-, 1000000- or 1M-prefixed (round 10 mapping).
`perp_exists`: the perp has >= 25 traded 1h bars before the notice and one in the 24 h before it (bars read with a
filter time < notice, volume only). Window: design < 2024-07-01 <= holdout < 2026-11-01 <= after.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "crypto_round10" / "event_shorts"))
import lib as r10  # noqa: E402  (round 10 perp list + file fallback)

ROOT = HERE.parents[4]
NOTICES = ROOT / "data" / "cache" / "news_events" / "upbit_trade_notices.json"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "korean_notices"
CUT = pd.Timestamp("2024-07-01", tz="UTC")
END = pd.Timestamp("2026-11-01", tz="UTC")
PERPS = set(r10.all_perps())
NOT_COIN = {"USDT", "USDC", "USDS", "FDUSD", "USD1", "DAI", "TUSD", "USDE", "PYUSD", "OUSD", "USDP", "BUSD",
            "PAXG", "XAUT", "KRW", "BTC", "ETH", "KST", "UTC"}
TICK = r"(?=[0-9]*[A-Z])[A-Z0-9]{1,12}"                              # 1INCH, 0G, 2Z, T, VANA
GROUP = re.compile(rf"^\s*(?:[^,()]*?\s)?({TICK})\s*$")               # "TICKER" or "korean name TICKER"
BODIES = ROOT / "data" / "cache" / "round11_korean_notices" / "bodies"


def tickers(title: str) -> list[str]:
    """Tickers named in parentheses: '(VANA)', '(ALT, PYTH)', '(가스 GAS, 온톨로지가스 ONG)'. Groups that are not
    a pure ticker list (market lists, dates, edit notes) are skipped. Fallback 'PUFFER(퍼퍼)': Latin tokens."""
    out = []
    for g in re.findall(r"\(([^()]*)\)", title):
        if re.search(r"(KRW|BTC|USDT|ETH|원화)[^()]*마켓", g):
            continue
        parts = [p for p in g.split(",") if p.strip()]
        ms = [GROUP.match(p) for p in parts]
        if parts and all(ms):
            out += [m.group(1) for m in ms]
    return out or token_tickers(title)


def token_tickers(text: str) -> list[str]:
    """Delisting and caution titles also use 'FUN, RISE 거래지원 종료', 'LUNA 유의 종목 지정' and 'XMR(모네로)' forms:
    take every Latin ticker token."""
    t = re.sub(r"\([^()]*\d{2}[:/.]\d{2}[^()]*\)", "", text)        # drop date/time groups
    return [x for x in re.findall(rf"(?<![A-Za-z0-9])({TICK})(?![A-Za-z0-9])", t) if x not in NOT_COIN]


def body_tickers(i: int) -> list[str]:
    """Multi-coin notices ('(18종)'): tickers in the cached body (fetch_bodies.py), 'name(TICKER)' form only."""
    f = BODIES / f"{i}.json"
    if not f.exists():
        return []
    b = json.loads(f.read_text())["body"]
    return [x for x in re.findall(rf"\(({TICK})\)", b) if x not in NOT_COIN]


def classify(title: str) -> str | None:
    krw = bool(re.search(r"KRW|원화", title))
    if re.search(r"신규 거래지원|신규 상장|디지털 자산 추가|마켓 추가", title):
        if krw:
            return "LIST_KRW"
        if re.search(r"BTC|USDT|비트코인|테더", title):
            return "LIST_NONKRW"
        return None   # no market named (3 notices, all 2026-11-24 or later)
    if re.search(r"유의\s?종목\s?지정", title) and not re.search(r"해제|연장|유지", title):
        return "CAUTION"
    if re.search(r"거래\s?지원\s?종료|페어 제거", title) and not re.search(r"정정|청산 절차|연기|철회|취소", title):
        market_only = re.search(r"(BTC|ETH|USDT|비트렉스)\s?마켓|/(BTC|ETH|USDT)\b", title) and not krw
        return None if market_only else "DELIST"
    return None


def perp_status(perp: str, t: pd.Timestamp) -> tuple[bool, str | None, int]:
    f = r10.perp_file(perp)
    if not f.exists():
        return False, None, 0
    v = pd.read_parquet(f, columns=["quote_volume"], filters=[("time", "<", t)])
    v = v[v["quote_volume"] > 0]
    if v.empty:
        return False, None, 0
    assert v.index.max() < t
    first = v.index[0]
    ok = len(v) >= 25 and v.index[-1] >= t - pd.Timedelta(hours=24)
    return ok, first.isoformat(), len(v)


def build() -> pd.DataFrame:
    notes = sorted(json.loads(NOTICES.read_text()), key=lambda x: x["first_listed_at"])
    rows, last = [], {}
    for x in notes:
        ti = x["title"]
        typ = classify(ti)
        if typ is None:
            continue
        t = pd.Timestamp(x["first_listed_at"]).tz_convert("UTC")
        tks = token_tickers(ti) if typ in ("DELIST", "CAUTION") else tickers(ti)
        if not tks:
            tks = body_tickers(x["id"])
        if not tks:
            rows.append(dict(id=x["id"], t=t, type=typ, ticker=None, title=ti, note="no ticker in title"))
            continue
        for tk in dict.fromkeys(tks):
            if tk in NOT_COIN:
                continue
            prev = last.get((typ, tk))
            last[(typ, tk)] = t
            if prev is not None and t - prev < pd.Timedelta(days=30):
                continue   # follow-up notice of the same event
            rows.append(dict(id=x["id"], t=t, type=typ, ticker=tk, title=ti, note=""))
    e = pd.DataFrame(rows)
    e["perp"] = [next((p for p in (f"{k}USDT", f"1000{k}USDT", f"1000000{k}USDT", f"1M{k}USDT") if p in PERPS), None)
                 if isinstance(k, str) else None for k in e.ticker]
    st = [perp_status(p, t) if p else (False, None, 0) for p, t in zip(e.perp, e.t)]
    e["perp_exists"] = [s[0] for s in st]
    e["perp_first_bar"] = [s[1] for s in st]
    e["perp_age_days"] = [(t - pd.Timestamp(s[1])).total_seconds() / 86400 if s[1] else None for t, s in zip(e.t, st)]
    e["window"] = ["design" if t < CUT else "holdout" if t < END else "after" for t in e.t]
    e["t_kst"] = [t.tz_convert("Asia/Seoul").isoformat() for t in e.t]
    e["url"] = [f"https://upbit.com/service_center/notice?id={i}" for i in e.id]
    return e


def main():
    e = build()
    OUT.mkdir(parents=True, exist_ok=True)
    e.to_csv(OUT / "events.csv", index=False)
    s = e[e.ticker.notna()].groupby(["type", "window"]).agg(events=("ticker", "size"), with_perp=("perp", lambda p: p.notna().sum()),
                                                            tradable=("perp_exists", "sum")).reset_index()
    print(s.to_string(index=False))
    print("notices with no ticker in title:", int(e.ticker.isna().sum()), e[e.ticker.isna()].type.value_counts().to_dict())


if __name__ == "__main__":
    main()
