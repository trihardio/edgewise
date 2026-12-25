"""Events of small drug companies on the survivor-free US panel (round 19), with the empty days of dead companies filled (round 22, review_us_dead) and the takeovers it books as a loss repaired (round 22, nasdaq_small).
Session k = first session whose opening comes after the SEC accepted the filing. Two fills: "open" = the opening of k (dead names without an opening: first printed close within 3 sessions);
"same" = for a filing accepted between 9:30 and 15:30, the close of that same day, otherwise the opening of k."""
import sys, json, warnings; from pathlib import Path
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; sys.path.insert(0, str(RS / "round22/nasdaq_small")); warnings.simplefilter("ignore")
from lib22 import *
from lib22 import W as W22; ME = Path(__file__).resolve().parent
W = ME / "data"; W8 = RS / "round22/review_us_dead/data"; q2 = np.load(W8 / "p2.npz"); ps = np.full(N, -1); ps[q2["js"]] = np.arange(len(q2["js"])); LS = LAST.copy(); LS[q2["js"]] = q2["last"]
A1 = {"R": R, "P": P, "O": O, "DV": DV, "MC": MC}; A2 = {k: np.load(W8 / f"p2_{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC", "HS")}; H1 = np.load(W22 / "HS.npy", mmap_mode="r"); HSM = np.load(W22 / "hsmed.npy"); EOK = np.load(W22 / "end_ok.npy"); FEE = np.load(UT / "fee3.npy", mmap_mode="r"); DV2 = MC, DV20
def col(k, j):
    if k == "HS": return np.array(A2["HS"][:, ps[j]] if SRC[j] == 0 else H1[:, j], "f8")
    return np.array(A2[k][:, ps[j]] if SRC[j] == 0 else A1[k][:, j], "f8")
