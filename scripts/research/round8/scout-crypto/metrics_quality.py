"""Binance Vision futures/um daily metrics: non-empty share per column for sample days (design window only)."""
import urllib.request, io, zipfile, csv
UA={"User-Agent":"edgewise-research-scout/1.0"}
cols=None
for sym in ["BTCUSDT","LINKUSDT","DOGEUSDT"]:
    for day in ["2020-10-15","2021-06-15","2021-12-15","2022-06-15","2023-06-15","2024-03-15"]:
        u=f"https://data.binance.vision/data/futures/um/daily/metrics/{sym}/{sym}-metrics-{day}.zip"
        try:
            z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()))
        except Exception as e:
            print(sym,day,"missing"); continue
        r=list(csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))))
        h,rows=r[0],r[1:]
        ne={c:round(sum(1 for x in rows if x[i]!="")/len(rows),2) for i,c in enumerate(h) if c not in("create_time","symbol")}
        print(sym,day,len(rows),{k.replace("sum_","s_").replace("count_","c_").replace("_long_short","_ls"):v for k,v in ne.items()})
