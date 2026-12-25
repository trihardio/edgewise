"""Trial failures, all phrases: old set, new sets, overlap, first mentions, controls, then books."""
from book import *
K8 = pd.read_parquet(UT / "k8.parquet", columns=["an", "j", "k", "items", "et"])
def hits(ns):
    o = []
    for n in ns.split("+"):
        fs = sorted((W / "fts").glob(f"{n}_20*.parquet")) or sorted((UT / "fts").glob(f"{n}_20*.parquet")); q = pd.concat([pd.read_parquet(x) for x in fs]); q["src"] = n; o.append(q)
    q = pd.concat(o); q["press"] = q.ftype.fillna("").str.startswith("EX-99"); s = q.groupby("an").agg(src=("src", lambda x: "+".join(sorted(set(x)))), press=("press", "max")).reset_index(); q = first8k(s, K8); q = q[DRUG[q.j.values]]; q["er"] = q["items"].fillna("").str.contains("2.02", regex=False); return q.sort_values(["j", "k", "et"]).drop_duplicates(["j", "k"])
def ev(ns, gap=63):
    f = W / f"e_{ns}.parquet"; q = hits(ns); q["since"] = q.k - q.groupby("j").k.shift(1); e = study(q[["j", "k", "sess", "since", "m", "an", "et", "er", "src", "press"]]); e.to_parquet(f); return e
U_ = lambda e: e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9)]
if __name__ == "__main__":
    hs = (1, 5, 10, 21, 42, 63)
    for ns in ("trialmiss", "fail1", "fail2", "stop1", "futil", "crl2", "hold2"):
        try: e = U_(ev(ns))
        except Exception as x: print(ns, "no", x); continue
        f = e[~(e.since <= 63)]; line(f[~f.er], ns + " first63, not results", hs); line(f[f.er], ns + " first63, with results", hs)
        g = f[~f.er]; line(g[g.gap < -.2], "   gap<-20%", hs); line(g[(g.gap >= -.2) & (g.gap < 0)], "   gap -20..0", hs); line(g[g.gap >= 0], "   gap>=0", hs)
