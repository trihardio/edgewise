"""The blind score again, by family: related facts share one vote, so five funding facts do not outvote the rest. Families are set by what a fact measures, never by results.
Each January a fact enters its family with its past sign when its own past t is over the bar; a family votes when its past book's t is over the bar too. Then all 16 blind versions averaged."""
import sys

from f1_book import *

TAG = ("_clean" if "clean" in sys.argv else "") + ("_2x" if "2x" in sys.argv else "")
Z = np.load(H / ("data/facts_clean.npz" if "clean" in sys.argv else "data/facts.npz"))
FAM = {"taker": ["taker3", "taker7", "taker14", "taker28", "taker_chg"], "funding": ["fund1", "fund3", "fund7", "fund14", "fund_chg"], "buying on oi": ["buy_oi7", "buy_oi28"], "oi": ["oi_chg7", "oi_chg30", "oi_size"],
       "crowd": ["crowd7", "crowd_chg", "top7"], "returns": ["ret1", "ret3", "ret7", "ret14", "ret30", "ret90", "high20", "high90"], "swings": ["vol30", "vol7", "vol_ratio", "best30", "skew30", "range7"], "size": ["age", "size", "vol_up", "illiq"]}
assert sorted(sum(FAM.values(), [])) == sorted(Z.files), set(Z.files) ^ set(sum(FAM.values(), []))
U = TOP[200]
F = np.load(H / "data/fwd.npz")
net = np.clip(np.where(U, F["ret7"] - F["fund7"], np.nan).astype(float), -1, 3)
yr = days.year.to_numpy()


def spread(x):
    p = pct(x, U)
    s = (np.nanmean(np.where(p > .8, net, np.nan), 1) - np.nanmean(np.where(p <= .2, net, np.nan), 1)) / 2
    s[np.isfinite(p).sum(1) < 20] = np.nan
    return s


RK = {k: np.nan_to_num(pct(Z[k], U) - .5) for k in Z.files}
S = {k: spread(np.where(np.isfinite(Z[k]), Z[k], np.nan)) for k in Z.files}
t0 = days.get_loc(pd.Timestamp("2020-07-01"))
KW = dict(stop=.98, target=.95, size="range", cost=2. if "2x" in sys.argv else 1.)


def main():
    R = {}
    for bar in (.5, 1., 1.5):
        sc, said = np.full(U.shape, np.nan), {}
        for y in range(2021, 2027):
            e, d, votes, nm = days.get_loc(pd.Timestamp(f"{y}-01-01")) - 9, yr == y, 0, []
            for f, ks in FAM.items():
                t = {k: nw(S[k][t0:e], 7)[1] for k in ks}
                on = {k: np.sign(v) for k, v in t.items() if np.isfinite(v) and abs(v) > bar}
                if not on:
                    continue
                fam = sum(v * RK[k] for k, v in on.items())
                ft = nw(spread(np.where(U, fam, np.nan))[t0:e], 7)[1]
                if np.isfinite(ft) and ft > bar:
                    votes = votes + np.nan_to_num(pct(np.where(U, fam, np.nan), U) - .5)[d]
                    nm.append(f)
            said[y] = nm
            if len(nm):
                sc[d] = np.where(U[d], votes, np.nan)
        print(bar, said)
        now = pct(sc, U)
        hold = pct(pd.DataFrame(now).rolling(14, min_periods=1).mean().where(U).to_numpy(), U)
        for n, x in (("today", now), ("today+14 days", pct(np.where(U, now + hold, np.nan), U))):
            R[f"family {bar} {n}"] = a = run(sc=x, **KW)[0]
            print(f"family {bar:3} {n:14s}", st(a["2022":]), flush=True)
            if bar == 1. and n != "today":
                np.save(H / f"data/blind_score{TAG}.npy", x)
    R = pd.DataFrame(R)
    B = pd.concat([pd.read_parquet(H / f"data/blind{TAG}.parquet"), R], axis=1)
    B.to_parquet(H / f"data/blind16{TAG}.parquet")
    print("the six averaged", st(R["2022":].mean(axis=1)))
    m = B["2022":].mean(axis=1)
    print("all 16 blind versions averaged", st(m))
    m.rename("ret").rename_axis("date").to_csv(H / f"data/blind16{TAG}.csv")


if __name__ == "__main__":
    main()
