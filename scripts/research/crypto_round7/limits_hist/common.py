"""Shared paths and constants for the limit-plan history study (Rassam, 2026-12-05). Read-only on src/ and config/."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "research"))
OUT = ROOT / "data" / "results" / "research" / "crypto_round7" / "limits_hist"
OUT.mkdir(parents=True, exist_ok=True)

LIVE_BARS = 499  # candles per request in the live scan (screener/scan.py BARS): for_coin sees exactly this many
TF_S = {"1h": 3600, "1d": 86400}
# for_coin grades the plan from these chart flags and `extra`; the grade never moves the limit, stop or target
FLAGS = {k: True for k in ("trend", "structure", "volume", "level", "relative_strength", "volatility")}
EXTRA = {"value_traded": 1e8, "market": "crypto", "pump": False}
