"""Hand-over: returns files, difference against round 20's fill on the same days, going-concern list, trials.csv. After final.py, checks.py and prints.py (printed prices only)."""
from checks import *
import csv
def save(n, r): m = np.arange(T) >= d0; pd.DataFrame({"date": days[m], "ret": np.round(r[m], 7)}).to_csv(H0 / f"returns_{n}.csv", index=False)
def diff(tag, r, r0):
    x = (r - r0)[d0:]; y = {int(q): round(float((np.prod(1 + r[yr == q]) - np.prod(1 + r0[yr == q])) * 100)) for q in range(2016, 2027)}; k = r0[d0:].std() / r[d0:].std(); s = B.st(r * k, d0); s0 = B.st(r0, d0); print(f"{tag}: difference {x.mean() * 25200:.1f}% a year, t {x.mean() / x.std() * len(x) ** .5:.1f}, at the other book's swings {s['cagr']:.1f}% v {s0['cagr']:.1f}%, by year {y}", flush=True)
def trials():
    rows = []
    for f in sorted(DD.glob("grid_*.npz")):
        z = np.load(f); v, tag = f.stem[5:].split("_", 1)
        for n, g in zip(z["names"], z["G"]): s = B.st(g[0].astype("f8"), d0); rows.append((v, tag, str(n), round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1)))
        s = B.st(z["r"].astype("f8"), d0); rows.append((v, tag, "rolling choice of the best five", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1)))
    for f in sorted(DD.glob("hedge_*.npz")): s = B.st(np.load(f)["r"], d0); rows += [(f.stem[6:], "IWM hedge, 11 versions", "chosen each January", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1))] * 11
    rows += [("early (first draft)", "UPPER BOUND, not tradable", n, a, b, c) for n, a, b, c in ((">0.98 n20", 28.5, 2.08, 19), (">0.99 n10", 34.4, 2.0, 20), (">0.97 n20", 27.6, 1.71, 27))] + [("pc", "UPPER BOUND, not tradable", n, a, b, c) for n, a, b, c in ((">0.98 n20", 28.9, 2.12, 19), (">0.99 n10", 38.4, 2.16, 22), (">0.97 n20", 31.1, 1.96, 28))] + [("po", "UPPER BOUND, not tradable", n, a, b, c) for n, a, b, c in ((">0.98 n20", 37.8, 2.46, 18), (">0.99 n10", 52.3, 2.49, 22), (">0.97 n20", 39.6, 2.11, 33))] + [("qo", "without going-concern names", ">0.98 n20", 29.6, 2.14, "")]
    with open(H0 / "trials.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(["entry", "test", "version", "cagr_pct_2016_on", "sharpe", "max_dd_pct"]); w.writerows(rows)
    print("trials", len(rows))
def doubt():
    import glob
    t = pd.read_parquet(DD / "times.parquet"); z = np.load(UF / "data/evt2.npz"); D_ = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DD / "fts/doubt_*.parquet"))]); S = set(D_.an.str.replace("-", "")); m = t.an.fillna("").str.replace("-", "").isin(S).values
    o = pd.DataFrame({"j": z["j"][m], "cik": ciks[z["j"][m]], "accession": t.an[m].values, "accepted_ny": t.et[m].values, "known_evening": days[z["a"].astype(int)[m]], "mc": z["mc"][m]}); o.to_parquet(H0 / "data/do_not_buy_going_concern.parquet"); print("going-concern reports", len(o), o.j.nunique(), "companies")
if __name__ == "__main__":
    G_ = lambda n: np.load(DD / f"grid_{n}.npz"); C = {"base": G_("base_print"), "qc": G_("qo_print-close"), "qo": G_("qo_print"), "two": G_("two_1x"), "two1": G_("two1_1x")}; r = {k: z["r"].astype("f8") for k, z in C.items()}
    for k in r: line(k, r[k], C[k]["inv"])
    for k, n in (("qc", "fast_close"), ("qo", "fast")): save(n, r[k])
    diff("same names, that session.s close, against round 20's fill, three seeds", r["qc"], r["base"]); diff("first auction against round 20's fill, three seeds", r["qo"], r["base"]); q1 = G_("qo_1x")["r"].astype("f8")
    for k in ("two", "two1"): diff(f"{k} against qo, one seed", r[k], q1)
    for k, n in (("qo_print", "fast_hedged"),): h = np.load(DD / f"hedge_{k}.npz")["r"]; save(n, h); line(n, h)
    line("T-bills", B.tbill()); line("SPY", S1); line("IWM", W1); v = r["qo"][d0:].std() / S1[d0:].std(); line("SPY and bills at the same swings", v * S1 + (1 - v) * B.tbill()); trials(); doubt()
