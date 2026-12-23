"""Phrase hits on the grid (21, 63, 252 sessions) -> data/fphr.npz; and a one-line event study of every phrase, cap $300m+ and price $3+ -> stdout."""
from items import counts
from ev2 import *
import glob
SETS = sorted({Path(x).name.rsplit("_", 1)[0] for x in glob.glob(str(W / "fts/*.parquet"))} - {"doubt"})
def hits(nm):
    f = duckdb.sql(f"select cik, an, any_value(fd) fd, any_value(items) items from read_parquet('{W}/fts/{nm}_*.parquet', union_by_name=true) where cik is not null group by 1,2").df(); f["j"] = f.cik.str.zfill(10).map(JX); f = f[f.j.notna()]; f["j"] = f.j.astype(int); f["k"] = after_date(pd.to_datetime(f.fd)); f = f.sort_values(["j", "k"]); f["since"] = f.groupby("j").k.diff().fillna(9999); return f.drop_duplicates(["j", "k"])
if __name__ == "__main__":
    X, nm = [], []
    for s in SETS:
        f = hits(s); X.append(counts(f.j.values, f.k.values)); nm += [f"{s}_{w}" for w in (21, 63, 252)]
        e = features(f[["j", "k", "since", "items"]]); e.to_parquet(W / f"e_{s}.parquet"); e = e[(e.p >= 3) & (e.mc >= 3e8) & ~(e.dv20 < 2e6)]; n = e[e.since > 252]; h = [100 * n.x63[n.y.between(a, b)].mean() for a, b in ((2010, 2014), (2015, 2019), (2020, 2026))]
        print(f"{s:11s} new", line(n, "x", (5, 21, 63, 126)), "63d by period %.1f %.1f %.1f" % tuple(h), "| again", line(e[e.since <= 252], "x", (21, 63)), flush=True)
    X = np.column_stack(X).astype("f4"); np.savez(W / "fphr.npz", X=X, names=np.array(nm)); print(X.shape)
