"""Overnight commodity shock: metals, coal and palm oil settle in New York, Chicago and London while Jakarta sleeps. After a large up move buy the linked
Jakarta names at the next open and hold a few sessions. Links are either the business (sub-industry basket) or learned from earlier days only."""
from ln import *
KS = {"palm": ("ZL=F", "CPO=F"), "coal": ("MTF=F",), "nickel": ("NICK.L",), "gold": ("GC=F", "GDX"), "oil": ("BZ=F", "CL=F"), "copper": ("HG=F",)}
BASK = {"palm": "AALI LSIP SIMP TAPG SMAR SSMS DSNG SGRO BWPT TBLA PALM TLDN UNSP CSRA JAWA STAA", "coal": "ITMG PTBA ADRO AADI HRUM INDY BUMI UNTR BYAN GEMS KKGI TOBA BSSR MBAP DOID ADMR PTRO DEWA MYOH ABMM BRAU BORN ARII", "nickel": "INCO ANTM MBMA NCKL NICL DKFT HRUM ZINC", "gold": "ANTM MDKA BRMS PSAB ARCI HRTA EMAS SQMI", "oil": "MEDC ENRG ELSA AKRA PGAS RAJA RATU ESSA RUIS WINS APEX", "copper": "MDKA AMMN INCO ANTM TINS KRAS"}


def drv(t, idx):
    d = pd.read_parquet(D / "world" / (t.replace("=", "_") + ".parquet")).set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); s = np.log(d[d > 0]); return s.reindex(s.index.union(idx)).ffill(limit=7).reindex(idx).diff()


def shocks(idx, ks=KS, win=120):
    """z of each commodity's return since the last Jakarta session, scaled by its own earlier volatility."""
    out = {}
    for k, ds in ks.items():
        z = sum((lambda q: (q / q.rolling(win, min_periods=60).std().shift(1)).fillna(0))(drv(t, idx)) for t in ds) / len(ds) ** .5; out[k] = z.to_numpy()
    return pd.DataFrame(out, index=idx)


def links(p, Z, mode="basket", M=4, look=500, tickmax=.006, vmin=2e9):
    """Session x stock x commodity membership, known at each close. learned: strongest past reaction (next session, close to close) to the commodity."""
    U, tk, v20 = p["U"], p["tick"], p["v20"]; T, N = U.shape; ok = U & (tk < tickmax) & (v20 >= vmin); m = {k: np.zeros((T, N), bool) for k in Z}
    if mode == "basket":
        for k in Z:
            js = np.array([p["pos"][c] for c in BASK[k].split() if c in p["pos"]]); v = np.where(ok[:, js], v20[:, js], -1); r = (-v).argsort(1).argsort(1); m[k][:, js] = (r < M) & (v > 0)                # the M most traded of the basket
        return m
    r = np.clip(pd.DataFrame(p["Cf"]).pct_change().to_numpy("float32"), -.25, .25); e = np.nan_to_num(r - np.nan_to_num(np.nanmedian(np.where(U, r, np.nan), 1))[:, None])
    for t0 in range(300, T, 21):
        a = max(1, t0 - look); y = e[a + 1:t0]; y = (y - y.mean(0)) / (y.std(0) + 1e-9); b = slice(t0, min(T, t0 + 21))
        for k in Z: x = np.clip(Z[k].to_numpy()[a:t0 - 1], -4, 4); x = (x - x.mean()) / (x.std() + 1e-9); c = x @ y / len(x) if x.std() > 0 else np.zeros(N); c = np.where(ok[t0 - 1], c, -9); top = np.argsort(-c)[:M]; top = top[c[top] > .08]; m[k][b][:, top] = True; m[k][b] &= ok[b]
    return m


def signal(Z, m, thr, H, ks=None, down=None):
    """score at each close (NaN = no buy) and the exit flag."""
    T, N = next(iter(m.values())).shape; S = np.full((T, N), -np.inf, "float32"); bad = np.zeros((T, N), bool)
    for k in (ks or Z.columns):
        z = Z[k].to_numpy(); S = np.where(m[k] & (z > thr)[:, None], np.fmax(S, z[:, None]), S)
        if down: bad |= m[k] & (z < -down)[:, None]
    hit = np.isfinite(S); last = np.where(hit, np.arange(T)[:, None], -10 ** 6); last = np.maximum.accumulate(last, 0); ex = (np.arange(T)[:, None] - last >= H) | (bad & ~hit); return np.where(hit, S, np.nan), ex
