"""The lab's chosen events in my simulator; then trade by trade."""
from book import *
J = z["J"]; inv = np.full(12842, -1); inv[J] = np.arange(len(J)); a = Y0[2015]
p = pd.read_parquet(HH / "lab_ev.parquet"); p["i"] = inv[p.j.values]; print("lab events", len(p), "in my panel", (p.i >= 0).sum()); m = pd.read_parquet(HH / "meas2.parquet")
E = p[p.i >= 0][["i", "k"]].merge(m.assign(fee=m.fee_lab), on=["i", "k"]); print("also eligible in mine", len(E)); E["ty"] = "x"; pick = {((0, 0), y): {"x"} for y in range(2015, 2027)}
r, g, tr = run(E, pick, (0, 0), 63); print("lab events, my sim", stats(r[a:]), "gross", round(g[a:].mean(), 2), "n", len(tr), years(r))
L = np.load(HH / "lab_main.npz"); lr = np.zeros(T); lr[L["t"]] = L["ret"]; print("corr with lab main", np.corrcoef(lr[a:], r[a:])[0, 1].round(3), "lab gross", L["gross"][Y0[2015] - L["t"][0]:].mean().round(2)); d = pd.Series(lr - r, pd.DatetimeIndex(days)); print("biggest daily gaps"); print(d.reindex(d.abs().sort_values(ascending=False).index[:8]).round(4).to_string())
t = pd.read_parquet(HH / "lab_tr.parquet"); t["i"] = inv[t.j.values]; q = t.merge(tr, on=["i", "k"], how="outer", suffixes=("_l", "_m"), indicator=True); print(q._merge.value_counts().to_dict())
b = q[q._merge == "both"].copy(); b["l"] = b.pnl_l / b.w_l; b["m"] = b.pnl_m / b.w_m; b["d"] = b.l - b.m; print("matched per unit: lab", b.l.mean().round(4), "mine", b.m.mean().round(4), "weights", b.w_l.mean().round(4), b.w_m.mean().round(4)); b["s"] = z["YS"][b.i.astype(int)]; b["cik"] = z["ciks"][b.i.astype(int)]; b["dt"] = days[b.k.astype(int)]
print(b.reindex(b.d.abs().sort_values(ascending=False).index[:14])[["s", "cik", "dt", "src", "days", "l", "m", "w_l", "w_m"]].round(3).to_string())
o = q[q._merge == "left_only"]; print("lab only sum net", o.net.sum().round(3), len(o), o.groupby("src").net.agg(["size", "sum"]).round(3).to_dict())
