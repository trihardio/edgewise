"""Loss of the coin books inside every day since 2020, three readings; the list of cascades."""
from cg import *
Wf, Wl, Wb = (np.load(D / f"W_{k}.npy") for k in ("flow", "lean", "leanB")); Wl = np.where((np.abs(Wl).sum(1) > .2)[:, None], Wl, Wb); C = AF * Wf + AL * Wl
ts = list(range(60, ND - 1)); o = stress(dict(flow=Wf, lean=Wl, both=C), ts); x = pd.DataFrame({f"{n}_{k}": v[:, i] for n, v in o.items() for i, k in enumerate("ABCE")}, DAYS[ts])
m, br = [], []
for t in ts: q, lo, hi = window(t); liq = np.isfinite(q[0]); v = lo[:, liq]; m.append((np.nanmedian(np.nanmin(v, 0)), np.nanmedian(v, 1).min(), np.nanmin(lo[:, IX["BTCUSDT"]]), int(liq.sum()), np.nanmedian(np.nanmax(hi[:, liq], 0))))
x[["med_low", "sync_low", "btc_low", "coins", "med_high"]] = m; x.to_parquet(D / "s2.parquet"); pd.options.display.width = 250
q = x[["med_low", "sync_low", "btc_low", "med_high", "coins", "flow_A", "flow_B", "flow_C", "flow_E", "lean_A", "lean_B", "lean_C", "lean_E", "both_A", "both_B", "both_C", "both_E"]].astype(float)
print((q.sort_values("sync_low").head(26) * 100).round(0).astype(int).assign(coins=lambda z: z.coins // 100).to_string())
