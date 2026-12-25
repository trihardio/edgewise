"""1-minute bars of the cascade days from data.binance.vision, one request at a time: every coin on 10 October 2025, the coins the two books held on the others. One file a day, saved whole."""
import io, zipfile, time, requests; from cg import *
Wf, Wl, Wb = (np.load(D / f"W_{k}.npy") for k in ("flow", "lean", "leanB")); C = np.abs(Wf) + np.abs(Wl) + np.abs(Wb)
c = pd.read_csv(H / "cascades.csv"); (D / "m1").mkdir(exist_ok=True); s = requests.Session(); s.headers["User-Agent"] = "paper-research-reader"
jobs = [("2025-10-10", "klines", True), ("2025-10-10", "markPriceKlines", False)] + [(d, "klines", False) for d in c.sort_values("sync_low").utc_day] + [("2020-03-12", "klines", False)]
for d, kind, every in jobs:
    f = D / f"m1/{d}_{kind}.npz"
    if f.exists(): continue
    t = DAYS.get_loc(pd.Timestamp(d)); bars = np.isfinite(np.asarray(P15["close"][t * 96:t * 96 + 96])).any(0); hold = C[t - 1:t + 1].sum(0) > 1e-5
    js = np.flatnonzero(bars & (hold | np.array([n in MAJ for n in NM]) | every)); A = np.full((1440, len(js), 5), np.nan, np.float32); miss = []
    for i, j in enumerate(js):
        u = f"https://data.binance.vision/data/futures/um/daily/{kind}/{NM[j]}/1m/{NM[j]}-1m-{d}.zip"; r = None
        for n in range(5):
            try: r = s.get(u, timeout=30); break
            except requests.RequestException: time.sleep(3 * 2 ** n)
        if r is None or r.status_code != 200: miss.append(NM[j]); continue
        z = zipfile.ZipFile(io.BytesIO(r.content)); q = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7], dtype=str); q = q[q[0].str.isdigit()].astype(float)
        m = ((q[0] - pd.Timestamp(d).value / 1e6) / 60000).astype(int).to_numpy(); ok = (m >= 0) & (m < 1440); A[m[ok], i] = q[[1, 2, 3, 4, 7]].to_numpy()[ok]
    np.savez_compressed(D / "m1/tmp.npz", A=A, names=np.array([NM[j] for j in js])); (D / "m1/tmp.npz").replace(f); print(d, kind, len(js), "missing", len(miss), miss[:5], time.strftime("%H:%M"), flush=True)
