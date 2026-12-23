"""Do bought straddles (or sold wings) pay differently when coins move as one? Round 19's cell table, pnl per 1x notional, by state thirds."""
import warnings; warnings.filterwarnings("ignore")
from lib import *
F = pd.read_parquet(D / "facts.parquet"); c = pd.read_parquet(R19 / "options/data/cells.parquet"); c["d"] = pd.to_datetime(c.t).dt.tz_localize(None).dt.normalize(); print(c.groupby(["T", "k"]).size().unstack(0).iloc[:14].to_string()[:900])
P = c.pivot_table(index=["c", "d", "T"], columns="k", values="pnl").reset_index(); P["STD"] = P.C50 + P.P50; P["CON"] = P["PS30/10"] if "PS30/10" in P else np.nan; m = c[c.k == "C50"].set_index(["c", "d", "T"])[["vpct", "vrp"]]; P = P.join(m, on=["c", "d", "T"]); P = P[P.d.dt.dayofweek == 4]
for f in ("corr90", "corr30", "corrz", "disp7", "disp30", "btcvol30", "breadth30", "liq", "topdisp"):
    r = F[f].rolling(730, min_periods=180).rank(pct=True).shift(1).reindex(P.d).to_numpy(); o = []
    for T in (7, 14, 28):
        for lab, y in (("21-23", P.d < "2024"), ("24-26", P.d >= "2024")):
            x = P[(P["T"] == T) & y]; q = r[(P["T"] == T) & y]; o += [round(100 * x.STD[(q > a) & (q <= b)].mean(), 2) for a, b in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1))]
    print(f"{f:10}", "7d", o[:3], o[3:6], "14d", o[6:9], o[9:12], "28d", o[12:15], o[15:])
