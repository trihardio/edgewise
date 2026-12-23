"""Opens the lab's book for a trade-by-trade comparison (read only, no log lines written), then survivors-only flattery and bad-bar checks."""
import sys, os; sys.dont_write_bytecode = True
from core import *
LAB = str(D.parents[1] / "idx_ownership"); here = str(D.parent); sys.path = [LAB] + [p for p in sys.path if p not in (here, "")]
import lib, panel; from final_quarter import era
assert panel.__file__.startswith(LAB)
m, mv, gate, S = era(False); x = panel.load(["volume", "close"]); vw = m["value"] / x["volume"].where(x["volume"] > 0); bad = (vw / x["close"] - 1).abs() > .4; vw = (vw.where(~bad) * m["adj"]).where(m["traded"]); m["O"] = vw.where(vw.notna(), m["C"].where(m["traded"]))
mine = pd.read_csv(D / "trades.csv", parse_dates=["buy", "sell"]); mine["q"] = mine.buy.dt.to_period("Q"); L = []
for s, a, z in (("liq+mom", "2020-12-29", "2021-12-31"), ("forbank+mom", "2020-12-29", "2026-12-31")):
    r, T, _ = lib.book(m, S[s], n=10, every=400, start="2020-12-29", gate=gate(0)); T["q"] = T["in"].dt.to_period("Q"); T = T[(T.q.dt.year == 2021) if s == "liq+mom" else (T.q.dt.year > 2021)]; L.append(T)
L = pd.concat(L); L["code"] = L.code.str.replace("IDX:", ""); j = mine.merge(L, on=["q", "code"], how="outer", suffixes=("", "_lab"), indicator=True)
print("trades mine", len(mine), "lab", len(L), j._merge.value_counts().to_dict()); b = j[j._merge == "both"]; print("same trades: mean return mine %.4f lab %.4f, biggest gap %.3f" % (b.ret.mean(), b.ret_lab.mean(), (b.ret - b.ret_lab).abs().max())); print(b.assign(g=(b.ret - b.ret_lab)).sort_values("g", key=abs, ascending=False).head(5)[["q", "code", "ret", "ret_lab"]].to_string(index=False))
only = j[j._merge != "both"]; print("mine only sum %.2f lab only sum %.2f" % (j[j._merge == "left_only"].ret.sum(), j[j._merge == "right_only"].ret_lab.sum()))
for q, g in only.groupby("q"): print(q, "mine", [(c, round(v, 2)) for c, v in zip(g.code[g._merge == "left_only"], g.ret[g._merge == "left_only"])], "lab", [(c, round(v, 2)) for c, v in zip(g.code[g._merge == "right_only"], g.ret_lab[g._merge == "right_only"])])
