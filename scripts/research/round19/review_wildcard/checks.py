"""Exposure, concentration, bad prints, capacity, and the filter in the lab's dead-fund test."""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from final import *
W = H.parent / "wildcard" / "data"
if __name__ == "__main__":
    s = pd.read_csv(H / "returns_discount_snapback_corrected.csv", index_col=0, parse_dates=True).ret
    lab = pd.read_csv(H.parent / "wildcard/returns_discount_snapback.csv", index_col=0, parse_dates=True).ret
    etf = pd.DataFrame({k: pd.read_parquet(W / "us" / f"{k}.parquet").adj.pct_change(fill_method=None) for k in ("SPY", "TLT", "HYG", "LQD", "MUB")}).reindex(s.index)
    avg = r.where(elig.shift(2, fill_value=False)).mean(axis=1).reindex(s.index)
    print("corr mine/lab", round(s.corr(lab), 3)); show("SPY", etf.SPY.fillna(0)); show("average fund", avg.fillna(0))
    def alpha(x, F, a):
        D_ = pd.concat([x.rename("y"), F], axis=1)[a:].dropna(); wk = D_.resample("W").sum(); X = np.column_stack([np.ones(len(wk)), wk.iloc[:, 1:]])
        b, *_ = np.linalg.lstsq(X, wk.y, rcond=None); e = wk.y - X @ b; se = np.sqrt(e.var() * np.linalg.inv(X.T @ X)[0, 0]); return round(b[0] * 5200, 1), round(b[0] / se, 1), b[1:].round(2).tolist()
    for a in ("2006", "2016", "2023"):
        F = pd.concat([etf[["SPY", "TLT", "HYG"]] if a != "2006" else etf[["SPY", "TLT"]], avg.rename("avg")], axis=1)
        print("alpha %/yr, t, betas from", a, "mine", alpha(s, F, a), "lab", alpha(lab, F, a))
    x9 = s[s.index.year != 2009]; print("without 2009", stats(x9), "lab", stats(lab[lab.index.year != 2009]))
    b = P["mix"]; base = sim(b, r, cost, 10, 2); show("mix K10 lam2", base)
    lg = base.attrs["log"]; tk = pd.Series([j for _, _, j in lg]).value_counts(); print("swaps a year", round(len(lg) / 24), "funds used", len(tk), "top 10 share of entries", round(tk.iloc[:10].sum() / tk.sum(), 2))
    # profit by fund: slot returns approximated from the log
    pnl = {}; R = np.nan_to_num(r.to_numpy()); last = {}
    for t, k, j in lg + [(len(R) - 1, k, None) for k in range(10)]:
        if k in last: a0, h_ = last[k]; pnl[h_] = pnl.get(h_, 0) + R[a0 + 1:t + 1, h_].sum()
        last[k] = (t, j)
    pl = pd.Series(pnl).sort_values(ascending=False); print("top 10 funds' share of summed return", round(pl.iloc[:10].sum() / pl.sum(), 2)); drop = b.copy(); drop.iloc[:, pl.index[:10]] = np.nan; show("without those 10 funds", sim(drop, r, cost, 10, 2))
    show("daily moves capped at 5%", sim(b, r.clip(-.05, .05), cost, 10, 2))
    half = np.arange(b.shape[1]) % 2
    for i in (0, 1): show(f"half {i} of funds", sim(b.where(pd.DataFrame(np.broadcast_to(half == i, b.shape), b.index, b.columns)), r, cost, 10, 2))
    tv = (d["close"] * d["volume"]).rolling(60, min_periods=40).median().to_numpy(); u = pd.Series([tv[t, j] for t, _, j in lg]); print("dollar volume of entries, $m: 10th, 50th pct", (u.quantile([.1, .5]) / 1e6).round(2).tolist())
    lk = [t for t, _, j in lg]; dv = d["volume"].to_numpy(); print("entries on zero-volume days", np.mean([dv[t, j] == 0 for t, _, j in lg]).round(4))
