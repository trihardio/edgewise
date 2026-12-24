"""Read-across: on every day on which linked names reported, every linked name with its own state and what followed. -> data/ra.parquet"""
from lab import *
k = events(); k = k[k.prt & (k.p >= 2)]; PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); rows = []
rdq = [np.array([], int)] * N
for q, g in events().groupby("q"): rdq[q] = np.sort(g.rd.values)
for a in range(len(ms)):
    e = k[mi[k.rd] == a]
    if not len(e) or PI[a].max() < 0: continue
    own = np.flatnonzero(PI[a, :, 0] >= 0); pi, pw = PI[a, own], PW[a, own]           # own's list of names it moves with
    for t, g in e.groupby("rd"):
        x = np.full(N, np.nan, "f4"); x[g.q] = np.clip(g.x0, -.4, .4); z_ = np.full(N, np.nan, "f4"); z_[g.q] = np.clip(g.x0 / g.sd.clip(.008), -8, 8)
        h = np.isfinite(x[pi]) & (pw >= .15); w = np.where(h, pw, 0); s = w.sum(1); u = np.flatnonzero(s > 0)
        rows.append(np.column_stack([np.full(len(u), t), own[u], s[u], h[u].sum(1), (w[u] * np.nan_to_num(x[pi[u]])).sum(1) / s[u], (w[u] * np.nan_to_num(z_[pi[u]])).sum(1) / s[u], np.where(h[u], pw[u], 0).max(1)]))
r = pd.DataFrame(np.vstack(rows), columns=["t", "q", "sw", "nr", "sx", "sz", "wm"]); r["t"] = r.t.astype(int); r["q"] = r.q.astype(int)
t, q = r.t.values, r.q.values; p = np.full(len(r), -9999); nx = np.full(len(r), 9999); ly = np.full(len(r), 9999)
for j, g in r.groupby("q").groups.items():
    a, tt = rdq[j], t[g]
    if len(a): i = np.searchsorted(a, tt, side="right"); p[g] = np.where(i > 0, a[np.maximum(i - 1, 0)], -9999); nx[g] = np.where(i < len(a), a[np.minimum(i, len(a) - 1)], 9999); ii = np.searchsorted(a + 252, tt + 0, side="right"); ly[g] = np.where(ii < len(a), a[np.minimum(ii, len(a) - 1)] + 252, 9999)
r["since"] = t - p; r["to"] = nx - t; r["eto"] = np.minimum(ly - t, 999)     # sessions since own release, to the true next one, to the one expected from last year's date
A = np.array(abn()); C = np.array(cabn()); OC = np.array(oc()); r["own"] = A[t, q]; r["sd"] = np.array(facts().__next__())[t - 1, q]; t1 = np.minimum(t + 1, T - 1)
r["o1"] = OC[t1, q]; r["gap1"] = A[t1, q] - r.o1
for h in (1, 3, 5, 10): r[f"c{h}"] = np.where(t + h < T, C[np.minimum(t + h, T - 1) + 1, q] - C[t + 1, q], np.nan)
r["thru"] = np.where(nx + 0 < T, C[np.minimum(nx, T - 1) + 1, q] - C[t + 1, q], np.nan); r["x0"] = np.where(nx < T, A[np.minimum(nx, T - 1), q], np.nan)
m = np.array(MC); r["mc"] = m[t - 1, q]; del m; r["dv"] = np.array(np.load(D / "dv20.npy", mmap_mode="r"))[t - 1, q]; r["p"] = np.array(P)[t, q]; r["nas"] = nas[q]; r["mem"] = mem[t, q]; r["y"] = yr[t]; r.astype({c: "f4" for c in r.columns if r[c].dtype == "f8"}).to_parquet(D / "ra.parquet"); print(len(r), r.y.value_counts().sort_index().to_dict())
