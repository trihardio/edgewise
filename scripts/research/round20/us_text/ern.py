"""Earnings releases as events (8-K item 2.02 with its press release). Decision at the close of the first session after the release, fill at the next open.
-> data/ern.parquet: one row per release of a $300m+ stock with the reaction, timing, other items, phrases and price state, returns from the fill."""
from items import *
import glob
PH = ["guideup", "guideup2", "guidecut", "record", "specdiv", "initdiv", "dutch", "subpoena", "stratalt", "cooper", "forbear", "crl", "trialmiss", "trialhit", "cfoexit", "nbo", "shortrep"]
def table():
    k = pd.read_parquet(W / "k8.parquet"); k = k[k["items"].fillna("").str.contains("2.02", regex=False) & (k.fd >= "2010-06-01") & ~k.am.fillna(False).astype(bool)]
    h = pd.to_datetime(k.et); k["hr"] = h.dt.hour + h.dt.minute / 60; k["dow"] = h.dt.dayofweek; k = k.sort_values(["j", "k"]).drop_duplicates(["j", "k"]); k["since"] = k.groupby("j").k.diff(); k = k[~(k.since < 20)].copy(); k["dsince"] = k.since - k.groupby("j").since.shift(1); k["yoy"] = k.k - k.groupby("j").k.shift(4) - 252
    for i in ("1.01", "2.05", "2.06", "4.02", "5.02", "7.01", "8.01", "3.02", "1.02"): k["i" + i] = k["items"].str.contains(i, regex=False).astype("f4")
    a = k.an.str.replace("-", "")
    for p in PH: f = duckdb.sql(f"select distinct an from '{W}/fts/{p}_*.parquet'").df(); k["p_" + p] = a.isin(set(f.an.str.replace("-", ""))).astype("f4")
    # reports filed the same or the next session, and what changed in them
    d = pd.read_parquet(W / "docs.parquet", columns=["j", "k", "f", "db", "dn", "late"]).drop_duplicates(["j", "k"]); d["kk"] = d.k; k = k.rename(columns={"k": "k0"}); k["k"] = k.k0 + 1
    k = pd.merge_asof(k.astype({"k0": "i8"}).sort_values("k0"), d.rename(columns={"k": "kd"}).astype({"kd": "i8"}).sort_values("kd").drop(columns="kk"), left_on="k0", right_on="kd", by="j", tolerance=1)
    return k
if __name__ == "__main__":
    k = table(); keep = [c for c in k.columns if c not in ("an", "am", "et", "fd", "items", "f")]; e = features(k[keep], hs=(1, 5, 21, 42, 63)); e = e[(e.mc >= 3e8) & (e.p >= 3) & ~(e.dv20 < 2e6)].reset_index(drop=True)
    r1 = np.full(len(e), np.nan, "f4"); v = np.full(len(e), np.nan, "f4")
    for j, q in e.groupby("j").groups.items():
        c = np.array(CL[:, j], "f8"); t = e.k0.values[q]; r1[q] = c[t + 1] - c[t]; d = np.array(DV[:, j]); v[q] = d[t] / np.maximum(e.dv20.values[q], 1)
    e["re"] = r1 - (CI[e.k0 + 1] - CI[e.k0]); e["rz"] = e.re / e.sd60; e["rv"] = np.log(v.clip(.05, 100)); e.to_parquet(W / "ern.parquet"); print(len(e), e.y.value_counts().sort_index().to_dict())
    print({p: int(e["p_" + p].sum()) for p in PH})
    for lab, m in (("all", e.p > 0), ("up 8+", e.re > .08), ("up 8+ guide", (e.re > .08) & (e.p_guideup + e.p_guideup2 > 0)), ("up 8+ record", (e.re > .08) & (e.p_record > 0)), ("up 3-8 guide", e.re.between(.03, .08) & (e.p_guideup + e.p_guideup2 > 0)), ("down 8+", e.re < -.08), ("down 8+ cut", (e.re < -.08) & (e.p_guidecut > 0)), ("down 8+ no guide", (e.re < -.08) & (e.p_guideup + e.p_guideup2 == 0)), ("5.02 same", e["i5.02"] > 0), ("2.05/2.06", e["i2.05"] + e["i2.06"] > 0), ("late vs last", e.dsince > 8), ("Friday late", (e.dow == 4) & (e.hr >= 16)), ("10-Q same day", e.kd.notna())):
        print(f"{lab:16s} n {m.sum():6d}", " ".join("%d: %.2f(%.1f)" % (h, 100 * (u := tstat(e[f"x{h}"][m], e.k[m]))[0], u[1]) for h in (5, 21, 63)), "| 63d", " ".join("%.1f" % (100 * e.x63[m & e.y.between(a, b)].clip(-1, 3).mean()) for a, b in ((2010, 2014), (2015, 2019), (2020, 2026))), flush=True)
