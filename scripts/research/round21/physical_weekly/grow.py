"""Chicks and eggs (weekly hatchery report, as printed) and crop progress and condition (Monday report, as printed)."""
from others import *
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
def hatch():
    out = {"eggs": [], "chicks": []}
    for f in sorted((D / "raw/broiler").glob("*.txt")):
        t = f.read_text(errors="ignore"); rel = pd.Timestamp(f.stem); sat = rel - pd.Timedelta(days=(rel.dayofweek - 5) % 7)
        for k, pat in (("eggs", r"eggs set"), ("chicks", r"chicks placed")):
            best = None
            for m in re.finditer(pat, t, re.I):                                        # the table after the title: the total is its largest row
                seg = t[m.end():m.end() + 6500]; seg = seg[:re.search(r"chicks placed|cumulative placements", seg, re.I).start()] if k == "eggs" and re.search(r"broiler[- ]?(type )?chicks placed", seg, re.I) else seg
                rows = [[float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", ln.split(":", 1)[1])] for ln in seg.splitlines() if ln.count(":") >= 1 and len(re.findall(r"\d{1,3},\d{3}|\b\d{4,6}\b", ln.split(":", 1)[1])) >= 6]
                rows = [r for r in rows if len(r) == 6 and min(r) > 500]
                if len(rows) > 5: best = max(rows, key=lambda r: r[0]); break
            if best: out[k].append(pd.Series(best, pd.date_range(end=sat, periods=6, freq="7D")))
    R = {}
    for k, L in out.items():                                                            # link on the overlap, so a wider list of States is not growth
        z = np.log(L[0]); off = 0.
        for s in L[1:]:
            s = np.log(s); ov = s.index.intersection(z.index)
            off = (z[ov] - s[ov]).mean() if len(ov) else off; s = s + off
            z = pd.concat([z, s[~s.index.isin(z.index)]])
        z = z.sort_index(); z = z[~z.index.duplicated()].reindex(pd.date_range(z.index[0], z.index[-1], freq="7D")); R[k] = z; print(k, len(L), str(z.index[0])[:10], str(z.index[-1])[:10], "missing", int(z.isna().sum()), "yoy", (z.diff(52).rolling(4).mean().iloc[60::104] * 100).round(1).tolist())
    pd.DataFrame(R).to_parquet(D / "hatch.parquet"); MT = ["TSN", "PPC"]; ALL = ["TSN", "PPC", "HRL", "SEB"]
    for k, z in R.items():
        g = z.rolling(4, min_periods=3).mean().diff(52); a = g - g.rolling(156, min_periods=80).mean()
        for nm, s in (("growth", g), ("growth against 3 years", a), ("growth 13w change", g.diff(13))):
            st("hatchery", f"{k} {nm}, chicken shares fall", s, 5, ["PPC", "TSN"], -1); st("hatchery", f"{k} {nm}, PPC falls", s, 5, ["PPC"], -1)
            fu("hatchery", f"{k} {nm}, meal and corn", s, 5, {"SOYMEAL": 1, "CORN": 1}); fu("hatchery", f"{k} {nm}, hogs and cattle fall", s, 5, {"LEANHOG": -1, "LIVECOW": -1})
CR = {"CORN": "corn", "SOYBEAN": "soybeans?", "WHEAT": "winter wheat", "COTTON2": "cotton"}
def prog():
    rows = []; pr = []
    for f in sorted((D / "raw/prog").glob("*.txt")):
        t = f.read_text(errors="ignore"); rel = pd.Timestamp(f.stem)
        for c, p in CR.items():
            for m in re.finditer(rf"^\W*{p}[:\s,-]*(?:crop )?condition", t, re.I | re.M):
                seg = t[m.end():m.end() + 5000]; q = None
                for ln in seg.splitlines()[2:]:
                    a = re.match(r"\s*(\d\d?[- ]?\s*Sts?|\d\d?[- ]States?|Sel(?:ected)? States?|Avg|Average)[\s.]*:(.*)", ln, re.I)
                    if a: q = [int(x) for x in re.findall(r"\d+", re.sub(r"(?<!\d)-(?!\d)", " 0 ", a[2]))]; break
                if q and len(q) >= 5 and 97 <= sum(q[:5]) <= 103: rows.append((rel, c, q[0] + q[1], q[3] + q[4], (np.array(q[:5]) @ [1, 2, 3, 4, 5]) / sum(q[:5]))); break
            for stage in ("planted", "harvested", "emerged"):
                m = re.search(rf"^\W*{p}[:\s,-]*(?:percent )?{stage}", t, re.I | re.M)
                if not m: continue
                for ln in t[m.end():m.end() + 5000].splitlines()[2:]:
                    a = re.match(r"\s*(\d\d?[- ]?\s*Sts?|\d\d?[- ]States?|Avg|Average)[\s.]*:(.*)", ln, re.I)
                    if a:
                        q = [int(x) for x in re.findall(r"\d+", re.sub(r"(?<!\d)-(?!\d)", " 0 ", a[2]))]
                        if len(q) == 4: pr.append((rel, c, stage, q[2] if "tate" in a[1] else q[0], q[1], q[3], 0))      # older tables print this week first
                        break
    c = pd.DataFrame(rows, columns=["d", "c", "bad", "good", "ix"]); p = pd.DataFrame(pr, columns=["d", "c", "stage", "a", "b", "avg", "x"]); c.to_parquet(D / "cond.parquet"); p.to_parquet(D / "stage.parquet")
    print("condition reports a year", c.groupby([c.d.dt.year // 4 * 4, "c"]).size().unstack().to_dict("index")); print("stage", p.groupby(["stage", "c"]).size().unstack().to_string()); G = {}
    for i, z in c.groupby("c"):
        z = z.set_index("d").sort_index(); z = z[~z.index.duplicated()]; s = z.ix; gap = s.index.to_series().diff().dt.days
        for n in (1, 4): G.setdefault(f"condition falls {n}w", {})[i] = -s.diff(n).where(gap.rolling(n).max() < 12)
        G.setdefault("poor condition against earlier years", {})[i] = -(s - s.groupby(s.index.isocalendar().week.to_numpy()).transform(lambda q: q.shift(1).expanding(3).mean()))
    for (i, sg), z in p[p.stage != "emerged"].groupby(["c", "stage"]):
        z = z.set_index("d").sort_index(); z = z[~z.index.duplicated()]; G.setdefault(f"{sg} later than average", {})[i] = (z.avg - z.a)
    def dly(s): s = s.dropna(); f = s.reindex(DAYS.union(s.index)).ffill(limit=8).reindex(DAYS); return (f / f.abs().rolling(750, min_periods=120).mean().shift(1)).clip(-2, 2)
    S = {}
    for k, v in G.items():
        f = pd.DataFrame({i: dly(s) for i, s in v.items()}); S[k] = f; test("crop progress", k + ", up", f); test("crop progress", k + ", down", -f)
    pd.to_pickle({k: v.astype("float32") for k, v in S.items()}, D / "prog.pkl")
if __name__ == "__main__":
    for fn in sys.argv[1:]: globals()[fn]()
