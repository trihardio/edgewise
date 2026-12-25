from sim import *
h = pd.concat([pd.read_parquet(LAB / f"data/hits_{x}.parquet") for x in ("ORIG", "ORIGm")], ignore_index=True).dropna(subset=["an"]); print("hits", len(h), h.form.value_counts().to_dict(), "both", (h.b == "both").sum())
w = pd.concat([pd.read_parquet(p, columns=["an"]) for p in sorted((LAB / "data/fts").glob("appr2_*.parquet"))]); h["word"] = h.an.isin(set(w.an)); K = pd.read_parquet(U / "k8.parquet", columns=["an", "j", "am", "et", "items"]).rename(columns={"items": "it"}); jx = {str(c): i for i, c in enumerate(ciks)}
h["j"] = h.cik.map(jx); print("hit ciks not in panel", h[h.form == "8-K"].j.isna().mean()); h = h.dropna(subset=["j"]); h["j"] = h.j.astype(int)
h = h.merge(K, on=["an", "j"], how="inner"); h = h[~h.am & ~h["it"].fillna("").str.contains("2.02", regex=False)]; h["k"] = clock(h.et); print("8-K hits with a clock", len(h))
lag = (h.et - h.d).dt.total_seconds() / 86400; print("days from approval to acceptance", lag.describe().round(2).to_dict()); print("clock of day", pd.cut(h.et.dt.hour * 60 + h.et.dt.minute, [0, 565, 960, 1440]).value_counts().to_dict())
def mk(h):
    e = h.sort_values("et").drop_duplicates(["b", "d", "j"]).drop_duplicates(["j", "k"]).sort_values(["j", "k"]); p = e.groupby("j").k.shift(1); e = e[~(e.k - p <= 5)].reset_index(drop=True); return facts(e[["j", "k", "et", "b", "d", "word"]])
A_ = pd.read_parquet(ME / "data/trA.parquet"); A_["part"] = "A"
for nm, q in (("as described", h), ("with approval wording", h[h.word]), ):
    e = mk(q); e = e[(e.p0 >= 1) & e.mc.between(2e7, 2e9) & e.oc.notna()].copy(); e["size"] = .05; print(nm, len(e), e.j.nunique(), "fee>50%", (e.fee > .5).sum()); f = e[~(e.fee > .5)].copy(); f["part"] = "B"
    show("B " + nm, run(f)); show("  2x", run(f, mult=2, feemult=2)); c = pd.concat([A_.drop(columns=["ret", "short", "out"]), f]); C = run(c); show("A+B " + nm, C); show("  2x", run(c, mult=2, feemult=2)); show("  first close", run(c, entry="close")); show("  entry 1% worse", run(c, slip=.01)); C[1].to_parquet(ME / f"data/tr_{'w' if 'word' in nm else 'd'}.parquet"); np.savez(ME / f"data/r_{'w' if 'word' in nm else 'd'}.npz", r=C[0], t0=C[2], g=C[3])
