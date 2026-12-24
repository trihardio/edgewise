"""Every version tried, one row each, from the result files. -> trials.csv"""
import re

from core import *

if __name__ == "__main__":
    T = []
    for w in ("markets", "coins", "idx", "us"):
        for r in pd.read_csv(DATA / f"s1_{w}.csv").itertuples():
            T.append(dict(family="range", version=f"{r.group} {r.h} {r.side} {r.stated}%, best of 12 recipes by past score", right=r.got, average=np.nan, wrong=r.when_wrong, blocks=r.blocks))
    for r in pd.read_csv(DATA / "s1b.csv").itertuples():
        T.append(dict(family="sell options at the floor", version=f"{r.coin} {r.side} {r.stated}%", right=r.win, average=r.avg_bp / 100, wrong=r.wrong_bp / 100, blocks=r.weeks))
    for (g, h, s), x in pd.read_csv(DATA / "s1c.csv").groupby(["group", "h", "side"]):
        T.append(dict(family="touch chance", version=f"{g} {h} days {s}", note="said 20, was %.1f" % x[x.said == 20].was.iloc[0]))
    for f in sorted(DATA.glob("curves_*.csv")):
        for r in pd.read_csv(f).itertuples():
            T.append(dict(family="refusal curve", version=f"{r.call} {r.ask}", right=r.hit if r.n else np.nan, average=getattr(r, "avg", np.nan), wrong=getattr(r, "wrong", np.nan), blocks=r.blocks if r.n else 0, note="" if r.n else "never speaks"))
    for f in ("s2.csv", "s3.csv", "s6.csv"):
        x = pd.read_csv(DATA / f)
        for r in x[(x.rule == "fixed") | x.call.str.contains("always") | (f == "s3.csv")].itertuples():
            T.append(dict(family="fixed rule or first model", version=f"{r.call} {r.want} {r.rule}", right=r.hit, average=r.avg, wrong=r.wrong, blocks=r.blocks))
    for f in sorted(DATA.glob("s11_*.csv")):
        for r in pd.read_csv(f).itertuples():
            T.append(dict(family="group of names", version=f"{r.call} surest {r.ask}", right=r.hit, average=r.avg, wrong=r.wrong, blocks=r.blocks))
    for r in pd.read_csv(DATA / "s2f.csv").itertuples():
        T.append(dict(family="after a scare, capped", version=f"{r.signal}, {r.hold}, cap {r.cap:.0%}", a_year=r.a_year, note=f"Sharpe over bills {r.sharpe:.2f}, fall {r.fall:.1f}"))
    for f in ("s2c", "s2d", "s2e", "s2b", "s3c", "s3d", "s5b", "s6b", "s8b"):
        for l in (DATA / f"{f}.txt").read_text(encoding="utf-8").splitlines():
            m = re.search(r"(-?[\d.]+)%( a year| Sh )", l)
            if m and "|" in l:
                T.append(dict(family=f"book {f}", version=re.sub(r"\s+", " ", l[: m.start()]).strip(), a_year=float(m[1]), note=re.sub(r"\s+", " ", l[m.end():])[:160]))
    t = pd.DataFrame(T)
    t.insert(0, "n", range(1, len(t) + 1))
    t.round(2).to_csv(H / "trials.csv", index=False)
    print(len(t), t.family.value_counts().to_dict())
