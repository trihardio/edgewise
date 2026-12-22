"""Small-stock takeover and corporate-action titles with a low liquidity floor, plus a matched control for the accounts-plan event."""
import pandas as pd, numpy as np, ix
from ix_ann_map import x
m = ix.load(); ks = (5, 20, 60, 120); T = x["T"]
S = {"negotiation": "negosiasi", "takeover": "pengambilalihan|perubahan pengendali", "mandatory tender": "penawaran tender wajib|tender wajib", "voluntary tender": "tender sukarela", "tender any": "tender", "control change": "pengendali", "rights plan": "hmetd i|rencana.*hmetd|penambahan modal dengan", "private placement": "tanpa (hmetd|hak memesan)", "split plan": "stock split|pemecahan", "merger": "penggabungan usaha|merger", "affiliate": "transaksi afiliasi", "big deal": "transaksi material", "name": "perubahan nama", "business change": "perubahan kegiatan usaha", "buyback": "rencana pembelian kembali|pembelian kembali saham", "bonus": "saham bonus"}
for n, p in S.items():
    q = x[T.str.contains(p)].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("60D"))]; ix.show(n, ix.study(m, q, ks=ks, minval=2e8), ks)
# control
q = x[T.str.contains("rencana penyampaian laporan keuangan")].sort_values("t"); q = q[~(q.groupby("code").t.diff() < pd.Timedelta("90D"))]
s = ix.study(m, q, ks=ks, minval=1e9); s = s[s.fill]; vol = m["ret"].rolling(60, min_periods=20).std(); V, L = vol.values, m["val20"].values; codes = np.array(m["C"].columns); rng = np.random.default_rng(1); D = m["C"].index
pre = (m["C"] / m["C"].shift(20) - 1).values; rows = []
for r in s.itertuples():
    i, j = r.i - 1, m["C"].columns.get_loc(r.code); d = np.abs(np.log(L[i] / L[i, j])) / 1.5 + np.abs(np.log(V[i] / V[i, j])) / .5 + np.abs(pre[i] - pre[i, j]) / .2; d[j] = np.nan; d[~np.isfinite(d)] = 99
    for k in np.argsort(d)[:10]: rows.append((codes[k], D[i] + pd.Timedelta(hours=18)))
c = ix.study(m, pd.DataFrame(rows, columns=["code", "t"]), ks=ks, minval=1e9); ix.show("accounts plan", s, ks); ix.show("10 nearest twins (value, vol, run)", c, ks)
for y in (2023, 2024, 2025, 2026): print(y, "plan 60d %.1f twins %.1f | 20d %.1f / %.1f" % tuple(100 * z for z in (s.r60[s.d.dt.year == y].mean(), c.r60[c.d.dt.year == y].mean(), s.r20[s.d.dt.year == y].mean(), c.r20[c.d.dt.year == y].mean())))
