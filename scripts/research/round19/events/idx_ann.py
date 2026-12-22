"""Download every IDX disclosure title with its publication time (idx.id, public, no key). One parquet a month."""
import calendar, pathlib, sys, time
import pandas as pd, requests
D = pathlib.Path(__file__).parent / "data/idx_ann"; D.mkdir(parents=True, exist_ok=True)
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0"

def page(a, b, i, n=1000):
    for k in range(5):
        try:
            r = s.get("https://www.idx.id/primary/ListedCompany/GetAnnouncement", timeout=90, params=dict(
                kodeEmiten="", emitenType="*", indexFrom=i, pageSize=n, dateFrom=a, dateTo=b, lang="id", keyword=""))
            j = r.json(); return j["ResultCount"], [x["pengumuman"] for x in j["Replies"]]
        except Exception as e:
            print(a, i, type(e).__name__, flush=True); time.sleep(5 * (k + 1))
    raise SystemExit("source refuses; stop")

if __name__ == "__main__":
    for ym in pd.period_range("2021-06", "2026-12", freq="M"):
        f = D / f"{ym}.parquet"
        if f.exists() and str(ym) != "2026-12": continue
        a, b = f"{ym.year}{ym.month:02d}01", f"{ym.year}{ym.month:02d}{calendar.monthrange(ym.year, ym.month)[1]}"
        rows, i, tot = [], 0, 1
        while len(rows) < tot:
            tot, x = page(a, b, i); time.sleep(.6)
            if not x: break
            rows += x; i += 1
            if i == 1 and tot > 1000:                       # indexFrom may be a page number or a row offset: check once
                t2, y = page(a, b, 1); 
                step = 1 if y and y[0]["Id2"] != x[1]["Id2"] else 1000
            if tot > 1000 and step == 1000: i = len(rows)
        d = pd.DataFrame(rows)
        if len(d):
            d = d.assign(code=d.Kode_Emiten.str.strip())[["Id2", "TglPengumuman", "code", "JudulPengumuman", "PerihalPengumuman", "Form_Id", "JenisPengumuman"]].drop_duplicates("Id2")
            d.to_parquet(f)
        print(ym, tot, len(d), flush=True)
