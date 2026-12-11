"""Fetch MSCI quarterly index review public lists (Global Standard 'ST' and Small Cap 'SC'), Feb/May/Aug/Nov
2015-2026, from msci.com's public PDF links (no login). One request every 1.5 s, cached; a payload that is not a PDF
is not cached. Files go to data/results/research/idx_round13/w3_events/msci_raw/ (downloaded data only).
  .venv/bin/python -I scripts/research/idx_round13/w3_events/msci_fetch.py"""
import sys, time, urllib.request
from pathlib import Path
RAW = Path(__file__).resolve().parents[4] / "data/results/research/idx_round13/w3_events/msci_raw"
RAW.mkdir(parents=True, exist_ok=True)
URL = {"ST": "https://www.msci.com/eqb/gimi/stdindex/MSCI_{t}_STPublicList.pdf",
       "SC": "https://www.msci.com/eqb/gimi/smallcap/MSCI_{t}_SCPublicList.pdf"}
bad = []
for y in range(15, 27):
    for m in ("Feb", "May", "Aug", "Nov"):
        for kind, u in URL.items():
            f = RAW / f"{m}{y:02d}_{kind}.pdf"
            if f.exists():
                continue
            time.sleep(1.5)
            try:
                req = urllib.request.Request(u.format(t=f"{m}{y:02d}"), headers={"User-Agent": "Edgewise-research"})
                body = urllib.request.urlopen(req, timeout=60).read()
            except Exception as e:  # noqa: BLE001
                bad.append((f.name, repr(e)[:60])); continue
            if body[:5] != b"%PDF-":
                bad.append((f.name, "not a pdf")); continue
            f.write_bytes(body)
print("files:", len(list(RAW.glob("*.pdf"))), "failed:", bad)
