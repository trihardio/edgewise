"""Reviewer's own loaders: futures returns, export sales parsed from the raw pages, gas storage, degree days."""
import re, html, json, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent; M19 = H.parent.parent / "round19/macro/data"; RAW = H.parent / "macro_new/data/raw"; LD = H.parent / "macro_new/data"; D = H / "data"
FUT = ['CORN','SOYBEAN','SOYMEAL','SOYOIL','WHEAT','REDWHEAT','COTTON2','RICE','LIVECOW','LEANHOG','GAS_US','CRUDE_W','BRENT-LAST','GASOILINE','HEATOIL','COPPER','GOLD','SILVER','PLAT','PALLAD','OATIES','FEEDCOW','GASOIL']

def futures():
    m = pd.read_csv(M19 / "meta.csv").set_index("i"); have = [i for i in FUT if i in m.index]
    px = pd.read_parquet(M19 / "e_px.parquet", columns=have).astype(float); ch = pd.read_parquet(M19 / "e_chg.parquet", columns=have).astype(float)
    r = (ch / px.ffill(limit=10).shift(1).abs())["1989":]
    return r[r.index.dayofweek < 5], m.loc[have]

CODE = {"401": "corn", "801": "soybeans", "901": "meal", "902": "oil", "101": "hrw", "102": "srw", "103": "hrs", "107": "allwheat", "1404": "cotton", "1505": "rice"}
def esr_pages():
    """The archived 'h###.htm' pages. One row a week: exports, accumulated, net, outstanding, next-year net, next-year outstanding."""
    out = []
    num = lambda x: -float(x[1:-1].replace(",", "")) if x.startswith("(") else float(x.replace(",", ""))
    for c, n in CODE.items():
        t = html.unescape(re.sub(r"<[^>]+>", " ", (RAW / f"esr/h{c}.htm").read_text(errors="replace")))
        rows = re.findall(r"(\d\d/\d\d/\d{4})((?:\s+\(?-?[\d,]+\)?){6})", t)
        d = pd.DataFrame([[pd.Timestamp(a)] + [num(x) for x in b.split()] for a, b in rows], columns=["w", "exp", "acc", "net", "out", "nnet", "nout"])
        d["c"] = n; out.append(d)
    return pd.concat(out)
def esr_api():
    out = []
    for c, n in CODE.items():
        f = RAW / f"esrapi/{c}_2026.json"
        if not f.exists(): continue
        d = pd.DataFrame(json.loads(f.read_text())); d["w"] = pd.to_datetime(d.weekEndingDate)
        g = d.groupby("w")[["weeklyExports", "accumulatedExports", "currentMYNetSales", "outstandingSales", "nextMYNetSales", "nextMYOutstandingSales"]].sum()
        g.columns = ["exp", "acc", "net", "out", "nnet", "nout"]; out.append(g.reset_index().assign(c=n))
    return pd.concat(out)

if __name__ == "__main__":
    r, m = futures(); r.to_parquet(D / "fut.parquet"); m.to_csv(D / "meta.csv")
    print(m[["ryr", "costvol", "costbp", "notional"]].round(3).to_string())
    print((r.abs() > .12).groupby(r.index.year).sum().loc[lambda x: x.sum(axis=1) > 0].iloc[:, :12].T.to_string()[:1500])
    a, b = esr_pages(), esr_api(); e = pd.concat([a, b]).drop_duplicates(["c", "w"]).sort_values(["c", "w"]); e.to_parquet(D / "esr.parquet")
    print(e.groupby("c").w.agg(["min", "max", "count"]).to_string()); print(b.groupby("c").w.agg(["min", "max", "count"]).to_string())
