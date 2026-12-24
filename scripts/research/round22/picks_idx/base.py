"""Arrays for the picks lab from the repaired IDX table: data/*.npy (stocks x days), names, days, breadth, foreign buying. Prices are total return; R is the quoted price."""
import sys, glob, pathlib
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; ROOT = ME.parents[3]; RES = ROOT / "scripts/research"; D = ME / "data"
sys.path.insert(0, str(ROOT / "src"))
def main():
    p = pd.read_pickle(RES / "round22/idx_dead/data/panel_repaired.pkl"); d = p["C"].index; k = d >= "2002-01-01"
    cols = [c for c in p["C"].columns if len(c) == 8 and c[4:].isalpha()]; days = d[k]
    for q in "OHLCRV": np.save(D / f"{q}.npy", p[q].loc[k, cols].to_numpy("float32").T.copy())
    np.save(D / "X.npy", p["X"][k].to_numpy("float64")); np.save(D / "days.npy", days.values.astype("datetime64[D]")); np.save(D / "names.npy", np.array([c[4:] for c in cols]))
    C = p["C"].loc[k, cols]; del p
    from lemma.data import breadth
    f = C.ffill(limit=20)                                  # a stock counts for a month after its last trade
    b = pd.DataFrame({"n": f.notna().sum(axis=1)})
    for w in breadth.WINDOWS:
        ma = f.rolling(w, min_periods=w).mean(); h = ma.notna() & f.notna(); b[f"above{w}"] = (((f > ma) & h).sum(axis=1) / h.sum(axis=1).where(h.sum(axis=1) >= 60)).round(4)
    b.to_csv(D / "breadth.csv", index_label="date"); a = breadth.table("idx"); j = b.join(a, rsuffix="_app").loc["2009":]
    print(C.shape, days[0], days[-1], "breadth50 mean diff to the app's", (j.above50 - j.above50_app).groupby(j.index.year).mean().round(3).to_dict(), "corr", j.above50.corr(j.above50_app).round(4))
    c = ["date", "code", "close", "value", "fbuy", "fsell"]; fs = sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))
    import pyarrow.parquet as pq
    print(pq.ParquetFile(fs[0]).schema.names)
    x = pd.concat([pd.read_parquet(f, columns=c) for f in fs] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=c)], ignore_index=True); x["date"] = pd.to_datetime(x.date); x = x.drop_duplicates(["date", "code"], keep="last")
    x["net"] = ((x.fbuy - x.fsell) * x.close).astype("float32")
    for q in ("net", "value"): x.pivot(index="date", columns="code", values=q).reindex(columns=[c[4:] for c in cols]).astype("float32").to_parquet(D / f"f_{q}.parquet")
    print("foreign from", x.date.min(), x.date.max(), "names", x.code.nunique())
if __name__ == "__main__": main()
