"""The nine groups whose lines in group_rules.csv decide about real money."""
FLOW = ["crypto-flow-book-v2", "crypto-flow-machine", "crypto-flow-book-v2-ban", "crypto-miner-all", "crypto-ml-book"]
PICKS = ["crypto-winner-picker", "crypto-winner-picker-ban", "crypto-coin-pick-book"]
EVENTS = ["crypto-listing-short-2", "crypto-unlock-jump-short", "crypto-venue-fade", "crypto-venue-fade-all", "crypto-upgrade-fade", "crypto-prize-fade", "crypto-kickoff-short", "crypto-reopen-fade", "crypto-team-fund-exit", "crypto-failed-bounce-short"]
CRASH = ["crypto-crash-net", "crypto-crash-net-all", "crypto-cascade-rebound", "crypto-weekend-snapback", "crypto-weekend-snapback-exits", "crypto-weekend-snapback-late"]
FUNDS = ["us-discount-snapback", "us-winter-shield", "us-snapback-shield"]
def of(k: str) -> str:
    for name, x in (("Coin flow (5)", FLOW), ("Learned coin picks (3)", PICKS), ("Coin event shorts (10)", EVENTS), ("Crash and weekend (6)", CRASH), ("US funds (3)", FUNDS)):
        if k in x: return name
    if "lean" in k: return "Lean (4)"
    if "filing" in k: return "US filings (4)"
    if k.startswith("idx"): return "Jakarta (12)"
    if k.startswith("tw"): return "Taiwan (3)"
    return "All coin accounts" if k.startswith("crypto") else "All stock accounts"
