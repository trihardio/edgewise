"""dec2.py: December 1-21, 2026 again with the hourly spot facts (sq, ts) that the saved files lack. Fetches hourly spot bars one coin at a time (data-api.binance.vision, no robots.txt), fills only the gaps, rebuilds the six bags' 2026 targets, same settings as final.py. The search never saw these days."""
from acct import *
import urllib.error, urllib.request
A, B = pd.Timestamp("2026-11-20"), pd.Timestamp("2026-12-22"); ms = lambda t: int(t.timestamp() * 1000); f = D / "dec_spot.parquet"  # noqa: E731
c = Chunk(2026, dec=True); d0 = int(c.idx.searchsorted(DEC0)); mem = [i for i in range(c.N) if c.u[i, d0 - 400:].any()]
if not f.exists():
    G = {}
    for i in mem:
        s = c.cols[i]
        for n in dict.fromkeys((s, s.replace("1000000", "", 1), s.replace("1000", "", 1))):
            if n.isascii() is False: continue
            try: x = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://data-api.binance.vision/api/v3/klines?symbol={n}&interval=1h&startTime={ms(A)}&endTime={ms(B) - 1}&limit=1000", headers={"User-Agent": "paper-research-reader"}), timeout=30).read())
            except urllib.error.HTTPError as e:
                if e.code != 400: raise
                x = None
            time.sleep(.25)
            if x: x = pd.DataFrame(x); G[s] = pd.DataFrame(dict(q=x[7].astype(float).to_numpy(), n=x[8].astype(float).to_numpy()), pd.to_datetime(x[0], unit="ms")); break
    pd.concat(G, names=["sym", "t"]).to_parquet(f); print("fetched", len(G), "of", len(mem))
S = pd.read_parquet(f); X = np.array(c.X); j, k, lq = (c.names.index(a) for a in ("sq", "ts", "lqv")); have = set(S.index.get_level_values(0)); chk = []
for i in mem:
    if c.cols[i] not in have: continue
    z = S.loc[c.cols[i]].reindex(c.idx); q = z.q.where(z.q > 0).to_numpy(); a, b = np.log(q) - X[lq, i], np.log(q / z.n.to_numpy()); ov = np.isfinite(X[j, i]) & np.isfinite(a)
    if ov.any(): chk.append(np.abs(X[j, i][ov] - a[ov]).max())
    for m, v in ((j, a), (k, b)): g = ~np.isfinite(X[m, i]) & np.isfinite(v); X[m, i, g] = v[g]
um = c.u[:, d0:]; print("overlap with saved facts, biggest difference", round(float(np.max(chk)), 4), "| spot fact missing in December before", round(float(np.isnan(np.array(c.X[j][:, d0:])[um]).mean()), 2), "after", round(float(np.isnan(X[j][:, d0:][um]).mean()), 2))
c.X = np.ascontiguousarray(X, np.float32); c.c.X = ptr(c.X); M = {l: 0 for l in LAMS}; from pick import load, choose
for kind, seed in (("all", 1), ("all", 2), ("all", 5), ("all", 6), ("wk", 8), ("wk", 9)):
    F, Gr, Co = load(kind, seed, 0, 0, None); co = [choose(Gr, Co, pd.Timestamp("2026-01-01"), l)[0] for l in LAMS]; bk = c.books(F, np.stack(co)); bk /= np.abs(bk).sum(2).mean(1)[:, None, None] + 1e-12; old = np.load(D / f"m_{kind}_{seed}_0_0/2026.npy", mmap_mode="r")
    print(kind, seed, "January-October targets against the saved ones, biggest difference", float(np.abs(bk[:, :6000] * 100 - old[:, :6000]).max()), "typical", float(np.abs(old[:, :6000]).mean()), flush=True)
    for a, l in enumerate(LAMS): M[l] = M[l] + bk[a] * 100
Mo = pd.read_parquet(D / "v_six.parquet"); one = Mo[[q for q in Mo if q.endswith(" 1")]][:"2025"]; l, h, bd, e, ev, _ = (one.mean() / one.std()).idxmax().split()
W = shape(c, M[float(l)], int(h)); r = pd.Series({n: 0. for n in ()}); x, _ = sim(c, W, float(bd), int(e), int(ev)); x["2026-12-01":].rename("ret").rename_axis("date").to_csv(D / "dec_fixed.csv")
print("December 1-21 with spot facts:", round(((1 + x["2026-12-01":]).prod() - 1) * 100, 2), "% | same rule Jan-Nov", round(((1 + x[:"2026-11-30"]).prod() - 1) * 100, 1), "%"); print((x["2026-12-01":] * 100).round(1).tolist())
