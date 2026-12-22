"""Routes C, D, E, design only: equal-weight blends of facts that move apart from the Flow Book. Same book engine and costs."""
import facts as X
import score as S

B, WF = X.flow_book()
fb, alt = B.pnl(WF)["2020-09":], S.alts(B)
B.F |= X.features(B, "design")
SETS = {
    "spot taker 7d": {"spot_taker7": 1},
    "spot taker 28d": {"spot_taker28": 1},
    "hourly skew 14d": {"skew14": 1},
    "residual momentum 30/7": {"rmom30_7": 1},
    "change: taker, premium": {"taker_chg": 1, "prem_chg": -1},
    "spot taker + skew": {"spot_taker7": 1, "skew14": 1},
    "spot taker + skew + rmom": {"spot_taker7": 1, "skew14": 1, "rmom30_7": 1},
    "spot taker + skew + rmom + changes": {"spot_taker7": 1, "skew14": 1, "rmom30_7": 1, "taker_chg": 1, "prem_chg": -1},
}


def ens(f):
    return sum(B.weights(f, t, h) for t in (40, 80) for h in (7, 14)) / 4


if __name__ == "__main__":
    rows = []
    for nm, f in SETS.items():
        W = ens(f)
        rows.append(dict(name=nm, **S.judge(B.pnl(W)["2020-09":], fb, alt, B.pnl(W, 2)["2020-09":])))
    S.log(rows, "CDE blends")
    S.show(rows)
