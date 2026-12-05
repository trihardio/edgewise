"""Pre-registration of every cell, written BEFORE any event is scored. Run once; scoring reads prereg.json and refuses a changed file."""
import hashlib, json, sys, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L

GRID = {"d": [0, 6], "H": [24, 72], "S": [6, 12], "E": ["E1", "E2", "E3"]}
SETS = {
    "N1_perp": {"idea": "N1", "kinds": ["DELIST_PERP"], "sides": ["short"], "note": "Binance USDT-M perp delisting notice; perp must end within 45 days of the notice (drops misparsed titles)"},
    "N1_spot": {"idea": "N1", "kinds": ["DELIST_SPOT", "REMOVE_SPOT"], "sides": ["short"], "note": "spot delisting or USDT-pair removal notice of a coin whose perp keeps trading or ends; first notice per coin"},
    "N1_all": {"idea": "N1", "kinds": ["DELIST_PERP", "DELIST_SPOT", "REMOVE_SPOT"], "sides": ["short"], "note": "all three, first notice per coin"},
    "N2_bin": {"idea": "N2", "kinds": ["LIST_SPOT"], "sides": ["long", "short"], "note": "Binance spot listing notice of a coin whose perp already traded"},
    "N2_upbit": {"idea": "N2", "kinds": ["UPBIT_KRW"], "sides": ["long", "short"], "note": "first Upbit KRW-market notice of a coin with a Binance perp already trading"},
}
REG = {
    "written_utc": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
    "windows": {"train": "events with release <= 2023-03-31", "validation": "2023-05-01 .. 2024-06-30", "holdout": "never read"},
    "entry": "first 1h bar that opens after the release time, plus d bars (d in grid)",
    "grid": GRID, "sets": SETS,
    "exits": {"E1": "percent stop S, target 2R, time stop H bars", "E2": "E1 + partial 50% at +1R, break-even at +1R, SL+ lock 1R after +2R",
              "E3": "percent stop S, no target, ATR(14)x3 trail after +1R, time stop H bars"},
    "descriptive_only": {"N1_mon": "Binance monitoring-tag notices (tag launched 2023-07-25, so no training sample): one cell d0 H72 S12 E1 short, looked at once on validation, not finalist-eligible"},
    "advance_rule": "a cell goes to validation if training n >= 8, mean R >= +0.10 at 1x costs and mean R > 0 at 2x costs; fewer than 8 training trades = 'too few to judge'",
    "finalist_rule": "validation: t >= 2.5 on mean R by entry day, positive in each validation year, beats >= 95% of 200 random draws any-day and same-day with the same exits, positive one grid step away (d, H or S), without best 3 coins, without best 3 months, and at 2x costs; N2: <= 50% trades shared with Listing Decay Short",
    "costs": "engine crypto 'market' costs with the coin's slippage tier (alts), flat 0.01%/8h funding as the app; also reported with real perp funding settlements (r_real)",
    "count_rule": "every (set, side, d, H, S, E) scored on training is one version, logged in versions.jsonl; validation looks are logged too",
}
txt = json.dumps(REG, indent=1, sort_keys=True)
f = L.OUT / "prereg.json"
assert not f.exists(), "prereg.json already written: not rewritten after scoring starts"
f.write_text(txt)
print("sha256", hashlib.sha256(txt.encode()).hexdigest())
