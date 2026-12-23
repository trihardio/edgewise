from nets import *
C0 = np.nan_to_num(np.load(D/"calm15.npy")[E0.t-1], nan=9); a1, a4, a96 = (E0[c].to_numpy() for c in ("alt1", "alt4", "alt96"))
A = np.concatenate([[0], np.cumsum(np.load(D/"alt15.npy"))]); mn = pd.Series(A).rolling(96, min_periods=1).max().to_numpy(); fall = (A-mn)[E0.t]   # drop of the altcoin index from its 24h high, known at the order
for lab, k in (("all", None), ("alt1h>-1%", a4 > -.01), ("alt1h>-1% |15m|<.75%", (a4 > -.01) & (np.abs(a1) < .0075)), ("off high<5%", fall > -.05), ("off high<5% 15m<.75%", (fall > -.05) & (np.abs(a1) < .0075)), ("off high<8% 15m<.75%", (fall > -.08) & (np.abs(a1) < .0075))):
    for m, H in ((4, 4), (5, 4), (7, 4), (7, 16), (10, 4), (10, 16), (10, 95), (14, 16)): line("net sell", f"{lab} m{m} H{H/4}h", *net(-1, m, H, q=k, ret=True))
