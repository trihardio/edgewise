"""Turn the hourly TRADED prices (fetch_tape.py) into one smile per coin, day and expiry.
kind 'e' (entry, Fridays): trades 08:00-12:00 UTC, after the signal; kind 'm' (mark): trades 05:00-11:00 UTC around 08:00.
IV of each bar = Black-76 inverse of VWAP x index at the bar's own time, out-of-the-money side only. Smile: iv = a + b z + c z^2,
z = ln(K/F)/(a0 sqrt T). Forward: put-call parity where both sides traded in the same hour, else funding carry."""
import sys, warnings
from eng import *
from scipy.stats import norm
warnings.filterwarnings("ignore")
def iv_of(px, F, K, T, call):
    lo, hi = np.full(len(px), .03), np.full(len(px), 6.); 
    for _ in range(40):
        m = (lo + hi) / 2; s = m * np.sqrt(T); d1 = (np.log(F / K) + s * s / 2) / s
        v = np.where(call, F * norm.cdf(d1) - K * norm.cdf(d1 - s), K * norm.cdf(s - d1) - F * norm.cdf(-d1)); up = v < px
        lo = np.where(up, m, lo); hi = np.where(up, hi, m)
    m[(m < .05) | (m > 5.5)] = np.nan; return m
def fit(z, iv, w):
    A = np.c_[np.ones_like(z), z, z * z]; R = np.diag([0, .02, .05]) * w.sum(); r0 = R @ np.array([0, 0, .03 * np.median(iv)])
    ww = w.copy()
    for _ in range(4):
        p = np.linalg.solve(A.T @ (A * ww[:, None]) + R, A.T @ (iv * ww) + r0); e = iv - A @ p; s = np.median(np.abs(e)) * 1.5 + .003; ww = w / np.maximum(1, np.abs(e) / (1.5 * s))
    return p, s
def build(c):
    C = coin(c); px = pd.read_parquet(H / f"data/perp_{c}.parquet").iloc[:, 0]; pt = px.index.as_unit("ms").asi8; pv = px.to_numpy()
    out = []
    for f in sorted((H / "data/tape").glob(f"{c}_*.parquet")):
        E = pd.Timestamp(f.stem[4:] + " 08:00", tz="UTC"); d = pd.read_parquet(f); Em = int(E.timestamp() * 1000)
        n = d.name.str.split("-", expand=True); K = n[2].str.replace("d", ".").astype(float).to_numpy(); call = (n[3] == "C").to_numpy(); t = d.ticks.to_numpy() + 1_800_000
        j = np.searchsorted(pt, d.ticks.to_numpy()); ok = j < len(pv) - 1; j = np.minimum(j, len(pv) - 2); S = (pv[j] + pv[j + 1]) / 2
        T = (Em - t) / 86400000 / 365; dayi = ((t - int(C.ix[0].timestamp() * 1000)) // 3600000); vw = np.where(d.cost > 0, d.cost / d.volume, d.close).astype(float)
        if c == "SOL": vw = vw / S      # USDC-settled: price is already in dollars
        D = pd.DataFrame(dict(K=K, call=call, S=S, T=T, h=dayi, vw=vw, vol=d.volume.to_numpy(float)))[ok & (T > .5 / 365)]
        k = ((D.h + 3) // 24); D["day"] = k; D["hh"] = D.h - k * 24     # hours from that day's 08:00: -3..20
        for kind, a, b in (("m", -3, 2), ("e", 0, 3)):
            X = D[(D.hh >= a) & (D.hh <= b)]
            if kind == "e": X = X[(C.ix.dayofweek.to_numpy()[np.minimum(X.day, len(C.ix) - 1)] == 4)]
            for day, g in X.groupby("day"):
                if day >= len(C.S) or len(g) < 4: continue
                tau = (E - C.ix[day]).days; g = g.copy()
                q = g[(np.abs(np.log(g.K / g.S)) < .12)].pivot_table(index=["h", "K", "S"], columns="call", values="vw").dropna() if g.call.nunique() == 2 and tau > 2 else []
                if len(q) and q.shape[1] < 2: q = []
                b0 = C.basis[day]; bs = b0
                if len(q) >= 3: r = q.reset_index(); bs = float(np.median(np.log((r.K / r.S + (r[True] - r[False])).clip(.5, 2)) / (tau / 365))); bs = np.clip(bs, b0 - .25, b0 + .25)
                F = (g.S * np.exp(bs * g["T"])).to_numpy(); otm = np.where(g.call, g.K.to_numpy() >= F * .995, g.K.to_numpy() <= F * 1.005)
                g, F = g[otm], F[otm]
                if len(g) < 4 or g.K.nunique() < 3: continue
                iv = iv_of((g.vw * g.S).to_numpy(), F, g.K.to_numpy(), g["T"].to_numpy(), g.call.to_numpy()); x = np.log(g.K.to_numpy() / F) / np.sqrt(g["T"].to_numpy()); u = np.isfinite(iv)
                near = u & (np.abs(x) < .35)
                if u.sum() < 4 or near.sum() < 2: continue
                a0 = np.median(iv[near][np.argsort(np.abs(x[near]))[:6]]); z = np.clip(x / a0, -3, 3); w = np.sqrt(np.minimum(g.vol.to_numpy(), 50) if c == "BTC" else np.minimum(g.vol.to_numpy() / 10, 50)) + .1; u &= np.abs(x / a0) < 3.2
                if u.sum() < 4: continue
                p, s = fit(z[u], iv[u], w[u]); out.append((c, day, tau, kind, a0, *p, s, int(u.sum()), bs, z[u].min(), z[u].max()))
    O = pd.DataFrame(out, columns="c day tau kind a0 a b cc s n bs zlo zhi".split()); O.to_parquet(H / f"data/smile_{c}.parquet"); return O
if __name__ == "__main__":
    for c in sys.argv[1:] or ("BTC", "ETH"):
        O = build(c); print(c, len(O), O.groupby("kind").size().to_dict()); x = O[(O.kind == "e")]; C = coin(c)
        x["r"] = x.a / C.dv[x.day] * 100; print(x.groupby("tau")[["a", "b", "cc", "s", "n", "r"]].median().round(3).head(8).to_string())
