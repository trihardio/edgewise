"""Chinese commodity futures, every single contract (expired ones too), daily with volume and open interest, from Sina's open price service.
One small request at a time. Sina keeps contracts that expired from about 2019 on. One parquet a product; a finished product is not fetched again."""
import json, sys, time, urllib.request, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data/cn"
ALL, T3, T5, ODD, EVEN = range(1, 13), (1, 5, 9), (1, 5, 10), (1, 3, 5, 7, 9, 11), (2, 4, 6, 8, 10, 12)
P = dict(CU=ALL, RB=T5, I=T3, M=T3, SC=ALL, AU=EVEN, AG=ALL, AL=ALL, ZN=ALL, NI=ALL, PB=ALL, SN=ALL, HC=T5, J=T3, JM=T3, C=ODD, CS=ODD, A=ODD, Y=T3, P=T3, L=T3, V=T3, PP=T3, EG=T3, TA=T3, MA=T3, SR=T3, CF=T3, OI=T3, RM=T3,
         FG=T3, SA=T3, UR=T3, RU=T3, FU=T3, SS=ALL, BU=ALL, SP=ALL, NR=ALL, EB=ALL, PG=ALL, JD=ALL, LH=ODD, AP=(1, 3, 4, 5, 10, 11, 12), CJ=(1, 3, 5, 7, 9, 12), SF=ALL, SM=ALL, PF=ALL, PK=(1, 3, 4, 10, 11, 12), PX=T3, SH=ALL, CY=T3, ZC=T3,
         LU=ALL, AO=ALL, BR=ALL, SI=ALL, LC=ALL, PS=ALL, WR=T5, RR=ALL, FB=ALL)
def get(s):
    for n in range(4):
        try:
            u = f"https://stock2.finance.sina.com.cn/futures/api/json.php/InnerFuturesNewService.getDailyKLine?symbol={s}"
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=30).read() or b"null") or []
        except Exception as e:
            print(s, "retry", repr(e)[:80], flush=True); time.sleep(5 * (n + 1))
    raise SystemExit("source stopped answering")
for p in (sys.argv[1:] or P):
    f = D / f"{p}.parquet"
    if f.exists(): continue
    o, n, first = [], 0, None
    for y in range(18, 29):
        for m in P[p]:
            if (y, m) < (18, 9) or (y, m) > (27, 12): continue
            s = f"{p}{y:02d}{m:02d}"; d = get(s); n += 1; time.sleep(.35)
            if d: o.append(pd.DataFrame(d).assign(k=(2000 + y) * 12 + m)); first = first or s
    if o:
        x = pd.concat(o); x["d"] = pd.to_datetime(x.d)
        for k in "ohlcvps": x[k] = pd.to_numeric(x[k], errors="coerce").astype("float32")
        t = f.with_suffix(".tmp"); x.to_parquet(t); t.rename(f)
    print(p, "asked", n, "got", len(o), "first", first, flush=True)
