"""Exchange lists with history: UMA, suspensions, calendar, special monitoring board, digital statistic tables (idx.id, public)."""
import pathlib, time, json, sys
import pandas as pd, requests
D = pathlib.Path(__file__).parent / "data/idx_lists"; D.mkdir(parents=True, exist_ok=True)
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0"
def get(u, **p):
    for k in range(4):
        try:
            r = s.get("https://www.idx.id" + u, params=p, timeout=90); time.sleep(.5); return r.json()
        except Exception as e: err = e; time.sleep(3 * (k + 1))
    print("fail", u, p, type(err).__name__); return {}
def save(name, rows):
    d = pd.DataFrame(rows); d.to_parquet(D / f"{name}.parquet") if len(d) else None
    print(name, d.shape, list(d.columns)[:16], d.head(1).to_dict("records")[0] if len(d) else "", flush=True); return d
if __name__ == "__main__":
    for n, u in [("uma", "GetUma"), ("susp", "GetSuspension")]:
        save(n, get("/primary/NewsAnnouncement/" + u, indexFrom=0, pageSize=5000, dateFrom="20050101", dateTo="20261222").get("Results", []))
    save("monitor", (lambda j: j if isinstance(j, list) else j.get("data") or j.get("Results") or j.get("Data") or [])(get("/secondary/get/SpecialMonitoringEffects/MonitoringEffectsHistorical", startDate="20200101", endDate="20261222", View="Table")))
