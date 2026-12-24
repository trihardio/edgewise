"""Insider screen data (src/lemma/data/onchain): labels, big-move parsing, flows, smart money, the feed's state."""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest
import yaml

from lemma.data import onchain
from lemma.data.onchain import btc, crowd, eth, feed, hyperliquid, labels

BIN = "34xp4vRoCGJym3xR7yCVPFHoCNxv4Twseo"       # in GraphSense's Binance reserve-wallet pack
OFAC = "3K35dyL85fR9ht7UgzPfd1gLRRXQtNTqE3"      # in its OFAC pack
A1, A2, A3 = "bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh", "1BoatSLRHtKNngkdXEeobR76b53LETtpyT", "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy"
EX_ETH = "0xbe0eb53f46cd790cd13851d5eff43d12404d33e8"
TX = "ab" * 32


@pytest.fixture()
def book(tmp_path: Path) -> labels.Book:
    packs, drop = tmp_path / "packs", tmp_path / "drop"
    packs.mkdir()
    drop.mkdir()
    (packs / "exchange-wallets-binance.yaml").write_text(yaml.safe_dump({
        "title": "Binance reserve wallets", "category": "exchange", "actor": "binance",
        "tags": [{"address": BIN, "currency": "BTC"}, {"address": EX_ETH.upper().replace("0X", "0x"), "currency": "ETH"},
                 {"address": "0x" + "1" * 40, "label": "BNB Token (BNB)"}, {"address": "not-an-address"}]}))
    (packs / "ofac.yaml").write_text(yaml.safe_dump({"title": "OFAC Tagpack", "label": "Asset listed under US Treasury OFAC Sanctions List",
                                                     "category": "user", "tags": [{"address": OFAC}, {"address": BIN}]}))
    (drop / "coinbase.csv").write_text(f"address,chain\n{A3},BTC\n")
    return labels.Book(packs, drop, tmp_path / "learned.json")


def test_labels_packs_drop_ins_and_risk(book: labels.Book) -> None:
    b = book.get(BIN)
    assert b is not None and (b.owner, b.kind) == ("Binance", "exchange")
    assert b.risk == "Asset listed under US Treasury OFAC Sanctions List", "on both lists: owner kept, risk added"
    o = book.get(OFAC)
    assert o is not None and o.kind == "risk"
    assert book.get(EX_ETH.upper().replace("0X", "0x")) == book.get(EX_ETH), "EVM addresses compare lower-case"
    assert book.get("0x" + "1" * 40) is None, "exchange tokens on Etherscan's exchange page are not wallets"
    c = book.get(A3)
    assert c is not None and (c.owner, c.source) == ("Coinbase", "file:coinbase.csv")
    assert book.get(A1) is None


def test_learning_saves_and_skips_known(book: labels.Book, tmp_path: Path) -> None:
    assert book.learn([A1, BIN, "junk"], "Binance") == 1
    book.save()
    again = labels.Book(tmp_path / "packs", tmp_path / "drop", tmp_path / "learned.json")
    lab = again.get(A1)
    assert lab is not None and (lab.owner, lab.source) == ("Binance", "learned")


def utx(ins: list[tuple[str, float]], outs: list[tuple[str | None, float]], txid: str = TX) -> dict:
    return {"hash": txid, "time": 1_700_000_000,
            "inputs": [{"prev_out": {"addr": a, "value": int(v * btc.SAT)}} for a, v in ins],
            "out": [{"addr": a, "value": int(v * btc.SAT)} for a, v in outs]}


def test_btc_moved_excludes_change_and_threshold(book: labels.Book) -> None:
    r = btc.parse(utx([(A1, 300)], [(A2, 150), (A1, 149.9)]), book, 40_000, 100)
    assert r is not None and r["amount"] == pytest.approx(150) and r["usd"] == pytest.approx(6_000_000)
    assert btc.parse(utx([(A1, 300)], [(A2, 99), (A1, 200)]), book, 40_000, 100) is None, "99 BTC moved: under 100"
    assert btc.parse(utx([(A1, 300)], [(A2, 150)], txid="xyz"), book, 40_000, 100) is None, "a txid must be 64 hex"


