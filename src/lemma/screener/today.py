"""Today's scans: every Screener scan that finished today (the Setup Watch's and each manual Run) and the setups it
matched, so the scan popup can show what came and went during the day (Rassam, 2026-11-28: "show past strategies that
were run and matched (resets every day)").

One JSON line per finished scan in data/cache/screener/today/<day>.jsonl, the day in the app's display timezone
(config/settings.yaml, app.display_timezone), so the list starts empty at the user's midnight. Files older than two days
are removed. Scans run in their own processes, so appends take a file lock.
"""

from __future__ import annotations

import json
import time
from datetime import datetime
from functools import lru_cache
from typing import Any
from zoneinfo import ZoneInfo

import yaml

from lemma.core import fcntl_compat as fcntl  # Windows too (D-203)
from lemma.core.jsonsafe import sanitize
from lemma.screener import CACHE, coin_rank, idx_order

DIR = CACHE / "today"
KEEP_DAYS = 2
ROW_KEYS = ("symbol", "name", "side", "strategy", "spec", "strategy_grade", "tf", "fired", "met", "total", "grade",
            "risk", "rr", "venues", "watch_only", "size_test", "coin_rank", "missing", "flags", "why", "hold",  # these four: forwardtest/setups.py
            "stock_rank")  # IDX swing: idx_order.py
PLAN_KEYS = ("entry", "stop", "targets", "tps", "manage", "target_note", "limit",
             "entry_stop")  # a buy-stop strategy's order: without it a logged row would be placed at market


@lru_cache(maxsize=1)
def _tz() -> ZoneInfo:
    from lemma.screener.scan import ROOT
    try:
        cfg = yaml.safe_load((ROOT / "config" / "settings.yaml").read_text(encoding="utf-8")) or {}
        return ZoneInfo(str(cfg["app"]["display_timezone"]))
    except Exception:  # noqa: BLE001 - a missing or odd setting falls back to UTC, the storage clock
        return ZoneInfo("UTC")


def day_of(t: float) -> str:
    return datetime.fromtimestamp(t, _tz()).date().isoformat()


def record(job: dict[str, Any], out: dict[str, Any], now: float | None = None) -> None:
    """Append one finished scan: when, which strategies ran, and its rows (trimmed to what the Today view shows)."""
    now = now or time.time()
    rows = [{k: r.get(k) for k in ROW_KEYS} | {"plan": {k: (r.get("plan") or {}).get(k) for k in PLAN_KEYS}}
            for r in out.get("rows") or []]
    line = {"t": now, "job_id": job.get("job_id"), "market": out.get("market"), "kind": out.get("kind"),
            "venue": out.get("venue"), "strategies": [s.get("name") for s in out.get("strategies") or []],
            "matches": out.get("matches", len(rows)), "partial": any("partial" in str(e) for e in out.get("errors") or []),
            "rows": rows}
    DIR.mkdir(parents=True, exist_ok=True)
    with (DIR / f"{day_of(now)}.jsonl").open("a", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(json.dumps(sanitize(line), ensure_ascii=False) + "\n")
        fcntl.flock(fh, fcntl.LOCK_UN)
    keep = {day_of(now - 86_400 * i) for i in range(KEEP_DAYS)}
    for old in DIR.glob("*.jsonl"):
        if old.stem not in keep:
            old.unlink(missing_ok=True)


def summary(market: str, kind: str, venue: str | None = None, now: float | None = None, days_ago: int = 0) -> dict[str, Any]:
    """Today's scans of this market and kind (and venue for crypto), and every setup they matched: first and last time
    seen, how many scans listed it, whether it ever fired, and whether the newest scan still lists it. `days_ago=1`
    reads yesterday's file (Rassam, 2026-11-29: "see yesterday's screener results"); KEEP_DAYS bounds how far back."""
    day = day_of((now or time.time()) - 86_400 * days_ago)
    runs: list[dict[str, Any]] = []
    try:
        lines = (DIR / f"{day}.jsonl").read_text(encoding="utf-8").splitlines()
    except OSError:
        lines = []
    for ln in lines:
        try:
            r = json.loads(ln)
        except ValueError:
            continue  # a line cut by a crash: skip it, keep the rest
        if r.get("market") == market and r.get("kind") == kind and (
                market != "crypto" or venue == "all" or r.get("venue") == venue):  # "all" also shows one-venue scans
            runs.append(r)
    runs.sort(key=lambda r: r["t"])
    seen: dict[str, dict[str, Any]] = {}
    for r in runs:
        for row in r["rows"]:
            k = f"{row['symbol']}|{row['spec']}|{row['side']}"
            s = seen.setdefault(k, {**row, "first": r["t"], "times": 0, "ever_fired": False})
            s |= {**row, "last": r["t"], "times": s["times"] + 1, "ever_fired": s["ever_fired"] or bool(row.get("fired"))}
    latest = {f"{x['symbol']}|{x['spec']}|{x['side']}" for x in runs[-1]["rows"]} if runs else set()
    rows = [s | {"listed_now": k in latest} for k, s in seen.items()]
    rows.sort(key=lambda s: (not s["listed_now"], -s["last"], idx_order.place(s), coin_rank.place(s), "ABCDF".find(s.get("grade") or "F")))
    return {"day": day, "timezone": str(_tz()), "market": market, "kind": kind, "venue": venue if market == "crypto" else None,
            "runs": [{k: r.get(k) for k in ("t", "job_id", "strategies", "matches", "partial")} for r in runs],
            "rows": rows}
