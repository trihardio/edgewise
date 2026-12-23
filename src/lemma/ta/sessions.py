"""Session / kill-zone filters. Windows come from config/markets.yaml → ict_killzones."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]


@lru_cache(maxsize=1)
def killzones() -> dict:
    cfg = yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8"))
    return cfg.get("ict_killzones", {})


def in_window(index: pd.DatetimeIndex, window: str, tz: str) -> pd.Series:
    """True when the bar's open time falls inside 'HH:MM-HH:MM' in timezone tz (handles overnight)."""
    idx = index if index.tz is not None else index.tz_localize("UTC")
    local = idx.tz_convert(tz)
    minutes = local.hour * 60 + local.minute
    start, end = window.split("-")
    s = int(start[:2]) * 60 + int(start[3:])
    e = int(end[:2]) * 60 + int(end[3:])
    e = 24 * 60 if e == 0 else e
    mask = (minutes >= s) & (minutes < e) if s < e else (minutes >= s) | (minutes < e)
    return pd.Series(mask, index=index)


def session(index: pd.DatetimeIndex, name: str) -> pd.Series:
    kz = killzones()
    if name not in kz or name == "tz":
        raise ValueError(f"unknown session '{name}'. Options: {[k for k in kz if k != 'tz']}")
    return in_window(index, kz[name], kz.get("tz", "America/New_York"))
