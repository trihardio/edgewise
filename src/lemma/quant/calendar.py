"""This week's economic releases, from Forex Factory's own weekly export (free, no key).

The export carries forecast and previous values but no actual prints, and only the current week. It is cached for
an hour by the API route: the publisher asks clients not to fetch it more often than that.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from lemma.data.market import DataError
from lemma.quant.data import get_json

URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
IMPACTS = ("High", "Medium", "Low", "Holiday")


def parse(rows: Any) -> list[dict[str, Any]]:
    if not isinstance(rows, list):
        raise DataError("The calendar export was not a list of events.")
    out = []
    for r in rows:
        try:
            when = int(datetime.fromisoformat(r["date"]).timestamp())
        except (KeyError, TypeError, ValueError):
            continue  # an event without a usable time cannot be placed in the week
        impact = r.get("impact") if r.get("impact") in IMPACTS else "Low"
        out.append({"title": str(r.get("title", "")).strip(), "currency": str(r.get("country", "")).upper(),
                    "time": when, "impact": impact, "forecast": r.get("forecast") or None,
                    "previous": r.get("previous") or None})
    return sorted(out, key=lambda e: e["time"])


def fetch() -> dict[str, Any]:
    events = parse(get_json(URL, timeout=8))  # the top bar waits for it, once per address of the host
    return {"source": "Forex Factory", "events": events,
            "currencies": sorted({e["currency"] for e in events if e["currency"]})}
