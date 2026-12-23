"""Gas and the change in the GFS temperature forecast. Forecast vector of issue day I (UTC) is known by 05:00 UTC on I+1, hours before the US session of I+1."""
import json, numpy as np, pandas as pd, base as B, net
o = {}
for c in ("chicago", "newyork"):
    x = []
    for y in range(2021, 2027):
        j = json.loads((net.RAW / f"prev/gas_{c}_{y}.json").read_text())["hourly"]; d = pd.DataFrame(j); d.index = pd.to_datetime(d.pop("time")); d.columns = [int(k[-1]) for k in d]; q = d.resample("D"); x.append((q.max() + q.min()).where(q.count() >= 20) / 2 * 1.8 + 32)
    o[c] = pd.concat(x)
T = .5 * o["chicago"] + .5 * o["newyork"]; hdd = (65 - T).clip(lower=0) + .5 * (T - 65).clip(lower=0)      # heating plus half the cooling
I = pd.date_range(T.index[0], T.index[-1]); F = pd.DataFrame({L: hdd[L].reindex(I + pd.Timedelta(days=L)).to_numpy() for L in range(1, 8)}, I)         # F[I, L]: demand on day I+L as forecast on day I
rev = pd.DataFrame({L: F[L] - F[L + 1].shift(1) for L in range(1, 7)})                                                    # same target day, one issue day later
print("days", len(I), "missing", int(F.isna().any(axis=1).sum()), "revision sd by lead", rev.std().round(2).to_dict()); print("does a revision carry on? corr of rev(I,L) with rev(I+1,L-1):", {L: round(rev[L].corr(rev[L - 1].shift(-1)), 2) for L in range(2, 7)})
S = {"rev 1-6": rev.sum(axis=1, min_count=6), "rev 4-6": rev[[4, 5, 6]].sum(axis=1, min_count=3), "rev 1-3": rev[[1, 2, 3]].sum(axis=1, min_count=3)}; tot = F.sum(axis=1, min_count=7); S["window 1-7 change 1d"] = tot.diff(); S["window change 3d"] = tot.diff(3); S["window change 7d"] = tot.diff(7)
S["rev 1-6, 3 days"] = S["rev 1-6"].rolling(3).sum(); S["rev 1-6, 5 days"] = S["rev 1-6"].rolling(5).sum()
b = B.book(["GAS_US"], "2020"); days = b.z.index; ret = (b.p["chg"] / b.p["px"].shift())["GAS_US"]
def al(s): return s.groupby(days[np.minimum(days.searchsorted(s.index), len(days) - 1)]).sum() if False else s.reindex(days)
rows = []
for k, s in S.items():
    if "rev" in k and "days" not in k:       # weekends: add Saturday and Sunday revisions to Monday's
        s = s.copy(); s.index = [d if d.dayofweek < 5 else d + pd.Timedelta(days=7 - d.dayofweek) for d in s.index]; s = s.groupby(level=0).sum()
        # Friday issue known Saturday; Sat+Sun issues folded into Monday's, so Monday close is filled on Tuesday: conservative
    x = s.reindex(days); z = (x / x.abs().rolling(250, min_periods=60).mean()).clip(-2.5, 2.5); f = z.to_frame("GAS_US"); y = B.single(b, f)["GAS_US"]["2021-06":]; g = B.single(b, f, gross=True)["GAS_US"]["2021-06":]; w = y.index.month.isin([11, 12, 1, 2, 3])
    c = [round(x.corr(ret.shift(-h)), 3) for h in (-1, 0, 1, 2, 3)]; rows.append((k, *c, B.sr(g), B.sr(y), B.sr(y[w]), B.sr(y[:"2023"]), B.sr(y["2024":]))); B.log("gas_gfs", k, y)
print(pd.DataFrame(rows, columns=["signal", "c(t-1)", "c(t)", "c(t+1)", "c(t+2)", "c(t+3)", "gross", "net", "winter", "21-23", "24-26"]).round(2).to_string(index=False)); pd.DataFrame(S).to_parquet(net.D / "gfs_rev.parquet")
