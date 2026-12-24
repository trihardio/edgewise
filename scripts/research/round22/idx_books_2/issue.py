"""New data: share counts, warrants and company debt from the KSEI month-end files (2010 on; KSEI prices every bond at 1, so there is no credit signal). Facts first: what do they say about the stock's next 20 and 60 sessions? Known 5 sessions after the month end (the zip stamps say 3 days in the middle)."""
from eng import *
import zipfile, warnings; warnings.filterwarnings("ignore")
s = D("new"); pool = np.array(s.g("pool")); smp = np.array(s.a["smp"]); pos = {n: j for j, n in enumerate(s.names)}; T, N = s.T, s.N
O = np.asarray(s.a["O"], "float64"); O = pd.DataFrame(np.where(s.a["tr"] & (O > 0), O, np.nan)).ffill().to_numpy(); adj = pd.DataFrame(np.asarray(s.a["adj"])).ffill().to_numpy(); Rq = pd.DataFrame(np.asarray(s.g("R"))).ffill().to_numpy()
sh = pd.read_parquet(ME / "data/ksei_sh.parquet"); fl = np.sort(sh["asof"].unique()); last = [min(max(int(s.days.searchsorted(pd.Timestamp(x), side="right")) - 1, 0), T - 1) for x in fl]; row = [min(k + 5, T - 1) for k in last]      # decision close, 5 sessions after the month end
def grid(df, col): df = df[df.Code.isin(pos)]; m = np.full((len(fl), N), np.nan); m[np.searchsorted(fl, df["asof"].values), df.Code.map(pos).to_numpy(int)] = df[col].to_numpy(float); return m
def back(m, n):                                                     # the file about n days earlier
    o = np.full_like(m, np.nan)
    for i, x in enumerate(fl):
        k = np.searchsorted(fl, x - np.timedelta64(n, "D"), side="right") - 1
        if k >= 0 and (x - fl[k]) / np.timedelta64(1, "D") < n + 70: o[i] = m[k]
    return o
S = grid(sh.drop_duplicates(["Code", "asof"], keep="last"), "num"); S[S <= 0] = np.nan; base = pd.DataFrame(S).ffill(limit=2).to_numpy(); A = adj[last]; cap = base * Rq[last]
iss = {n: np.log(base * A / (back(base, n) * back(A, n))) for n in (90, 365)}          # shares grown beyond splits; adj also holds dividends, so small moves mean nothing
for n in iss: iss[n][abs(iss[n]) > 3] = np.nan
wr = pd.read_parquet(ME / "data/ksei_warr.parquet"); wr = wr[wr.type == "WARRANT"]; wr["Code"] = wr.Code.str[:4]; WR = grid(wr.groupby(["Code", "asof"], as_index=False).num.sum(), "num") / base
b = pd.read_parquet(ME / "data/ksei_debt.parquet"); b = b[(b.num > 0) & (b.price == 1)].copy(); b["first"] = b.groupby("Code")["asof"].transform("min"); b["nw"] = b.num.where((b["asof"] - b["first"]).dt.days < 95, 0); b["Code"] = b.Code.str[:4]; g = b.groupby(["Code", "asof"], as_index=False)[["num", "nw", "retail"]].sum()
DB = grid(g, "num"); DV = np.nan_to_num(DB) / cap; NW = np.nan_to_num(grid(g, "nw")) / cap; DD = (np.nan_to_num(DB) - np.nan_to_num(back(DB, 365))) / cap; RT = grid(g, "retail") / DB
def fwd(h): return np.stack([np.where(pool[t], O[t + 1 + h] / O[t + 1] - 1, np.nan) if t + 1 + h < T else np.full(N, np.nan) for t in row])
FW = {h: np.clip(fwd(h), -.7, 1.5) for h in (20, 60)}; SM = np.stack([smp[t] for t in row])
def cell(m, h, strong):
    f = np.where(np.isfinite(FW[h]) & ((SM > .8) if strong else True), FW[h], np.nan); a = np.nanmean(np.where(m, f, np.nan), 1); c = np.nanmean(np.where(~m, f, np.nan), 1); x = pd.Series(a - c, pd.DatetimeIndex(fl)).dropna(); k_ = h / 20
    return f"n/month {(m & np.isfinite(f)).sum(1).mean():.0f} gap {100 * x.mean():+.1f}% t {x.mean() / x.std() * (len(x) / k_) ** .5:+.1f} | " + " ".join(f"{k} {100 * v.mean():+.1f}({v.mean() / v.std() * (len(v) / k_) ** .5:+.1f})" for k, v in {"11-16": x["2011":"2016"], "17-20": x["2017":"2020"], "21-26": x["2021":"2026"]}.items() if len(v) > 5)
FL = {"shares up over 5% in a year": iss[365] > .05, "up over 20%": iss[365] > .2, "up over 5% in 3 months": iss[90] > .05, "listed warrant": WR > 0, "warrants over 10% of shares": WR > .1, "has debt papers": np.isfinite(DB), "debt over 20% of value": DV > .2, "new debt in 3 months": NW > 0, "new debt over 5% of value": NW > .05, "debt up over 5% of value in a year": DD > .05, "debt down over 5% of value in a year": DD < -.05, "individuals hold over 20% of debt": RT > .2}
if __name__ == "__main__":
    n = 0; print("files", len(fl), "stocks with a share count a file", int(np.isfinite(base).sum(1).mean()))
    for nm, m in FL.items():
        for h in (20, 60):
            for q in (False, True): print(f"{nm:36s} {h}d {'strong' if q else 'all   '} {cell(m, h, q)}", flush=True); n += 1
    trials("issue", n, "share issuance, warrants and company debt as facts")
    np.savez_compressed(ME / "data/issue.npz", row=row, iss90=iss[90], iss365=iss[365], warr=WR, dv=DV, dd=DD, nw=NW)
