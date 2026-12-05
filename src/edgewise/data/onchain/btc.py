"""Large Bitcoin transactions, from blockchain.com's public socket (wss://ws.blockchain.info/inv, op "unconfirmed_sub"),
which sends every new mempool transaction with each input's previous output (address and value).

Moved = the outputs that do not go back to one of the transaction's own input addresses (that is change), in BTC.
A row is "observed" in the mempool; the blocks feed marks it "confirmed" with its block height.
Shapes (no owner needed): coinjoin = 3+ outputs of one value (mixes owners); consolidation = 10+ inputs into 1-2
outputs (an exchange or custodian sweeping deposits); batch = 10+ outputs (a withdrawal batch); transfer = the rest.
Flows use the labels (labels.py): to exchange = moved BTC that lands in an exchange other than the sender, from
exchange = moved BTC an exchange sends anywhere but itself. Most wallets carry no free label, so flows are partial.
"""
from __future__ import annotations

import re
import time
from collections import Counter
from typing import Any

from edgewise.data.onchain.labels import Book, Label

SAT = 100_000_000
TXID_RE = re.compile(r"^[0-9a-f]{64}$")


def shape(n_in: int, values: list[int]) -> str:
    if n_in >= 2 and len(values) >= 3 and Counter(values).most_common(1)[0][1] >= 3:
        return "coinjoin"
    if n_in >= 10 and len(values) <= 2:
        return "consolidation"
    if len(values) >= 10:
        return "batch"
    return "transfer"


def side(addr: str | None, lab: Label | None, n: int) -> dict[str, Any]:
    return {"addr": addr, "owner": lab.owner if lab else None, "kind": lab.kind if lab else None,
            "learned": bool(lab and lab.source == "learned"), "n": n}


def flow_of(src: Label | None, dst: Label | None, ex_in: float, ex_out: float) -> str | None:
    if src and dst and src.kind == "exchange" and src.owner == dst.owner:
        return "internal"
    if ex_in and ex_out:
        return "exchange to exchange"
    return "to exchange" if ex_in else "from exchange" if ex_out else None


def parse(x: dict[str, Any], book: Book, price: float | None, min_btc: float, now: float | None = None) -> dict[str, Any] | None:
    """One utx message's `x` -> a row, or None when it moves less than `min_btc`. Learns input labels on the way."""
    txid = str(x.get("hash") or "")
    if not TXID_RE.match(txid):
        return None
    ins = [(i.get("prev_out") or {}) for i in x.get("inputs") or [] if isinstance(i, dict)]
    in_val: dict[str, int] = {}
    for p in ins:
        if isinstance(p.get("addr"), str) and isinstance(p.get("value"), int):
            in_val[p["addr"]] = in_val.get(p["addr"], 0) + p["value"]
    outs = [o for o in x.get("out") or [] if isinstance(o, dict) and isinstance(o.get("value"), int) and o["value"] > 0]
    moved_outs = [o for o in outs if o.get("addr") not in in_val]
    moved_sat = sum(o["value"] for o in moved_outs)
    if moved_sat < min_btc * SAT:
        return None
    by_value = sorted(in_val, key=in_val.__getitem__, reverse=True)
    src_addr, src = next(((a, lab) for a in by_value if (lab := book.get(a))), (by_value[0] if by_value else None, None))
    top = max(moved_outs, key=lambda o: o["value"])
    dst_addr = top.get("addr") if isinstance(top.get("addr"), str) else None
    dst = book.get(dst_addr)
    out_labels = [(o, book.get(o.get("addr"))) for o in moved_outs]
    ex_in = sum(o["value"] for o, lab in out_labels
                if lab and lab.kind == "exchange" and not (src and src.kind == "exchange" and lab.owner == src.owner)) / SAT
    to_self = sum(o["value"] for o, lab in out_labels if src and lab and lab.owner == src.owner) / SAT
    ex_out = (moved_sat / SAT - to_self) if src and src.kind == "exchange" else 0.0
    kind = shape(len(in_val), [o["value"] for o in moved_outs])
    if src and src.kind == "exchange" and src.source != "learned" and kind != "coinjoin" and len(in_val) > 1:
        book.learn(in_val, src.owner)  # common-input ownership, from disclosed or tagged wallets only
    risks = [lab.risk for a in [*in_val, *(o.get("addr") for o in moved_outs)] if (lab := book.get(a)) and lab.risk]
    moved = moved_sat / SAT
    return {"chain": "btc", "asset": "BTC", "id": txid, "seen": float(x.get("time") or now or time.time()),
            "status": "observed", "block": None, "amount": moved, "usd": moved * price if price else None,
            "from": side(src_addr, src, len(in_val)), "to": side(dst_addr, dst, len(moved_outs)),
            "shape": kind, "flow": flow_of(src, dst, ex_in, ex_out), "ex_in": ex_in, "ex_out": ex_out,
            "risk": risks[0] if risks else None}
