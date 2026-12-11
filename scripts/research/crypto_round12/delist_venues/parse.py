"""F3 step 2: parse Bybit and OKX delisting notices into one row per (notice, coin) with a keep / drop decision.

Inputs: raw pages and article text cached by fetch_notices.py / fetch_bodies.py (data/cache/round12_delist/).
Output (build): data/results/research/crypto_round12/delist_venues/notices.csv

Notice time (t_notice, UTC): the LATER of the venue's two stamps (Bybit dateTimestamp / publishTime, OKX businessPTime /
pTime), so no trade can enter before the notice was public. If the two stamps differ by more than 24 h, or the only stamp
is the single Bybit dateTimestamp of a notice with no publishTime, the notice is kept in the list but flagged
(time_flag) and left out of the trade sets when the flag is "conflict" (the true public time is unknown).

Kept = the notice delists a coin: its spot USDT pair(s) (all named pairs of the coin incl. the USDT one) or its USDT
perpetual. Dropped (reason recorded): leveraged tokens, collateral / borrowing / lending / margin-only, Alpha / Web3,
earn products, expiry or pre-market futures, inverse / USDC-only contracts, non-USDT pair removals (the coin stays
listed in USDT), rebrands / token swaps / relistings / postponements / network support, BUSD wind-down, plans.
"""
from __future__ import annotations

import re
from pathlib import Path

import fetch_bodies as fb
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "data" / "cache" / "round12_delist"
OUT = ROOT / "data" / "results" / "research" / "crypto_round12" / "delist_venues"
STABLES = {"USDT", "USDC", "USD", "DAI", "EUR", "BTC", "ETH", "BUSD", "TUSD", "FDUSD", "BRL", "TRY", "USDE", "EURT"}
TK = r"[A-Z0-9]{1,20}"
DROP_TITLE = [
    (r"Leveraged", "leveraged tokens"), (r"Collateral|Borrow|Lending|Discontinuation", "collateral/borrow/lending"),
    (r"Margin Trading|Spot Margin|margin trading pairs?\b(?! and perp)", "margin-only"), (r"\bAlpha\b", "Bybit Alpha (not a spot/perp listing)"),
    (r"Relisting|Notice of Delisting and Relisting", "relisting"), (r"[Rr]ebrand|token swap|Token Swap", "rebrand/token swap"),
    (r"Cease Support|Network|Web3|Early termination|Termination|Earn|Shark|Process", "network/product/earn notice"),
    (r"BUSD", "BUSD wind-down"), (r"Inverse", "inverse contract"), (r"expiry futures", "expiry futures"),
    (r"pre-market|Pre-", "pre-market futures"), (r"postpone|delay|Postpone|Delay", "postponement"),
    (r"Repurchase|Protection", "user-protection plan (not the delisting itself)"),
    (r"Options|options", "options"),
]


TECH = re.compile(r"migrat|rebrand|re-brand|token merger|token swap|contract swap|new token|changes in the token contract", re.IGNORECASE)


def body(venue: str, n: int) -> str:
    f = CACHE / f"body_{venue}_{n}.txt"
    return f.read_text() if f.exists() else ""


def norm_ticker(t: str) -> str:
    return re.sub(r"^(1000000|1000|1M)", "", t)


def stamps(r: dict) -> tuple[pd.Timestamp, str]:
    a = pd.Timestamp(r["t_a"], unit="ms", tz="UTC")
    if r["t_b"] is None or pd.isna(r["t_b"]):
        return a, "single"
    b = pd.Timestamp(int(r["t_b"]), unit="ms", tz="UTC")
    return (max(a, b), "ok" if abs(b - a) <= pd.Timedelta(hours=24) else "conflict")


def usdt_perps(text: str) -> list[str]:
    """Tickers whose USDT linear perpetual the text names (XUSDT, X-USDT-SWAP, X-USDT)."""
    out = re.findall(rf"\b({TK}?)-?USDT(?:-SWAP)?\b", text)
    return [x for x in dict.fromkeys(out) if x and x not in STABLES]


def spot_pairs(text: str) -> dict[str, set[str]]:
    d: dict[str, set[str]] = {}
    for b, q in re.findall(rf"\b({TK})[/-]({'|'.join(sorted(STABLES, key=len, reverse=True))})\b", text):
        if b not in STABLES or b in ("BTC", "ETH"):
            d.setdefault(b, set()).add(q)
    return d


def title_tickers(title: str) -> list[str]:
    t = re.sub(r"\(.*?\)", " ", title)
    t = re.sub(r"(?i)^(notice on |bybit to |okx to )?(delist(ing)?( of)?|delist)", " ", t)
    t = re.sub(r"(?i)\b(on bybit|spot|trading pairs?|perpetual( contracts?| futures| swaps?)?( for)?|contracts?|futures|crypto|margin|and|for|the)\b", ",", t)
    return [x for x in dict.fromkeys(re.findall(rf"\b({TK})\b", re.sub(r"[,&]", " ", t))) if x not in STABLES and not x.isdigit()]


