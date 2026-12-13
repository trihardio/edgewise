"""data/crypto_universe.py: the batch's crypto list leaves out stablecoins, leveraged tokens, wrapped coins and dead pairs."""
from edgewise.data import crypto_universe as cu


def test_rank_keeps_coins_by_volume_and_drops_what_is_not_a_coin():
    t = [{"symbol": s, "quoteVolume": v, "count": c} for s, v, c in (
        ("BTCUSDT", 9e9, 10), ("USDCUSDT", 8e9, 10), ("ETHUSDT", 5e9, 10), ("BTCUPUSDT", 4e9, 10),
        ("WBTCUSDT", 3e9, 10), ("SOLUSDT", 2e9, 10), ("DEADUSDT", 1e9, 0), ("ETHBTC", 9e10, 10), ("PEPEUSDT", 1e8, 10))]
    assert [r["symbol"] for r in cu._rank(t, 10)] == ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT",
                                                       "BINANCE:PEPEUSDT"]
    assert len(cu._rank(t, 2)) == 2


def test_only_coins_with_a_coin_perpetual_count():
    info = {"symbols": [{"baseAsset": b, "quoteAsset": "USDT", "contractType": "PERPETUAL", "status": "TRADING",
                         "underlyingType": u} for b, u in (("BTC", "COIN"), ("1000PEPE", "COIN"), ("BTCDOM", "INDEX"))]}
    perps = cu.perp_bases(info)
    assert perps == {"BTC", "PEPE", "BTCDOM"} - {"BTCDOM"}
    t = [{"symbol": s, "quoteVolume": 1e9, "count": 5} for s in ("BTCUSDT", "PEPEUSDT", "NVDABUSDT", "BTCDOMUSDT")]
    assert [r["base"] for r in cu._rank(t, 10, perps)] == ["BTC", "PEPE"]


def test_a_coin_whose_name_ends_like_a_leveraged_token_or_has_one_letter_is_kept():
    # 2026-12-06, Binance's own lists: JUP and SYRUP end in "UP" and W is one letter; all three are coins.
    # BTCUP is BTC's leveraged token: what is left before the suffix is itself a listed coin.
    t = [{"symbol": s, "quoteVolume": v, "count": 10} for s, v in (
        ("BTCUSDT", 9e9), ("BTCUPUSDT", 8e9), ("BTCDOWNUSDT", 7e9), ("JUPUSDT", 6e9), ("SYRUPUSDT", 5e9), ("WUSDT", 4e9),
        ("SUSDT", 3e9), ("ETHUSDT", 2e9), ("ETHBULLUSDT", 1e9))]
    assert [r["base"] for r in cu._rank(t, 20)] == ["BTC", "JUP", "SYRUP", "W", "S", "ETH"]


def test_stablecoins_gold_tokens_and_ratio_contracts_are_not_coins():
    # D-194: the crypto Screener listed USDE, PAXG and ETHBTC as coins; S (one letter) makes SBTC no ratio contract
    bases = {"BTC", "ETH", "SOL", "S", "ETHBTC", "USDE", "PAXG", "XAUT", "USD1", "JUP", "SBTC"}
    assert [b for b in sorted(bases) if cu.not_a_coin(b, bases)] == ["ETHBTC", "PAXG", "USD1", "USDE", "XAUT"]
