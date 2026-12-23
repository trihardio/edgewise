"""Reviewer's own panel from the raw exchange summaries and raw KSEI zips. Nothing imported from the lab."""
import glob, io, pathlib, zipfile
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; RES = H.parents[1]; ROOT = H.parents[3]; D = H / "data"

def build():
    c = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "listed", "bid_vol", "offer_vol"]
    x = pd.concat([pd.read_parquet(f, columns=c) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=c)])
    x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); n = len(x); x = x.drop_duplicates(["date", "code"], keep="last"); print("rows", n, "after dedupe", len(x))
    x = x[x.code.str.len() == 4]                       # ordinary shares only: rights and warrants have longer codes
    P = {k: x.pivot(index="date", columns="code", values=k).astype("float64") for k in c[2:]}
    dv = pd.read_parquet(RES / "round14/w1_idx_bear/cache/divs.parquet", filters=[("dividend", ">", 0), ("day", ">=", pd.Timestamp("2020-01-01"))])
    dv["code"] = dv.sym.str.replace("IDX:", ""); dv["day"] = dv.day.astype("datetime64[ns]")
    P["dps"] = dv.drop_duplicates(["day", "code"]).pivot(index="day", columns="code", values="dividend").reindex(index=P["close"].index, columns=P["close"].columns)
    pd.to_pickle(P, D / "panel.pkl")

def ksei():
    """month -> foreign-custodian shares and every other holder column, EQUITY rows only."""
    out = []
    for f in sorted((RES / "round20/idx_ownership/data/ksei").glob("Bal*.zip")):
        z = zipfile.ZipFile(f); i = z.infolist()[0]
        t = pd.read_csv(io.BytesIO(z.read(i)), sep="|", dtype=str, encoding="latin1"); t.columns = [k.strip() for k in t.columns]
        t = t[t["Type"].str.strip() == "EQUITY"]
        num = lambda k: pd.to_numeric(t[k].str.strip(), errors="coerce")
        out.append(pd.DataFrame({"asof": pd.Timestamp(f.name[14:22]), "made": pd.Timestamp(*i.date_time), "code": t["Code"].str.strip(), "sec": num("Sec. Num"), "price": num("Price"),
                                 **{k: num(k) for k in t.columns if k.startswith(("Local", "Foreign"))}, "ltot": num("Total"), "ftot": num("Total.1")}))
    k = pd.concat(out); k.to_parquet(D / "ksei.parquet"); return k

if __name__ == "__main__":
    (D / "panel.pkl").exists() or build(); k = ksei(); g = k.groupby("asof")
    print(pd.DataFrame({"n": g.size(), "made": g.made.first(), "ibnull": g["Foreign IB"].apply(lambda s: s.isna().mean())}).iloc[-75:].to_string())
