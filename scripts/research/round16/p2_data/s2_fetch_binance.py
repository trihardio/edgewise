"""Task 2: Binance 1h and 15m klines + funding for every coin in plan.json, written under binance/{1h,15m,funding}/.

Each series = the bars already in the project caches (read only) + archive months they lack (monthly zips, each checked
against its .CHECKSUM sha256). Resumable: a series whose output file exists is skipped (writes are atomic).
Existing caches are never modified.

  .venv/bin/python -I scripts/research/round16/p2_data/s2_fetch_binance.py [1h|15m|funding ...]
"""
from __future__ import annotations

import csv
import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from s1b_gaps import DISK  # noqa: E402

SKIP_REUSED = {"ANTUSDT", "NUUSDT", "MDTUSDT"}  # symbol reused by a TradFi perp; handled by s2b_reused.py
LOG = c.HERE / "logs" / "fetch_log.csv"
FUND_DIRS = [c.BV / "funding", c.BV / "funding_archive", c.ROOT / "data" / "cache" / "round13_crypto" / "funding_ext",
             c.ROOT / "data" / "cache" / "round13_crypto" / "funding"]
inv = json.loads((c.HERE / "inventory.json").read_text())
rows_log: list[dict] = []


def existing(sym: str, iv: str) -> pd.DataFrame | None:
    parts = []
    for d in DISK[iv]:
        f = d / f"{sym}.parquet"
        if f.exists():
            parts.append(pd.read_parquet(f))
    if not parts:
        return None
    df = pd.concat(parts)
    return df[~df.index.duplicated(keep="first")].sort_index()


def month_zip(kind: str, sym: str, iv: str | None, month: str) -> tuple[bytes | None, str]:
    """(zip bytes or None, checksum state: ok | bad | nosidecar | missing | notzip)."""
    stem = f"{sym}-{iv}-{month}" if iv else f"{sym}-fundingRate-{month}"
    path = f"data/futures/um/monthly/{kind}/{sym}/{iv + '/' if iv else ''}{stem}.zip"
    for attempt in range(2):
        raw = c.get(f"{c.CDN}/{path}")
        if raw is None:
            return None, "missing"
        try:
            zipfile.ZipFile(io.BytesIO(raw)).namelist()
        except zipfile.BadZipFile:
            return None, "notzip"  # an API refusal sent as HTTP 200
        ok = c.checksum_ok(raw, c.get(f"{c.CDN}/{path}.CHECKSUM"))
        if ok is None:
            return raw, "nosidecar"
        if ok:
            return raw, "ok"
    return None, "bad"


def kl_one(item: tuple[str, str, list[str]]) -> dict:
    sym, iv, months = item
    out = c.HERE / "binance" / iv / f"{sym}.parquet"
    if out.exists():
        return {}
    ex = existing(sym, iv)
    new, st = [], {"ok": 0, "bad": 0, "nosidecar": 0, "missing": 0, "notzip": 0}
    for m in months:
        raw, state = month_zip("klines", sym, iv, m)
        st[state] += 1
        if raw is not None:
            f = c.parse_zip(raw)
            if f.empty:
                st["notzip"] += 1  # zip parsed but no bars
            else:
                new.append(f)
    parts = ([ex] if ex is not None else []) + new
    if not parts:
        return {"sym": sym, "iv": iv, "rows": 0, **st}
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="first")].sort_index()
    df = df[df.index < pd.Timestamp(f"{c.LAST_MONTH}-01", tz="UTC") + pd.offsets.MonthBegin(1)]
    df.index = df.index.as_unit("us")
    c.atomic_parquet(df, out)
    return {"sym": sym, "iv": iv, "rows": len(df), "new_months": len(new), "first": df.index[0], "last": df.index[-1], **st}


def fund_existing(sym: str) -> pd.DataFrame | None:
    parts = [pd.read_parquet(d / f"{sym}.parquet") for d in FUND_DIRS if (d / f"{sym}.parquet").exists()]
    if not parts:
        return None
    df = pd.concat(parts)
    return df[~df.index.duplicated(keep="first")].sort_index()


def fund_one(sym: str) -> dict:
    out = c.HERE / "binance" / "funding" / f"{sym}.parquet"
    if out.exists():
        return {}
    arch = [m for m, _ in inv[sym]["fund"] if m <= c.LAST_MONTH]
    ex = fund_existing(sym)
    have = set(ex.index.strftime("%Y-%m")) if ex is not None else set()
    need = [m for m in arch if m not in have or m == c.LAST_MONTH]
    rows, st = [], {"ok": 0, "bad": 0, "nosidecar": 0, "missing": 0, "notzip": 0}
    for m in need:
        raw, state = month_zip("fundingRate", sym, None, m)
        st[state] += 1
        if raw is None:
            continue
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            txt = z.read(z.namelist()[0]).decode("utf-8")
        for ln in txt.splitlines():
            p = ln.split(",")
            if p and p[0].isdigit():
                rows.append((int(p[0]), float(p[-1])))
    parts = [ex] if ex is not None else []
    if rows:
        d = pd.DataFrame(rows, columns=["t", "rate"])
        d.index = pd.to_datetime(d.pop("t"), unit="ms", utc=True)
        d.index.name = "t"
        parts.append(d)
    if not parts:
        return {"sym": sym, "iv": "fund", "rows": 0, **st}
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="first")].sort_index()
    df = df[df.index < pd.Timestamp(f"{c.LAST_MONTH}-01", tz="UTC") + pd.offsets.MonthBegin(1)]
    df.index = df.index.as_unit("us")
    c.atomic_parquet(df, out)
    return {"sym": sym, "iv": "fund", "rows": len(df), "new_months": len(need), "first": df.index[0], "last": df.index[-1], **st}


def main() -> None:
    which = sys.argv[1:] or ["1h", "15m", "funding"]
    meta = pd.read_csv(c.HERE / "inventory.csv")
    coins = [s for s in meta.loc[(meta["kind"] == "usdt_perp") & (meta["class"] == "coin"), "symbol"] if s not in SKIP_REUSED]
    plan = json.loads((c.HERE / "plan.json").read_text())
    LOG.parent.mkdir(exist_ok=True)
    new_file = not LOG.exists()
    t0 = time.time()
    for w in which:
        if w == "funding":
            todo = [(fund_one, s) for s in coins if inv[s]["fund"] or fund_existing(s) is not None]
        else:
            todo = []
            for s in coins:
                allm = [m for m, _ in inv[s][w] if m <= c.LAST_MONTH]
                if allm:
                    todo.append((kl_one, (s, w, [m for m in plan.get(s, {}).get(w, [])])))
        print(w, len(todo), "series", flush=True)
        with ThreadPoolExecutor(8) as ex, LOG.open("a", newline="") as fh:
            wr = csv.DictWriter(fh, ["sym", "iv", "rows", "new_months", "first", "last", "ok", "bad", "nosidecar", "missing", "notzip"])
            if new_file:
                wr.writeheader()
                new_file = False
            for k, res in enumerate(ex.map(lambda t: t[0](t[1]), todo), 1):
                if res:
                    wr.writerow(res)
                    fh.flush()
                if k % 50 == 0:
                    print(w, k, f"{time.time() - t0:.0f}s", flush=True)
    print("done", f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
