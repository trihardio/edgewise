"""Twins learned from the last 250 sessions (closest single partner by market-adjusted correlation), and named parent-subsidiary pairs. Does the one that fell behind catch up?"""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "br", "tick")); idx, U, pos = p["idx"], p["U"], p["pos"]; T, N = U.shape; C = pd.DataFrame(p["Cf"]); r = np.clip(C.pct_change().to_numpy("float32"), -.35, .35); mk = np.nanmedian(np.where(U, r, np.nan), 1); e = r - np.nan_to_num(mk)[:, None]; lg = np.log(p["Cf"])
TW = np.full((T, N), -1, "int16"); CR = np.full((T, N), np.nan, "float32")
for t0 in range(260, T, 21):
    b = slice(t0, min(T, t0 + 21)); u = np.where(U[t0 - 1])[0]; w = e[t0 - 250:t0][:, u]; g = (np.isfinite(w).mean(0) > .7) & (np.nanstd(w, 0) > .005) & (np.nanmean(np.abs(w) < 1e-6, 0) < .4); v = u[g]
    if len(v) < 25: continue
    z = np.nan_to_num(w[:, g]); z = (z - z.mean(0)) / z.std(0); c = z.T @ z / 250; np.fill_diagonal(c, -1); TW[b, v] = v[c.argmax(1)][None]; CR[b, v] = c.max(1)[None]
np.savez_compressed(D / "twin.npz", TW=TW, CR=CR); ii = np.arange(T)[:, None]; F = {h: exc(p, np.clip(fwd(p, h), -.8, 1.5)) for h in (5, 20, 60)}; n = 0
last = {(int(a), int(b)) for a, b in zip(np.where(CR[-1] > .45)[0], TW[-1][CR[-1] > .45])}; print("today's close twins:", " ".join(f"{p['cols'][a]}-{p['cols'][b]}" for a, b in sorted(last))[:500])
for lo in (.35, .5, .6):
    for w in (5, 20, 60):
        m = np.vstack([np.full((w, N), np.nan), lg[w:] - lg[:-w]]); tw = np.where(TW >= 0, m[ii, np.maximum(TW, 0)], np.nan); gap = tw - m; vv = pd.DataFrame(gap).rolling(250, min_periods=120).std().to_numpy(); q = np.where((CR > lo) & U, gap / vv, np.nan); o = []
        for h in (5, 20, 60):
            d = np.zeros(T, bool); d[::h] = True; n += 1; res = []
            for s in (q > 1.5, q < -1.5):
                k = s & d[:, None] & np.isfinite(F[h]); x = F[h][k]; t = pd.Series(x).groupby(np.where(k)[0]).mean(); res.append(f"{100 * x.mean():+.1f}(t{t.mean() / t.std() * len(t) ** .5:+.1f},n{len(x)})")
            o.append(f"h{h} behind {res[0]} ahead {res[1]}")
        print(f"corr>{lo} w{w}", " | ".join(o), flush=True)
PAR = "SRTG:ADRO,MDKA,TBIG BRPT:TPIA,BREN INDF:ICBP BMTR:MNCN BHIT:BMTR,MNCN EMTK:SCMA,BUKA MLPL:LPPF,MPPA PNLF:PNBN PNIN:PNLF,PNBN ASII:UNTR,AALI,AUTO CUAN:PTRO DSSA:GEMS,MORA,SMAR BNBR:BUMI,ENRG,BRMS LPKR:SILO,LPCK SMMA:SMAR,BSDE INDY:PTRO,MBSS TKIM:INKP TOBA:MEDC BUMI:BRMS DNET:FAST,ROTI,AMRT MAPI:MAPA SIMP:LSIP BSDE:DUTI TBLA:BUDI AMRT:MIDI BBRI:AGRO,BRIS BMRI:BRIS PTPP:PPRO,PPRE WIKA:WTON,WEGE WSKT:WSBP PGAS:PGEO,ELSA ANTM:INCO".split()
G = np.full((T, N), np.nan)
for w in (5, 20, 60):
    m = np.vstack([np.full((w, N), np.nan), lg[w:] - lg[:-w]])
    for s in PAR:
        a, b = s.split(":"); js = [pos[c] for c in b.split(",") if c in pos]; 
        if a in pos: G[:, pos[a]] = np.nanmean(m[:, js], 1) - m[:, pos[a]]
    q = np.where(U, G / pd.DataFrame(G).rolling(250, min_periods=120).std().to_numpy(), np.nan); o = []
    for h in (5, 20, 60):
        d = np.zeros(T, bool); d[::h] = True; n += 1; res = []
        for s in (q > 1.5, q < -1.5): k = s & d[:, None] & np.isfinite(F[h]); x = F[h][k]; t = pd.Series(x).groupby(np.where(k)[0]).mean(); res.append(f"{100 * x.mean():+.1f}(t{t.mean() / t.std() * len(t) ** .5:+.1f},n{len(x)})")
        o.append(f"h{h} parent behind {res[0]} ahead {res[1]}")
    print(f"parents w{w}", " | ".join(o), flush=True)
log("f1_twins", n, "learned twins and named parents, catch-up")
