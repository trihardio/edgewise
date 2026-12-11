"""F3 step 1: fetch Bybit and OKX delisting announcements (public, no key, plain client name, no disguise).

Raw pages -> data/cache/round12_delist/{bybit,okx}_p<N>.json. Bybit sends rate-limit refusals as HTTP 200 with a
non-zero retCode and OKX with a non-"0" code, so every body is checked before it is cached; a refused page is
retried after a pause (same plain client), and after 6 refusals the run stops and says so.
Binance catalogs (titles + dates) are refreshed to today only for the independence check -> binance_cat*_r12.json.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "data" / "cache" / "round12_delist"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Edgewise-research"}
BYBIT = "https://api.bybit.com/v5/announcements/index?locale=en-US&type=delistings&page={p}&limit=20"
OKX = "https://www.okx.com/api/v5/support/announcements?annType=announcements-delistings&page={p}"
BIN = ("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
       "?type=1&catalogId={c}&pageNo={p}&pageSize=50")


def get(url: str) -> tuple[int, dict | None]:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, None


def ok_bybit(j):
    return j is not None and j.get("retCode") == 0


def ok_okx(j):
    # "51000 Parameter page error" with empty data is how OKX says "past the last page"
    return j is not None and (str(j.get("code")) == "0" or (str(j.get("code")) == "51000" and not j.get("data")))


def paged(name: str, url: str, ok, items) -> dict:
    """Fetch pages until an empty page; returns counts and any refusal."""
    n_items, refusals, p = 0, [], 1
    while p <= 400:
        f = CACHE / f"{name}_p{p}.json"
        if f.exists():
            j = json.loads(f.read_text())
        else:
            j = None
            for attempt in range(6):
                st, j = get(url.format(p=p))
                if ok(j):
                    break
                refusals.append({"page": p, "http": st, "body": str(j)[:200]})
                j = None
                time.sleep(5 * (attempt + 1))
            if j is None:
                return {"name": name, "pages": p - 1, "items": n_items, "stopped_on_refusal": p, "refusals": refusals[-3:]}
            f.write_text(json.dumps(j))
            time.sleep(0.5)
        rows = items(j)
        if not rows:
            break
        n_items += len(rows)
        p += 1
    return {"name": name, "pages": p - 1, "items": n_items, "refusals": refusals[-3:]}


def binance_catalog(c: int) -> int:
    arts, p = [], 1
    while p < 60:
        _st, j = get(BIN.format(c=c, p=p))
        if j is None:
            break
        a = j["data"]["catalogs"][0]["articles"]
        if not a:
            break
        arts += a
        p += 1
        if arts and min(x["releaseDate"] for x in arts) < 1788220800000:  # stop at 2026-09-01: earlier ones are in round 10's lists
            break
        time.sleep(0.4)
    (CACHE / f"binance_cat{c}_r12.json").write_text(json.dumps(arts))
    return len(arts)


if __name__ == "__main__":
    out = [paged("bybit", BYBIT, ok_bybit, lambda j: j["result"]["list"]),
           paged("okx", OKX, ok_okx, lambda j: j["data"][0]["details"] if j["data"] else [])]
    print(json.dumps(out)[:1500])
    if "binance" in sys.argv:
        print({c: binance_catalog(c) for c in (48, 49, 161)})
