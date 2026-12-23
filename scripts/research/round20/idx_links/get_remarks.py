"""Daily `Remarks` (coded index membership) and index share count of every listed stock, from the exchange's public daily summary, 2020 on."""
import pathlib, time, sys
import pandas as pd, requests
D = pathlib.Path(__file__).resolve().parent / "data/rem"; ROOT = pathlib.Path(__file__).resolve().parents[4]
s = requests.Session(); s.headers["User-Agent"] = "paper-research-reader"
days = pd.read_pickle(ROOT / "scripts/research/round19/idx52w/data/panel.pkl")["X"].index; days = days[days >= "2020-01-02"]
bad = 0
ONLY = 1
for ym, g in days.groupby(days.to_period("M")).items():
    f = D / f"{ym}.parquet"
    if f.exists(): continue
    g = g[[min(5, len(g) - 1)]]  # one session a month: membership changes fall on the first session of a month
    out = []
    for d in g:
        for k in range(4):
            try:
                x = s.get("https://www.idx.id/primary/TradingSummary/GetStockSummary", params=dict(length=9999, start=0, date=f"{d:%Y%m%d}"), timeout=90).json()["data"]; break
            except Exception as e: x = None; bad += 1; time.sleep(6 * (k + 1))
        if bad > 60: raise SystemExit("source refuses; stop")
        if x: out += [(d, r["StockCode"].strip(), r["Remarks"], r["WeightForIndex"], r["ListedShares"], r["IndexIndividual"]) for r in x]
        time.sleep(.35)
    pd.DataFrame(out, columns=["date", "code", "rem", "wfi", "listed", "idx_ind"]).to_parquet(f); print(ym, len(g), len(out), flush=True)
