"""NOAA STAR vegetation health, weekly by province and crop mask, 1982 on."""
import re, io, net, pandas as pd
Q = [("USA", p, t) for p in (14, 15, 16, 24, 28) for t in ("MAIZ", "SOYB")] + [("USA", p, "WHEA") for p in (17, 37, 35, 44)] + [("BRA", p, "CROP") for p in (13, 11, 16, 17, 23, 25, 8, 5)] + [("ARG", 0, "SOYB"), ("ARG", 0, "MAIZ"), ("CIV", 0, "CROP"), ("GHA", 0, "CROP"), ("VNM", 0, "CROP"), ("IND", 0, "CROP"), ("THA", 0, "CROP"), ("IDN", 0, "CROP"), ("MYS", 0, "CROP"), ("RUS", 0, "WHEA"), ("UKR", 0, "WHEA"), ("AUS", 0, "WHEA"), ("FRA", 0, "WHEA"), ("KAZ", 0, "WHEA"), ("COL", 0, "CROP"), ("USA", 44, "COTT")]
o = []
for c, p, t in Q:
    try: s = net.get(f"https://www.star.nesdis.noaa.gov/smcd/emb/vci/VH/get_TS_admin.php?country={c}&provinceID={p}&year1=1982&year2=2026&type=Mean&TagCropland={t}", f"vhi/{c}_{p}_{t}.csv", timeout=120, wait=2).decode("utf8", "ignore")
    except Exception as e: print(c, p, t, repr(e)[:80], flush=True); continue
    nm = re.search(r"data for (.*?), *from", s); d = pd.DataFrame([[float(x) for x in l.split(",")[:7]] for l in re.findall(r"(\d{4}, *\d+,[^<\n]*)", s)], columns="year week ndvi bt vci tci vhi".split()); d = d[(d.ndvi > 0) & (d.vhi >= 0)]; d["k"] = f"{c}_{p}_{t}"; o.append(d); print(c, p, t, nm and nm[1].strip(), len(d), d.year.min() if len(d) else "", round(d.ndvi.mean(), 3), flush=True)
pd.concat(o).to_parquet(net.D / "vhi.parquet")
