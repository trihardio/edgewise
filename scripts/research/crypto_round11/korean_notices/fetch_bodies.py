"""Fetch the body of Upbit notices whose title names no ticker ("유의 종목 지정 안내 (18종)" and the like).

Public endpoint https://api-manager.upbit.com/api/v1/announcements/<id>, default client identity, one request a
second. Saved to data/cache/round11_korean_notices/bodies/<id>.json only when the payload says success.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import events  # noqa: E402

BODIES = events.ROOT / "data" / "cache" / "round11_korean_notices" / "bodies"


def body(i: int) -> dict | None:
    f = BODIES / f"{i}.json"
    if f.exists():
        return json.loads(f.read_text())
    for k in range(3):   # 429 after 9 requests at 1/s on 2026-12-08: back off, then give up
        try:
            with urllib.request.urlopen(f"https://api-manager.upbit.com/api/v1/announcements/{i}", timeout=30) as r:
                j = json.loads(r.read())
            break
        except urllib.error.HTTPError as ex:
            if ex.code != 429 or k == 2:
                print("refused", i, ex.code)
                return None
            time.sleep(60)
    if not j.get("success") or "body" not in (j.get("data") or {}):
        print("refused or empty", i, str(j)[:200])
        return None
    BODIES.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(j["data"], ensure_ascii=False))
    time.sleep(3.0)
    return j["data"]


def main():
    e = pd.read_csv(events.OUT / "events.csv")
    ids = sorted(set(e[e.ticker.isna()].id))
    for i in ids:
        d = body(int(i))
        print(i, None if d is None else len(d["body"]))


if __name__ == "__main__":
    main()