def classify(r: dict) -> list[dict]:
    """-> list of rows (one per coin) with keys coin, kind, quote, keep, reason."""
    title, desc, bd = r["title"], r["desc"], body(r["venue"], r["n"])
    text = f"{title} . {desc} . {bd[:3500]}"
    for pat, why in DROP_TITLE:
        if re.search(pat, title):
            return [{"coin": "", "kind": "", "keep": False, "reason": why}]
    if TECH.search(f"{title} . {desc} . {bd[:2500]}"):
        return [{"coin": "", "kind": "", "keep": False, "reason": "token swap / merger / migration / rebrand (technical delisting, as round 10 excluded)"}]
    is_perp = bool(re.search(r"[Pp]erpetual|\bswaps?\b|Contract", title))
    if r["venue"] == "okx":
        has_perp_title = bool(re.search(r"perpetual (future|swap)", title))
        is_perp = has_perp_title
    if is_perp:
        syms = [s for s in usdt_perps(f"{title} . {desc}") or usdt_perps(bd[:3500])]
        if not syms:
            syms = [x for x in title_tickers(title) if x not in ("several",)]
        syms = [s for s in syms if s.lower() != "several"]
        if not syms:
            return [{"coin": "", "kind": "perp", "keep": False, "reason": "perp notice, no USDT perpetual named (coin-margined / USDC only)"}]
        return [{"coin": norm_ticker(s), "kind": "perp", "symbol_usdt": s + "USDT", "keep": True, "reason": "USDT perpetual delisting"} for s in syms]
    # spot notices
    pairs = spot_pairs(text)
    if r["venue"] == "okx" and not pairs:
        return [{"coin": "", "kind": "spot", "keep": False, "reason": "spot notice, no pairs readable"}]
    rows = []
    if pairs:
        for c, q in pairs.items():
            if "USDT" in q:
                rows.append({"coin": norm_ticker(c), "kind": "spot", "keep": True, "reason": "spot USDT pair delisting"})
            else:
                rows.append({"coin": norm_ticker(c), "kind": "spot", "keep": False, "reason": f"pair-only removal ({'/'.join(sorted(q))}); coin stays in USDT"})
        return rows
    # newer Bybit format: "Delisted tokens: A,B,C" (whole tokens) or a bare pair list "...on <date>, 8AM UTC: WUSDC, AUSDT, ..."
    m = re.search(r"Delisted tokens:\s*([A-Z0-9,\s]+?)\s+Delisted trading pairs", text)
    if m:
        return [{"coin": norm_ticker(c), "kind": "spot", "keep": True, "reason": "spot token delisting (Delisted tokens list)"} for c in re.findall(r"[A-Z0-9]+", m.group(1))]
    m = re.search(r"trading pairs on .{0,60}?UTC\s*:\s*([A-Za-z0-9,\s&]+?)\s+Important", text) or \
        re.search(r"trading pairs on [^:]{0,60}:\s*([A-Za-z0-9,\s&]+?)\s+Important", text)
    if m:
        out = []
        for c in re.findall(r"\b[A-Z0-9]{1,24}\b", m.group(1)):
            if c.endswith("USDT") and len(c) > 4:
                out.append({"coin": norm_ticker(c[:-4]), "kind": "spot", "keep": True, "reason": "spot USDT pair delisting (pair list)"})
            else:
                out.append({"coin": norm_ticker(c), "kind": "spot", "keep": False, "reason": "pair-only removal (non-USDT pair in list); coin stays in USDT"})
        if out:
            return out
    # Bybit titles without pair text: "Delisting of X, Y on Bybit" (trading pair + associated products)
    tks = title_tickers(title)
    if not tks:
        return [{"coin": "", "kind": "spot", "keep": False, "reason": "no ticker readable"}]
    if re.search(r"/(EUR|USDC|BTC|DAI|ETH)\b", text) and "/USDT" not in text:
        return [{"coin": norm_ticker(t), "kind": "spot", "keep": False, "reason": "pair-only removal (non-USDT quote)"} for t in tks]
    return [{"coin": norm_ticker(t), "kind": "spot", "keep": not re.search(r"(BTC|ETH|USDC|EUR|DAI)$", t) or len(t) <= 4,
                 "reason": "spot delisting (title; pair named without quote)" if not re.search(r"(BTC|ETH|USDC|EUR|DAI)$", t) or len(t) <= 4
                 else "pair-only removal (non-USDT quote in title)"} for t in tks]


def build() -> pd.DataFrame:
    rows = []
    for r in fb.raw_notices():
        t, flag = stamps(r)
        cl = classify(r)
        for c in cl:
            rows.append({"venue": r["venue"], "n": r["n"], "t_notice": t, "time_flag": flag, "title": r["title"], "url": r["url"],
                             "coin": c["coin"], "kind": c["kind"], "symbol_usdt": c.get("symbol_usdt", ""), "keep": c["keep"],
                             "reason": c["reason"], "t_a": pd.Timestamp(r["t_a"], unit="ms", tz="UTC"),
                             "t_b": pd.Timestamp(int(r["t_b"]), unit="ms", tz="UTC") if r["t_b"] and not pd.isna(r["t_b"]) else pd.NaT})
    df = pd.DataFrame(rows).sort_values(["t_notice", "venue", "coin"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    df = build()
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "notices.csv", index=False)
    print(df.groupby(["venue", "keep"]).size().to_dict())
