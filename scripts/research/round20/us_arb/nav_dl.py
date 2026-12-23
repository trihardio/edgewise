"""Published equity and net asset value a share of US lenders from data.sec.gov (one small request at a time; first filing date of every value kept) -> data/lender_facts.parquet"""
import gzip, json, time, http.client
from lender_nav import *
def get(con, u):
    for i in range(6):
        time.sleep(.3)
        try:
            if con[0] is None: con[0] = http.client.HTTPSConnection("data.sec.gov", timeout=30)
            con[0].request("GET", u, headers={"User-Agent": "paper-research-reader", "Accept-Encoding": "gzip"}); r = con[0].getresponse(); b = r.read()
            if r.status == 200: return json.loads(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
            if r.status == 404: return None
            time.sleep(15 * (i + 1))
        except Exception: con[0] = None; time.sleep(3 * (i + 1))
if __name__ == "__main__":
    f = D / "lender_facts.parquet"; old = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["cik"]); ck = [c for c in data()[0] if c not in set(old.cik)]; con = [None]; out = [old] if len(old) else []; print("to fetch", len(ck), flush=True)
    for n, c in enumerate(ck):
        L = [dict(cik=c, tag="none", end=None, val=None, filed=None, form=None)]
        for tag in ("StockholdersEquity", "NetAssetValuePerShare", "PreferredStockValue", "CommonStockSharesOutstanding"):
            j = get(con, f"/api/xbrl/companyconcept/CIK{c}/us-gaap/{tag}.json")
            for un, v in ((j or {}).get("units") or {}).items(): L += [dict(cik=c, tag=tag, end=x["end"], val=float(x["val"]), filed=x["filed"], form=x["form"]) for x in v]
        out.append(pd.DataFrame(L).drop_duplicates(["tag", "end", "val", "filed"]))
        if n % 20 == 19 or n == len(ck) - 1: pd.concat(out).to_parquet(f); print(n + 1, sum(len(o) for o in out), flush=True)
