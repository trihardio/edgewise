"""Explain the gap to the lab: my book code on the lab's score, then the lab's pieces swapped in one at a time. Also checks the lab's score for future data."""
from book import *
U = R / "round20/us_arb/data"; o = inputs(); p = np.load(U / "cef_panel.npz"); ix = o["r"].index
assert (pd.DatetimeIndex(p["days"]) == ix).all() and list(p["syms"]) == list(o["r"].columns)
print("panel differs from mine: returns", float(np.nanmax(np.abs(p["R"] - np.nan_to_num(o["r"].to_numpy())))), "cost", float(np.nanmax(np.abs(p["C"] - o["cost"].to_numpy()))), "elig", int((p["elig"] != o["elig"].to_numpy()).sum()))
sys.argv = ["x"]; sys.path.insert(0, str(R / "round20/us_arb")); import tilt as T
fam = pd.read_pickle(U / "famq_c1_d1.pkl"); lab = fam[("ens", 10, .01, "mean", "0", .20)]
S0 = pd.DataFrame(T.ens - np.nan_to_num(T.Bf - 1) * (T.gm.to_numpy()[:, None] * .01), ix, o["r"].columns).where(o["elig"])
def run(n, S, z=None):
    b, hc, *_ = slots(S, o["r"], o["cost"]); s = money(b, hc, o["bill"], size(b))[0]; a = s["2006":]; print(f"{n:42}", {k: float(v) for k, v in stats(a).items()}, "corr with lab", round(float(a.corr(lab["2006":])), 3), flush=True); return s
print("lab's own column", {k: float(v) for k, v in stats(lab["2006":]).items()})
run("my book, lab's score", S0); mine = score(o, zmode="past"); run("my book, my score", mine)
B = pd.DataFrame(T.Bf, ix, o["r"].columns); run("my forecast mix, lab's beta and warnings", score(o, 0, zmode="past") - (B.fillna(1) - 1).mul(T.gm.to_numpy(), axis=0) * .01)
run("lab's forecast mix, no tilt", pd.DataFrame(T.ens, ix, o["r"].columns).where(o["elig"])); run("my forecast mix, no tilt", score(o, 0, zmode="past"))
# future data: rebuild the lab's beta and warnings on data cut at a date; the last row must not change
for cut in ("2008-10-15", "2020-03-20", "2026-12-15"):
    k = ix.searchsorted(pd.Timestamp(cut)); a = T.avg.copy(); a.iloc[k + 1:] = 9e9; r = pd.DataFrame(T.R, ix); r.iloc[k + 1:] = 9e9
    av = T.lvl(a); g = T.lag(av < av.rolling(50).mean()).iloc[k]; assert g == T.G["avg50"].iloc[k]
    a3 = a.rolling(3).sum(); r3 = r.rolling(3).sum(); w = slice(k - 252, k); b = (np.cov(r3.iloc[k - 250:k].T, a3.iloc[k - 250:k])[-1, :-1] / a3.iloc[k - 250:k].var() * .7 + .3).clip(0, 2.5); d = np.abs(b - T.Bf[k]); print("beta recomputed from past only,", cut, "max gap", float(np.nanmax(d)))