def test_btc_flows_and_learning(book: labels.Book) -> None:
    into = btc.parse(utx([(A1, 200)], [(BIN, 199)]), book, None, 100)
    assert into is not None and into["flow"] == "to exchange" and into["ex_in"] == pytest.approx(199) and into["ex_out"] == 0
    assert into["risk"], "the Binance wallet is also on the OFAC pack in this fixture"
    out = btc.parse(utx([(BIN, 300), (A2, 10)], [(A1, 250), (BIN, 59)]), book, None, 100)
    assert out is not None and out["flow"] == "from exchange" and out["ex_out"] == pytest.approx(250)
    lab = book.get(A2)
    assert lab is not None and lab.source == "learned", "a co-spent input is Binance's too"
    internal = btc.parse(utx([(BIN, 300)], [(A2, 299)]), book, None, 100)
    assert internal is not None and internal["flow"] == "internal", "A2 was learned as Binance"


def test_btc_shapes_and_no_learning_from_coinjoin(book: labels.Book) -> None:
    ins = [(BIN, 60), (A1, 60), (A3, 60)]
    cj = btc.parse(utx(ins, [(f"1BoatSLRHtKNngkdXEeobR76b53LETtpy{c}", 50) for c in "abc"]), book, None, 100)
    assert cj is not None and cj["shape"] == "coinjoin"
    assert book.get(A1) is None, "CoinJoins mix owners: nothing learned"
    assert btc.shape(12, [100_000]) == "consolidation"
    assert btc.shape(1, list(range(1, 12))) == "batch"
    assert btc.shape(1, [5, 6]) == "transfer"


def log(token: str, src: str, dst: str, amount: float, idx: int = 0) -> dict:
    pad = lambda a: "0x" + "0" * 24 + a[2:]
    return {"address": token, "topics": [eth.TRANSFER, pad(src), pad(dst)], "data": hex(int(amount * 1e6)),
            "transactionHash": "0x" + "cd" * 32, "blockNumber": "0x10", "logIndex": hex(idx)}


def test_eth_token_rows(book: labels.Book) -> None:
    usdt, usdc = list(eth.TOKENS)
    rows = eth.token_rows([log(usdt, "0x" + "2" * 40, EX_ETH, 6_000_000), log(usdc, eth.ZERO, "0x" + "3" * 40, 9_000_000, 1),
                           log(usdc, "0x" + "4" * 40, eth.ZERO, 1_000_000, 2)], book, 5_000_000, 1.0)
    assert [(r["asset"], r["shape"], r["flow"]) for r in rows] == [("USDT", "transfer", "to exchange"), ("USDC", "mint", None)]
    assert rows[1]["log"] == 1 and rows[0]["usd"] == 6_000_000, "the 1M burn is under the line"


def test_the_zero_address_is_never_a_flagged_wallet(book: labels.Book, tmp_path: Path) -> None:
    listed = labels.Label("USDT_blacklisted", "risk", "graphsense:usdt_blacklist", "USDT_blacklisted")
    book.known |= {eth.ZERO: listed, "0x" + "5" * 40: listed}
    usdc = list(eth.TOKENS)[1]
    mint, burn, bad = eth.token_rows([log(usdc, eth.ZERO, "0x" + "3" * 40, 9_000_000), log(usdc, "0x" + "3" * 40, eth.ZERO, 9_000_000, 1),
                                      log(usdc, "0x" + "5" * 40, "0x" + "3" * 40, 9_000_000, 2)], book, 5_000_000, 1.0)
    assert mint["risk"] is None and mint["from"]["owner"] is None and burn["risk"] is None and bad["risk"] == "USDT_blacklisted"
    now = time.time()
    old = {**mint, "seen": now - 5, "risk": "USDT_blacklisted", "from": {**mint["from"], "owner": "USDT_blacklisted", "kind": "risk"}}
    (tmp_path / f"{time.strftime('%Y-%m-%d', time.gmtime(now - 5))}.jsonl").write_text(json.dumps(old))
    saved = feed.read_moves(tmp_path, now - 3600)[0][0]
    assert saved["risk"] is None and saved["from"] == mint["from"], "a row saved with the old tag is corrected when read"


