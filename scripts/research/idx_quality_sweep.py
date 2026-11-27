"""Run the earnings-quality and stress checks (edgewise.research.quality) on every liquid IDX stock and print the lists
a trader needs: P/E traps, profits that are mostly one-off, thin equity behind large liabilities, and the checklist
ranking. Free data (Yahoo statements, cached a day per stock); one polite request per uncached stock.

    .venv/bin/python scripts/research/idx_quality_sweep.py            # all liquid stocks
    .venv/bin/python scripts/research/idx_quality_sweep.py --show     # print the saved result only

Vault note: "2026-11-26 IDX earnings-quality sweep". The checklist is a reading aid, not a tested signal.
"""

from __future__ import annotations

import json
import sys
import time

from edgewise.data.market import ROOT
from edgewise.quant import sectors
from edgewise.research import idx_company, quality, stock

OUT = ROOT / "data" / "cache" / "stock" / "quality-sweep.json"


def sweep() -> dict:
    ctx = stock.context()
    liquid = ctx.f["liquid"].iloc[-1]
    tickers = [t for t in liquid.index if bool(liquid[t])]
    smap = sectors.sector_map()
    fx_usd = float(ctx.outside["USDIDR=X"]["close"].dropna().iloc[-1])
    rows, missing = [], []
    for n, t in enumerate(tickers, 1):
        fresh = not (idx_company.CACHE / f"fin-{t}.json").exists()
        try:
            s = idx_company._statements(t)
        except Exception as e:  # noqa: BLE001 - Yahoo has no statements for some stocks; list them, do not stop
            missing.append({"ticker": t, "why": f"{type(e).__name__}: {str(e)[:80]}"})
            continue
        finally:
            if fresh:
                time.sleep(1.0)
        cur = str(s["info"].get("financialCurrency") or "IDR")
        fx = 1.0 if cur == "IDR" else fx_usd if cur == "USD" else None
        close = ctx.p["close"][t].dropna()
        raw = float(ctx.p["raw_close"][t].dropna().iloc[-1])
        mcap = raw * float(ctx.p["listed"][t].dropna().iloc[-1])
        sector = smap.get(t, sectors.UNCLASSIFIED)
        q = quality.assess(s, mcap, fx, cur, bank=sector == "Financials", tech=quality.technical(close * raw / float(close.iloc[-1])))
        if not q:
            missing.append({"ticker": t, "why": "no annual pre-tax profit line"})
            continue
        tiles = {x["label"]: x["value"] for x in q["tiles"]}
        rows.append({"ticker": t, "sector": sector, "currency": cur, "mcap_t": round(mcap / 1e12, 2), "score": q["score"]["total"],
                     "max": q["score"]["max"], "pct": round(100 * q["score"]["total"] / q["score"]["max"]), "tone": q["tone"],
                     "flags": q["flags"], "tiles": tiles, "dims": {d["name"]: d["score"] for d in q["score"]["dimensions"]}})
        if n % 20 == 0:
            print(f"  {n}/{len(tickers)}", file=sys.stderr)
    out = {"as_of": str(ctx.dates[-1].date()), "universe": len(tickers), "rows": rows, "missing": missing}
    OUT.write_text(json.dumps(out), encoding="utf-8")
    return out


def show(out: dict) -> None:
    rows = out["rows"]
    print(f"as of {out['as_of']}: {len(rows)} of {out['universe']} liquid stocks scored; {len(out['missing'])} without statements: "
          + ", ".join(m["ticker"] for m in out["missing"]))
    tones = {k: sum(r["tone"] == k for r in rows) for k in ("good", "warn", "bad")}
    print("tone:", tones)

    def has(r: dict, text: str) -> bool:
        return any(text in f for f in r["flags"])

    for title, key in (("P/E TRAP (reported profit, core loss)", "is a trap"), ("ONE-OFF items half or more of pre-tax profit", "One-off items are"),
                       ("ASSOCIATES half or more of pre-tax profit", "Associates supplied"), ("OPERATIONS did not earn the profit", "Operations did not earn"),
                       ("LATEST HALF not from operations / turned to loss", "Latest two quarters"), ("LIABILITIES over 2x market value", "Liabilities are"),
                       ("NEGATIVE owners' equity", "Owners' equity is negative"), ("INTEREST cover under 1.5x", "covers the interest bill"),
                       ("ALTMAN Z'' distress", "distress zone"), ("DEBT takes over 10 years / FCF negative", "debt")):
        hit = [r for r in rows if has(r, key)]
        print(f"\n{title}: {len(hit)}")
        print("  " + ", ".join(f"{r['ticker']}({r['sector'][:4]})" for r in sorted(hit, key=lambda r: -r["mcap_t"])[:40]))
    ranked = sorted(rows, key=lambda r: (-r["pct"], -r["mcap_t"]))
    print("\nTOP 15 checklist:")
    for r in ranked[:15]:
        print(f"  {r['ticker']:5s} {r['score']:>2}/{r['max']:<2} {r['pct']:>3}%  {r['sector'][:18]:18s} mcap {r['mcap_t']:>7.1f}T  core P/E {r['tiles'].get('P/E on core profit', '-')}")
    print("\nBOTTOM 15 checklist:")
    for r in ranked[-15:]:
        print(f"  {r['ticker']:5s} {r['score']:>2}/{r['max']:<2} {r['pct']:>3}%  {r['sector'][:18]:18s} mcap {r['mcap_t']:>7.1f}T  flags {len(r['flags'])}")
    by: dict[str, list[int]] = {}
    for r in rows:
        by.setdefault(r["sector"], []).append(r["pct"])
    print("\nBY SECTOR (mean checklist %, n):")
    for s, v in sorted(by.items(), key=lambda kv: -sum(kv[1]) / len(kv[1])):
        print(f"  {s[:26]:26s} {sum(v) / len(v):5.1f}%  n={len(v)}")


if __name__ == "__main__":
    show(json.loads(OUT.read_text(encoding="utf-8")) if "--show" in sys.argv and OUT.exists() else sweep())