def xbi():
    x = json.load(open(RS / "round22/wildcard/data/yh_XBI.json"))["chart"]["result"][0]; q = x["indicators"]["quote"][0]; d = (pd.to_datetime(x["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None)).values.astype("datetime64[D]")
    ac = x["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"]); s = pd.DataFrame({"a": ac, "o": q["open"], "c": q["close"]}, index=d, dtype=float); s = s[~s.index.duplicated()].reindex(days); return s.a.pct_change(fill_method=None).fillna(0).values, (s.o / s.c).fillna(1).values
XR, XO = xbi(); LX = np.r_[0, np.cumsum(np.log1p(XR))]; LI = np.r_[0, np.cumsum(np.log1p(B["IWM"]))]
SICS = None
def sic():
    f = W / "sic.parquet"
    if not f.exists(): duckdb.sql(f"select cik, max(sic) sic from '{F19}/idx.parquet' where sic<>'' group by 1").df().to_parquet(f)
    s = pd.read_parquet(f); return s.set_index("cik").sic.reindex(ciks).fillna("").values
SIC = sic(); DRUG = np.isin(SIC, ["2833", "2834", "2835", "2836", "8731"])
def study(e, hs=(1, 3, 5, 10, 21, 42, 63), same=False):
    """e: j, k [, sess: session index of a filing accepted 9:30-15:30, else -1]. Adds facts of the evening before k and net-free returns r{h} (raw), x{h} (over XBI), i{h} (over IWM); last close of the hold is k+h-1"""
    e = e[(e.k > 130) & (e.k < T) & (e.j >= 0)]; e = e[e.k.values <= LS[e.j.values]].sort_values(["j", "k"]).reset_index(drop=True); out = {}
    def put(c, i, v): out.setdefault(c, np.full(len(e), np.nan))[i] = v
    for j, g in e.groupby("j"):
        r = col("R", j); p = col("P", j); o = col("O", j); mc = pd.Series(col("MC", j)).ffill(limit=10).values; dv = col("DV", j); h_ = pd.Series(col("HS", j)).ffill(limit=60).values; L = LS[j]; fee = np.array(FEE[:, j], "f8")
        r = np.nan_to_num(r); r[L + 1:] = 0
        if SRC[j] == 0: r[np.abs(r) > 5] = 0
        if END[j] == 2 and L < T - 1 and not EOK[j]: r[L + 1] = -.5
        c = np.r_[0, np.cumsum(np.log1p(np.maximum(r, -.99)))]; pf = pd.Series(p).ffill(limit=10).values
        for i, k, s in zip(g.index, g.k.values, g.sess.values if "sess" in g else np.full(len(g), -1)):
            z = k - 1; put("p", i, pf[z]); put("mc", i, mc[z]); d = dv[max(0, z - 20):z + 1]; d = d[np.isfinite(d)]; put("dv", i, np.median(d) if len(d) > 4 else np.nan); q = r[z - 60:z]; q = q[q != 0]; put("sd", i, q.std() if len(q) > 20 else np.nan); put("fee", i, fee[z]); put("hs0", i, h_[z])
            put("m5", i, c[z + 1] - c[z - 4]); put("m21", i, c[z + 1] - c[z - 20]); put("m126", i, c[z + 1] - c[z - 125]); 
            if same and s >= 0 and np.isfinite(p[s]): a, c0, b0, w0 = s, c[s + 1], LX[s + 1], LI[s + 1]; op = 0; put("gap", i, c[s + 1] - c[s])
            elif np.isfinite(o[k]) and .2 < o[k] < 5: a, c0 = k, c[k + 1] + np.log(o[k]); op = 1; b0 = LX[k + 1] + np.log(XO[k]); w0 = LI[k + 1]; put("gap", i, c0 - c[k]); w0 = LI[k + 1] if not np.isfinite(XO[k]) else LI[k]   # IWM opening is close to its close of the day before
            else:
                u = np.flatnonzero(np.isfinite(p[k:min(k + 4, L + 1)]))
                if not len(u): continue
                a = k + u[0]; c0 = c[a + 1]; b0 = LX[a + 1]; w0 = LI[a + 1]; op = 0; put("gap", i, c0 - c[k])
            put("ent", i, a); put("op", i, op); put("d1", i, c[k + 1] - c[k])
            for h in hs:
                x = a + h + (1 - op)
                if x > T: continue
                xe = min(x, L + 2) if END[j] else x; rr = np.expm1(c[x] - c0); put(f"r{h}", i, rr); put(f"x{h}", i, rr - np.expm1(LX[xe] - b0)); put(f"i{h}", i, rr - np.expm1(LI[xe] - w0))
    for k_, v in out.items(): e[k_] = v
    e = e[np.isfinite(e.get("ent", np.nan))].reset_index(drop=True); g = np.clip(((np.log10(np.maximum(e.mc.fillna(1e8), 1e6)) - 7) * 4), 0, 14).astype(int); m = HSM[e.k.values - 1, g]; e["hs"] = np.where(np.isfinite(e.hs0), np.maximum(e.hs0, m), 1.5 * m); e["y"] = yr[e.k]; e["dead"] = END[e.j.values] > 0; return e
def line(e, nm, hs=(1, 3, 5, 10, 21, 42, 63), a="x"):
    """mean over XBI in %, t by entry month, median"""
    if len(e) < 8: print(nm, "n", len(e)); return
    s = f"{nm[:34]:34s} n{len(e):5d} co{e.j.nunique():4d} gap{100 * e.gap.median():+5.1f} |"
    for h in hs:
        v = e[f"{a}{h}"]; mu, t, _ = cm(v, e.k) if len(e) >= 30 else (v.mean(), v.mean() / v.std() * v.count() ** .5, 0); s += f" {h}:{100 * mu:+.1f}({t:+.1f}) md{100 * v.median():+.1f}"
    print(s, flush=True)
def first8k(q, k8=None):
    """hits (an) joined with the acceptance clock of k8.parquet: j, k, et, items, and sess = same-day session when accepted 9:30 to 15:30"""
    K8 = pd.read_parquet(UT / "k8.parquet", columns=["an", "j", "k", "items", "et"]) if k8 is None else k8; q = q.merge(K8, on="an", suffixes=("_", "")); m = q.et.dt.hour * 60 + q.et.dt.minute; d = np.searchsorted(days, q.et.values.astype("datetime64[D]")); tr = (d < T) & (days[np.minimum(d, T - 1)] == q.et.values.astype("datetime64[D]")); q["sess"] = np.where(tr & (m >= 570) & (m < 930), d, -1); q["m"] = m; return q
