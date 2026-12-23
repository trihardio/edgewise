"""PDFs of the ownership filings, about 10 KB each. Only stocks a book could trade: 20-day median value of at least Rp 1bn at the time of filing."""
import json, pathlib, sys, time
import pandas as pd, panel
import requests
S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"     # one kept connection: a new handshake for each 10 KB file took longer than the file
def get(url, out, pause):
    out.parent.mkdir(exist_ok=True); time.sleep(pause)
    try: r = S.get(url, timeout=60)
    except requests.RequestException: time.sleep(5); return False
    if r.status_code != 200 or r.content[:4] != b"%PDF": return False
    out.write_bytes(r.content); return True
D = panel.D / "lk"; v = pd.read_parquet(panel.D / "p_val20.parquet")
def table():
    R = []
    for f in sorted(D.glob("list_*.json")):
        for r in json.load(open(f))["Replies"]:
            p = r["pengumuman"]; a = [x for x in r["attachments"] if x["FullSavePath"].lower().split("?")[0].rstrip("0123456789-").endswith(".pdf") or ".pdf" in x["FullSavePath"].lower()]
            R.append(dict(t=pd.Timestamp(p["TglPengumuman"]), code=p["Kode_Emiten"].strip()[:4], title=p["JudulPengumuman"].strip(), url=a[0]["FullSavePath"].replace("idx.co.id", "idx.id") if a else None, n=len(a), name=a[0]["OriginalFilename"] if a else None))
    d = pd.DataFrame(R).drop_duplicates("url").sort_values("t"); i = v.index.searchsorted(d.t.dt.normalize()) - 1
    d["val"] = [v.iat[k, v.columns.get_loc(c)] if c in v.columns and k >= 0 else float("nan") for k, c in zip(i, d.code)]; return d
if __name__ == "__main__":
    done = 0
    for k in range(40):
        d = table(); q = d[(d.val >= 1e9) & d.url.notna() & d.name.fillna("").str.startswith("LK-")].sort_values("t", ascending=False); q["out"] = [D / "pdf" / u.split("?")[0].split("/")[-1].replace(".pdf-0", ".pdf") for u in q.url]
        q = q[[not o.exists() for o in q.out]].sort_values("t"); q = pd.concat([q.iloc[i::25] for i in range(25)]); print("round", k, "all", len(d), "left", len(q), flush=True)
        if not len(q) and len(list(D.glob("list_*.json"))) >= 42: break
        if not len(q): time.sleep(60); continue
        for j, r in enumerate(q.itertuples()):
            ok = get(r.url, r.out, .4); done += ok
            if j % 100 == 0: print(j, r.t, r.code, ok, done, flush=True)
            if j == 3000: break
