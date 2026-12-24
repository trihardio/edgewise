import sys; sys.path.insert(0,"scripts/research/round20"); from net import get
D="scripts/research/round21/etf_flows/data/wb/"
for t in ("20211130090355","20230321161950","20230602093928"):
    try: print(get(f"https://web.archive.org/web/{t}id_/http://accounts.profunds.com/etfdata/historical_nav.csv",D+f"all_{t}.csv",timeout=180))
    except Exception as e: print(t,e)
for s,ts in dict(uvxy=("20140327174607","20170506084102","20190714044728","20240104011925","20251009005725"),zsl=("20110719004054","20231226094754"),uym=("20120918123933","20120925121853","20231227055944"),upw=("20260407013002",),usd=("20260420155653",),urty=("20240605130433",),uwm=("20181008180214","20240605131157"),vixy=("20240513053751",),uvg=("20110719002925",),vers=("20240820000049",)).items():
    for t in ts:
        try: get(f"https://web.archive.org/web/{t}id_/http://accounts.profunds.com/etfdata/ByFund/{s.upper()}-historical_nav.csv",D+f"{s}_{t}.csv")
        except Exception as e: print(s,t,e)
