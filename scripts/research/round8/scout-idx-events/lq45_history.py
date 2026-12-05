"""Scout round 8: rebuild LQ45 membership history 2019+ from IDX's own evaluation announcements (www.idx.id GetStockUploader zips).
Access rule as in idx_id_probe.py (named client, 1 request/s, no login). Evaluations announced 2018-01-01 or later only.
Writes lq45_evaluations_2018plus.csv (one row per evaluation) and lq45_changes_2018plus.csv (additions/deletions between consecutive lists)."""
import io, re, time, zipfile, json, sys
from pathlib import Path
import pandas as pd, requests
from xlsx_min import read_xlsx

B = "https://www.idx.id"; UA = {"User-Agent": "Edgewise"}
OUT = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-events"
idx_type = sys.argv[1] if len(sys.argv) > 1 else "LQ45"


def jget(p):
    time.sleep(1.1); return requests.get(B + p, headers=UA, timeout=60).json()


evals = []
for yr in range(2018, 2027):
    j = jget(f"/secondary/get/StockData/GetStockUploader?typeIndex={idx_type}&year={yr}&table=stockIndex&locale=id")
    for x in j.get("Results", []):
        evals.append({"announce": x["Date"][:10], "desc": x["Description"], "url": x["AttachmentUrl"]})
evals = sorted(evals, key=lambda e: e["announce"]); print(idx_type, "evaluations listed:", len(evals))
rows = []
for e in evals:
    try:
        time.sleep(1.1)
        r = requests.get(B + e["url"], headers=UA, timeout=90)
        z = zipfile.ZipFile(io.BytesIO(r.content))
        xl = [n for n in z.namelist() if n.lower().endswith(".xlsx")]
        sh = read_xlsx(z.read(xl[0]))
        want = idx_type.upper()
        def codes_of(rows_):
            out = []
            for row in rows_:
                for v in row:
                    v = v.strip()
                    if re.fullmatch(r"[A-Z]{4}", v) and v not in ("KODE", "NAMA", "BARU", "LAMA", "BEI", "IDXL"):
                        out.append(v); break
            return out
        pick, best = None, -1
        for name_, rows_ in sh.items():
            head = " ".join(" ".join(r) for r in rows_[:4]).upper()
            if "JUMLAH SAHAM" in head or "BOBOT" in head:
                continue
            score = (want in head) * 1000 + len(codes_of(rows_))
            if score > best:
                best, pick = score, rows_
        first = pick
        codes = codes_of(first)
        per = next((" ".join(c) for c in first[:4] if c and c[0].lower().startswith("periode")), "")
        rows.append({**{k: e[k] for k in ("announce", "desc")}, "period": per, "n": len(codes), "codes": " ".join(codes)})
    except Exception as ex:  # noqa: BLE001
        rows.append({"announce": e["announce"], "desc": e["desc"], "period": "ERR " + repr(ex)[:50], "n": 0, "codes": ""})
D = pd.DataFrame(rows); D.to_csv(OUT / f"{idx_type.lower()}_evaluations_2018plus.csv", index=False)
print(D[["announce", "desc", "n"]].to_string(max_colwidth=40)[:1800])
chg = []
prev = None
for _, r in D.iterrows():
    cur = set(r.codes.split())
    if prev is not None and cur:
        chg.append({"announce": r.announce, "desc": r.desc, "added": " ".join(sorted(cur - prev)), "dropped": " ".join(sorted(prev - cur)),
                    "n_add": len(cur - prev), "n_drop": len(prev - cur)})
    if cur: prev = cur
C = pd.DataFrame(chg); C.to_csv(OUT / f"{idx_type.lower()}_changes_2018plus.csv", index=False)
print("changes:", len(C), "| total additions", int(C.n_add.sum()), "| per year:", C.groupby(C.announce.str[:4]).n_add.sum().to_dict())
