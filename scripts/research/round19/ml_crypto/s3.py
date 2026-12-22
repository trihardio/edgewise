from rff import *
P = Panel(); L = pd.read_parquet(ME.parent / "flowbook/data/long.parquet"); cols = [c for c in L if c not in META]
lams = (.1, 1., 10., 100., 1000.)
for H, nr, hl in ((7, 0, None), (14, 0, None), (7, 3000, None), (14, 3000, None), (14, 3000, 500), (28, 3000, None)):
    t = time.time(); R = Rff(P, L, cols, H, nr); D = R.fit(lams, halflife=hl)
    for l, T in D.items():
        x, tu = pnl(P, T, parts=True); log("s3", f"sdf H{H} rand{nr} hl{hl} lam{l} g{T.abs().sum(axis=1)['2022':].mean():.2f} to{tu['2022':].mean():.2f}", x)
    print("   gross of costs", round(stat(pnl(P, D[10.], 0)["2022":])["sr"], 2), f"{time.time() - t:.0f}s", flush=True)
