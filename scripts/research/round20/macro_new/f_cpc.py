"""CPC population and gas weighted degree days, 1981 on; CPC 6-10 and 8-14 day outlook tables (FXUS06) with their time stamps."""
import re, sys, net, pandas as pd, io
B = "https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data"
def dd():
    out = []
    for y in range(1981, 2027):
        for f in ("UtilityGas.Heating", "Population.Cooling", "StatesCONUS.Heating", "StatesCONUS.Cooling"):
            t = net.get(f"{B}/{y}/{f}.txt", f"cpc/{y}_{f}.txt", fresh=False).decode()
            L = [x for x in t.splitlines() if "|" in x]; h = L[0].split("|")[1:]
            for x in L[1:]:
                p = x.split("|"); out.append((f, p[0].strip(), *map(float, p[1:len(h) + 1]))) if 0 else out.extend((f, p[0].strip(), a, float(b)) for a, b in zip(h, p[1:]) if b.strip())
    d = pd.DataFrame(out, columns=["file", "region", "day", "v"]); d["day"] = pd.to_datetime(d.day)
    d["v"] = d.v.astype("float32"); d.to_parquet(net.D / "cpc_dd.parquet"); print(d.groupby("file").agg(n=("v", "size"), a=("day", "min"), b=("day", "max")))
def outlook():
    for y in range(2001, 2027):
        for q in range(1, 13):
            e = f"{y + (q == 12)}-{q % 12 + 1:02d}-01"
            u = f"https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?pil=PMDMRD&fmt=text&limit=9999&sdate={y}-{q:02d}-01&edate={e}"
            try: b = net.get(u, f"iem/{y}_{q:02d}.txt", wait=1.0)
            except Exception as ex: print(y, q, repr(ex)[:80]); continue
        print(y, len(b), flush=True)
if __name__ == "__main__": globals()[sys.argv[1]]()
