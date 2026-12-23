"""List of share-ownership filings (POJK 11/2017, then POJK 4/2024) with their PDF links, one JSON page a month."""
import calendar, json, pathlib, subprocess, time
import pandas as pd
H = pathlib.Path(__file__).parent; D = H / "data/lk"; D.mkdir(parents=True, exist_ok=True)
for ym in reversed(pd.period_range("2020-01", "2026-12", freq="M")):
    f = D / f"list_{ym}.json"
    if f.exists(): continue
    a, b = f"{ym.year}{ym.month:02d}01", f"{ym.year}{ym.month:02d}{calendar.monthrange(ym.year, ym.month)[1]}"
    for k in range(4):
        r = subprocess.run(["curl", "-s", "-f", "-m", "200", "-A", "paper-research-reader", "-o", str(f) + ".part", f"https://www.idx.id/primary/ListedCompany/GetAnnouncement?kodeEmiten=&emitenType=*&indexFrom=0&pageSize=1000&dateFrom={a}&dateTo={b}&lang=id&keyword=setiap+perubahan+kepemilikan"])
        try: j = json.load(open(str(f) + ".part")); break
        except Exception: j = None; time.sleep(10)
    if j is None: print(ym, "failed", r.returncode, flush=True); continue
    pathlib.Path(str(f) + ".part").rename(f); print(ym, j["ResultCount"], len(j["Replies"]), flush=True); time.sleep(1)
