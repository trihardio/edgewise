"""Large Ethereum moves from a public node (JSON-RPC, no key): native ETH transfers read from full blocks, and USDT and
USDC transfers read from their Transfer logs. A stablecoin transfer from the zero address is a mint, one to it a
burn (USDC; Tether mints USDT on Ethereum through its own Issue event, which this does not read).
"""
from __future__ import annotations

import json
import urllib.request
from typing import Any

from lemma.data.onchain.btc import flow_of, side
from lemma.data.onchain.labels import Book

TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"  # keccak("Transfer(address,address,uint256)")
TOKENS = {"0xdac17f958d2ee523a2206206994597c13d831ec7": ("USDT", 6), "0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48": ("USDC", 6)}
ZERO = "0x" + "0" * 40
MAX_REPLY = 32 * 2**20


class Rpc:
    """JSON-RPC over HTTPS, trying each configured node in order."""

    def __init__(self, urls: list[str]) -> None:
        self.urls = urls
        self.used: str | None = None

    def call(self, method: str, params: list[Any]) -> Any:
        err: Exception | None = None
        for url in self.urls:
            body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": "Lemma"})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    raw = r.read(MAX_REPLY + 1)
                if len(raw) > MAX_REPLY:
                    raise ValueError(f"{method} reply over {MAX_REPLY} bytes")
                reply = json.loads(raw)
                if reply.get("error") or "result" not in reply:
                    raise ValueError(str(reply.get("error"))[:200])
                self.used = url
                return reply["result"]
            except Exception as e:  # noqa: BLE001 - the next node is tried
                err = e
        raise RuntimeError(f"every Ethereum node failed: {err}")


def _addr(topic: str) -> str:
    return "0x" + topic[-40:].lower()


def _row(book: Book, asset: str, txid: str, src_addr: str, dst_addr: str, amount: float, usd: float, now: float,
         block: int, log: int | None = None) -> dict[str, Any]:
    src, dst = (None if a == ZERO else book.get(a) for a in (src_addr, dst_addr))  # the USDT blacklist tags the zero address
    ex_in = amount if dst and dst.kind == "exchange" and not (src and src.owner == dst.owner) else 0.0
    ex_out = amount if src and src.kind == "exchange" and not (dst and src.owner == dst.owner) else 0.0
    kind = "mint" if src_addr == ZERO else "burn" if dst_addr == ZERO else "transfer"
    risks = [lab.risk for lab in (src, dst) if lab and lab.risk]
    return {"chain": "eth", "asset": asset, "id": txid, "log": log, "seen": now, "status": "confirmed", "block": block,
            "amount": amount, "usd": usd, "from": side(src_addr, src, 1), "to": side(dst_addr, dst, 1), "shape": kind,
            "flow": flow_of(src, dst, ex_in, ex_out), "ex_in": ex_in, "ex_out": ex_out,
            "risk": risks[0] if risks else None}


def unlabel_zero(r: dict[str, Any]) -> None:
    """Takes the blacklist's tag off a mint or burn saved before `_row` stopped looking the zero address up."""
    for s in (r["from"], r["to"]):
        if s["addr"] == ZERO and s["owner"]:
            r["risk"] = None if r["risk"] == s["owner"] else r["risk"]
            s["owner"] = s["kind"] = None


def token_rows(logs: list[dict[str, Any]], book: Book, min_usd: float, now: float) -> list[dict[str, Any]]:
    """USDT and USDC Transfer logs worth at least `min_usd` (both are pegged to the dollar)."""
    rows = []
    for log in logs:
        tok = TOKENS.get(str(log.get("address", "")).lower())
        topics = log.get("topics") or []
        if not tok or len(topics) != 3 or topics[0] != TRANSFER:
            continue
        amount = int(log.get("data") or "0x0", 16) / 10 ** tok[1]
        if amount >= min_usd:
            rows.append(_row(book, tok[0], str(log["transactionHash"]), _addr(topics[1]), _addr(topics[2]), amount, amount,
                             now, int(log["blockNumber"], 16), int(log.get("logIndex") or "0x0", 16)))
    return rows


def native_rows(block: dict[str, Any], book: Book, price: float, min_usd: float, now: float) -> list[dict[str, Any]]:
    rows = []
    for tx in block.get("transactions") or []:
        eth = int(tx.get("value") or "0x0", 16) / 1e18
        if eth * price >= min_usd and tx.get("to"):
            rows.append(_row(book, "ETH", str(tx["hash"]), str(tx["from"]).lower(), str(tx["to"]).lower(), eth, eth * price,
                             now, int(block["number"], 16)))
    return rows


def scan(rpc: Rpc, last: int | None, book: Book, price: float | None, min_usd: float, max_blocks: int,
         now: float) -> tuple[list[dict[str, Any]], int]:
    """New blocks since `last` (at most `max_blocks`; after a gap it skips ahead). Returns rows and the new last block."""
    tip = int(rpc.call("eth_blockNumber", []), 16)
    start = max((last or tip) + 1, tip - max_blocks + 1)
    if start > tip:
        return [], tip
    logs = rpc.call("eth_getLogs", [{"fromBlock": hex(start), "toBlock": hex(tip), "address": list(TOKENS), "topics": [TRANSFER]}])
    rows = token_rows(logs, book, min_usd, now)
    if price:
        for n in range(start, tip + 1):
            rows += native_rows(rpc.call("eth_getBlockByNumber", [hex(n), True]) or {}, book, price, min_usd, now)
    return rows, tip