def test_eth_scan_skips_ahead_after_a_gap(book: labels.Book) -> None:
    calls: list[tuple[str, list]] = []

    class Fake:
        def call(self, method: str, params: list) -> object:
            calls.append((method, params))
            if method == "eth_blockNumber":
                return hex(1000)
            if method == "eth_getLogs":
                return []
            return {"number": params[0], "transactions": [{"value": hex(int(5_000 * 1e18)), "from": "0x" + "5" * 40, "to": EX_ETH, "hash": "0x" + "ef" * 32}]}

    rows, last = eth.scan(Fake(), 500, book, 2_000.0, 5_000_000, 10, 1.0)  # type: ignore[arg-type]
    assert last == 1000 and calls[1][1][0]["fromBlock"] == hex(991), "ten blocks at most, the newest"
    assert len(rows) == 10 and rows[0]["asset"] == "ETH" and rows[0]["flow"] == "to exchange"


def test_hyperliquid_rank_summary_and_changes() -> None:
    perf = lambda m, a: [["month", {"pnl": str(m)}], ["allTime", {"pnl": str(a)}]]
    rows = [{"ethAddress": "0x" + "a" * 40, "accountValue": "2000000", "windowPerformances": perf(50, 10), "displayName": None},
            {"ethAddress": "0x" + "b" * 40, "accountValue": "5000000", "windowPerformances": perf(90, 10), "displayName": "B"},
            {"ethAddress": "0x" + "c" * 40, "accountValue": "500000", "windowPerformances": perf(999, 10), "displayName": None},
            {"ethAddress": "0x" + "d" * 40, "accountValue": "9000000", "windowPerformances": perf(999, -5), "displayName": None}]
    top = hyperliquid.rank(rows, 5, 1_000_000)
    assert [t["addr"][2] for t in top] == ["b", "a"], "too small and lifetime losers dropped, ranked by the month"
    pos = lambda c, side, usd: {"coin": c, "side": side, "usd": usd, "entry": 1, "upnl": 0, "lev": 5, "liq": None}
    a = {"at": 1.0, "traders": [{**top[0], "positions": [pos("BTC", "long", 1e6), pos("ETH", "short", 5e5)]}]}
    b = {"at": 2.0, "traders": [{**top[0], "positions": [pos("BTC", "short", 2e6), pos("SOL", "long", 3e5)]},
                                {**top[1], "positions": [pos("BTC", "long", 9e6)]}]}
    s = hyperliquid.summarize(b)
    assert s["coins"][0]["coin"] == "BTC" and s["coins"][0]["net_usd"] == pytest.approx(7e6) and s["net_usd"] == pytest.approx(7.3e6)
    ev = {(e["asset"], e["kind"]) for e in hyperliquid.changes(a, b, 250_000)}
    assert ev == {("BTC", "flipped"), ("ETH", "closed"), ("SOL", "opened")}, "a trader new on the list is not news"


def row(asset: str, seen: float, ex_in: float = 0, ex_out: float = 0, owner: str | None = None, txid: str = TX) -> dict:
    side = lambda a, o: {"addr": a, "owner": o, "kind": "exchange" if o else None, "learned": False, "n": 1}
    return {"chain": "btc" if asset == "BTC" else "eth", "asset": asset, "id": txid, "seen": seen, "status": "observed", "block": None,
            "amount": 150.0, "usd": None, "from": side(A1, None), "to": side(A2, owner), "shape": "transfer",
            "flow": "to exchange" if ex_in else None, "ex_in": ex_in, "ex_out": ex_out, "risk": None}


