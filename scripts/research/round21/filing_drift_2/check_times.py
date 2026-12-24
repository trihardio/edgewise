"""Are the acceptance seconds right? A sample of small companies against data.sec.gov (one request a company)."""
import json, time, urllib.request
from early import *
z, nm = base(); t = pd.read_parquet(DD / "times.parquet"); t["j"], t["mc"], t["a"] = z["j"], z["mc"], z["a"].astype(int); u = t[(t.mc < 3e8) & (yr[t.a] >= 2016) & t.et.notna()]; js = np.random.default_rng(3).choice(u.j.unique(), 45, replace=False); o = []
k8 = pd.read_parquet(ME.parent / "us_text/data/k8.parquet", columns=["j", "an", "et", "fd"]); k8 = k8[pd.to_datetime(k8.fd) >= "2016-01-01"]
for j_ in js:
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data.sec.gov/submissions/CIK{int(ciks[j_]):010d}.json", headers={"User-Agent": "paper-research-reader"}), timeout=30))["filings"]["recent"]
    except OSError as e: print(e); continue
    s = dict(zip(d["accessionNumber"], d["acceptanceDateTime"])); o += [("rep", s[n], x) for n, x in zip(u.an[u.j == j_], u.et[u.j == j_]) if n in s] + [("8k", s[n], x) for n, x in zip(k8.an[k8.j == j_], k8.et[k8.j == j_]) if n in s]; time.sleep(.3)
o = pd.DataFrame(o, columns=["w", "sec", "ours"]); o["sec"] = pd.to_datetime(o.sec, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); o["d"] = ((pd.to_datetime(o.ours) - o.sec).dt.total_seconds() / 3600).round(2)
for w, g in o.groupby("w"): print(w, len(g), "hours ours minus SEC", g.d.round().value_counts().head(6).to_dict(), "ours early by over a minute", (g.d < -.02).mean().round(4))
