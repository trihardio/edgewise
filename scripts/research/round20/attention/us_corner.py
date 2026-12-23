"""US corners: past winners and past losers, each split by rising or falling attention (page views, news, both). Return over the equal-weight list, after 5 bp a side. The losers are the short filter:
which losers go on falling? Short books pay 1% a year borrow on top (large caps). """
import sys; sys.argv = [sys.argv[0], "none"]
from us_news import *
F = ranks(RAW); W = {k: U.rk(np.load(O / f"F_{k}.npy", mmap_mode="r")[:, U.K]) for k in ("a3", "a28", "yoy28")}; W["mix"] = (W["a3"] + W["a28"] + W["yoy28"]) / 3; BO = {k: (F[k] + W[k]) / 2 for k in W}
ew = U.ret(U.weights(U.u, 21))[0]; S0 = "2016-10-03"; tt = lambda x: x.mean() / x.std() * len(x) ** .5
for src, G in (("views", W), ("news", F), ("both", BO)):
    for f in ("a3", "yoy28", "mix"):
        for H in (5, 21):
            r = {}
            for side, sel in (("win", lambda x: x > .9), ("lose", lambda x: x < .1)):
                for d, sg in (("up", 1), ("down", -1)):
                    v = []
                    for m, x in U.M.items():
                        z = U.rank(np.where(sel(x) & np.isfinite(G[f]), sg * G[f], np.nan)) > 1 - .33; v.append(U.ret(U.weights(z, H))[0])
                    r[side, d] = pd.concat(v, axis=1).mean(axis=1)[S0:]
            sp, sh = r["win", "up"] - r["win", "down"], r["lose", "up"] - r["lose", "down"]; b = r["win", "up"] - r["lose", "up"] - .01 / 252; c = r["win", "up"] - r["lose", "down"] - .01 / 252
            for k, x in (("win up - win down", sp), ("lose up - lose down", sh), ("win up - lose up", b), ("win up - lose down", c)): log("us_corner", f"{src} {f} H{H} {k}", x, 252)
            print(f"{src:5} {f:5} H{H:2} | over list % a year: win up {252e2 * (r['win', 'up'] - ew[S0:]).mean():+5.1f} down {252e2 * (r['win', 'down'] - ew[S0:]).mean():+5.1f} | lose up {252e2 * (r['lose', 'up'] - ew[S0:]).mean():+5.1f} down {252e2 * (r['lose', 'down'] - ew[S0:]).mean():+5.1f} | win spread t {tt(sp):+.1f} (to 2021 {tt(sp[:'2021']):+.1f}, after {tt(sp['2022':]):+.1f}), loser spread t {tt(sh):+.1f} ({tt(sh[:'2021']):+.1f}, {tt(sh['2022':]):+.1f})", flush=True)