def test_read_moves_flows_core_and_repeats(tmp_path: Path) -> None:
    now = time.time()
    (tmp_path / f"{time.strftime('%Y-%m-%d', time.gmtime(now))}.jsonl").write_text("\n".join([
        json.dumps(row("BTC", now - 60, ex_in=150, owner="Binance")), json.dumps({"id": TX, "confirmed": 900_000}),
        json.dumps(row("USDT", now - 30, txid="0x" + "cd" * 32)), json.dumps(row("BTC", now - 99 * 3600, txid="ef" * 32)), "not json",
        json.dumps({"chain": "hl", "asset": "SOL", "kind": "opened", "side": "long", "usd": 1e6, "rank": 1, "addr": "0x", "name": None, "seen": now - 5})]))
    rows, events = feed.read_moves(tmp_path, now - 24 * 3600)
    assert len(rows) == 2 and rows[0]["status"] == "confirmed" and rows[0]["block"] == 900_000 and len(events) == 1
    f = feed.flows(rows)
    assert f["BTC"]["net"] == 150 and f["BTC"]["labelled"] == 150 and f["USDT"]["labelled"] == 0
    c = feed.core(rows, events)
    links = {(x["desk"], x["asset"]): x["n"] for x in c["links"]}
    assert links == {("whale", "BTC"): 1, ("exchange", "BTC"): 1, ("stables", "USDT"): 1, ("smart", "SOL"): 1}
    assert feed.repeats(rows)[A1] == 2 and feed.tag(rows[0], feed.repeats(rows))["from"]["times"] == 2
    assert onchain.transfers is not None


def test_feed_state_without_network(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, book: labels.Book) -> None:
    monkeypatch.setattr(labels, "_book", book)
    f = feed.Feed(root=tmp_path)
    f.rows.append(row("BTC", time.time() - 10))
    s = f.state()
    assert s["watching"] is False and s["counts"] == {"btc": 1, "eth": 0} and s["btc"][0]["from"]["times"] == 1
    assert [x["id"] for x in s["sources"]] == list(feed.SOURCES) and s["config"]["btc_min"] == 100
    f.seen = time.time()
    assert f.alive(f.gen) and not f.alive(f.gen - 1), "a loop from an older start stops itself"


def test_crowd_and_stablecoins_parse(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake(url: str, **params: object) -> object:
        if "llama" in url:
            return {"peggedAssets": [{"symbol": "USDT", "pegType": "peggedUSD", "circulating": {"peggedUSD": 100}, "circulatingPrevDay": {"peggedUSD": 90},
                                      "circulatingPrevWeek": {"peggedUSD": 80}},
                                     {"symbol": "USDX", "pegType": "peggedUSD", "circulating": {"peggedUSD": 7}, "circulatingPrevDay": {"peggedUSD": 0},
                                      "circulatingPrevWeek": None},
                                     {"symbol": "EURC", "pegType": "peggedEUR", "circulating": {"peggedEUR": 5}}]}
        key = "buySellRatio" if "taker" in url else "longAccount"
        return [{key: "0.5", "timestamp": 1}, {key: "0.7", "timestamp": 2}]

    monkeypatch.setattr(crowd, "_get", fake)
    s = crowd.stablecoins()
    assert s["assets"] == [{"symbol": "USDT", "supply": 100.0, "d1": 10.0, "d7": 20.0}] and s["total"]["supply"] == 107
    assert (s["total"]["d1"], s["total"]["d7"]) == (10, 20), "a coin DefiLlama has no earlier count for is not a rise in supply"
    c = crowd.crowd(["BTC"])[0]
    assert (c["top_long"], c["top_long_day"], c["taker"], c["at"]) == (0.7, 0.5, 0.7, 2)


def test_api_reads_without_starting_feeds(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, book: labels.Book) -> None:
    from fastapi.testclient import TestClient

    from lemma.api import app as api

    monkeypatch.setattr(labels, "_book", book)
    f = feed.Feed(root=tmp_path)
    monkeypatch.setattr(feed, "_feed", f)
    started: list[bool] = []
    monkeypatch.setattr(f, "touch", lambda: started.append(True))
    c = TestClient(api.app)
    assert c.get("/api/onchain?watch=false").json()["counts"] == {"btc": 0, "eth": 0} and not started
    assert c.get("/api/onchain").status_code == 200 and started == [True]
