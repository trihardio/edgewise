"""coin_desk on paper: the live code on the reviewers' data, and the test's fixture.
Run from the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round23/wire_coin_desk.py"""
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round23/review_costs_crypto")]
import lib23 as v

from lemma.forwardtest import coin_desk as cd
from lemma.forwardtest import flow_book as fb

START, END, NOV = "2024-07-01", "2026-12-22", "2026-11-30"
KEYS = ("ttp", "tta", "ls")
days, C = v.days, v.C

# the leans: his panel's row t is the value of day t-1, so mine are shifted the same way
s0 = days.get_loc(pd.Timestamp("2023-10-15"))
val = lambda e, a, b: {k: pd.DataFrame(v.L.Z[f"{e}_{k}"].astype("float64")).shift(1).iloc[a:b].reset_index(drop=True) for k in KEYS}
his = ((v.W0["BG"] + v.W0["Gx"]) / 2).astype(float)
mine = cd.leans(val("B", s0, None), val("G", s0, None), v.L.M[s0:], v.W0["on"][s0:], v.CAN[s0:])
gap = np.abs(mine - his[s0:]).sum(1)
print("leans: my weights less his, share of the account by day: largest", round(gap.max(), 6), "days that differ", int((gap > 1e-6).sum()), "of", len(gap),
      "the last", days[s0 + np.flatnonzero(gap > 1e-6)[-1]].date())

# the sum with the list
FLOW = v.flow()
NET = cd.FLOW * v.ban(FLOW, v.bad) + cd.LEAN * v.ban(his, v.bad)
at = days.get_loc(pd.Timestamp(START))
worst = 0.0
for t in range(at, len(days) - 1, 7):
    w = cd.add(pd.Series(FLOW[t], C), pd.Series(his[t], C), {C[j] for j in np.flatnonzero(v.bad[t])}).reindex(C).fillna(0)
    worst = max(worst, float(np.abs(w.to_numpy() - NET[t]).sum()))
print("the two books added up, every 7th day: largest difference", round(worst, 6))

# the whole account, day by day, through the live rebalance. A coin that cannot trade that day has no weight, as in his
cost = np.array([fb.side_cost(s) for s in C])
assert np.allclose(cost, v.CLOW), "the paper broker's costs are not his cheap-memecoin costs"
mid, _ = v.L.prices(hour=0)
close = pd.DataFrame(np.where(v.CAN, mid, np.nan)).shift(1)
SW0 = close.rolling(cd.DAYS, min_periods=10).std().clip(cd.LOW, cd.HIGH).fillna(cd.UNKNOWN).to_numpy()   # as here: closes of 00:00
q = pd.read_csv(ROOT / "scripts/research/round18/review_gap/cache/dtb3.csv")
q = pd.Series(pd.to_numeric(q.DTB3, errors="coerce").to_numpy(), pd.to_datetime(q.observation_date).astype("datetime64[ns]")).dropna() / 100
BILL = (365 * q / (360 - 91 * q)).reindex(pd.date_range(q.index[0], END)).ffill().shift(2).reindex(days).ffill().to_numpy() / 365


def account(sw, bill, k=1.0):
    L, px, paid_at = copy.deepcopy(cd.BLANK), dict.fromkeys(C, 1.0), {}
    side, cd.fb.side_cost = fb.side_cost, lambda s: k * SIDE[s]
    wire, cd.WIRE = cd.WIRE, cd.WIRE if bill.any() else 0.0
    halt, cd.HALT = cd.HALT, 100.0
    a, b = at, days.get_loc(pd.Timestamp(END)) + 1
    for t in range(a, b + 1):
        now = (days[min(t, len(days) - 1)] + pd.Timedelta(days=max(0, t - len(days) + 1), hours=4, minutes=5)).timestamp()
        w = pd.Series(np.where(v.CAN[t], NET[t], 0) if t < b else np.zeros(len(C)), C)
        stamps = {s: [{"fundingTime": (now - 1) * 1000, "fundingRate": v.F[t - 1][j], "markPrice": paid_at[s]}] for j, s in enumerate(C)} if t > a else {}
        cd.rebalance(L, w[w != 0], pd.Series(sw[t if t < b else t - 1], C), px, stamps, bill[t if t < b else t - 1], now)
        paid_at = px
        if t < b:
            px = {s: p * (1 + float(v.R1[t][j])) for j, (s, p) in enumerate(px.items())}
    cd.fb.side_cost, cd.WIRE, cd.HALT = side, wire, halt
    d = L["days"]   # his day t holds that day's cost and the move to the next trade
    e = np.array([fb.EQUITY0, *(x["equity"] + x["cost"] for x in d[1:])])
    return pd.Series(e[1:] / e[:-1] - 1, days[a:b]), L


SIDE = {s: fb.side_cost(s) for s in C}
none = np.zeros(len(days))
ref = v.acct(NET, "gap", .05, v.CLOW, start=START, end=END).ret
for name, sw, bill, k in (("his swing, no bills", v.SW, none, 1), ("swing of the daily closes, no bills", SW0, none, 1), ("as it runs, with bills", SW0, BILL, 1),
                          ("as it runs, with bills, double costs", SW0, BILL, 2)):
    x, L = account(sw, bill, k)
    print(f"{name}: {v.S(x)} to November {v.S(x[:NOV])} | by day against his: largest {np.abs(x - ref).max():.6f} corr {np.corrcoef(x, ref)[0, 1]:.5f}",
          v.Y(x), "interest", round(L["interest"]), "emergencies", L["emergencies"])
print("his own:", v.S(ref), "to November", v.S(ref[:NOV]), v.Y(ref))

# fixture: 40 days, the coins that were members or in Flow
a = days.get_loc(pd.Timestamp("2026-10-20"))
b = a + 40
c = np.flatnonzero(v.L.M[a:b].any(0) | (np.abs(FLOW[a:b]).sum(0) > 0))
r = v.acct(np.where(np.arange(len(days))[:, None] >= a, NET, 0), "gap", .05, v.CLOW, start=days[a], end=days[b - 1])
part = {f"{e}_{k}": x.iloc[:, c].to_numpy("float32") for e in "BG" for k, x in val(e, a, b).items()}
v.L.M, v.L.CAN, v.L.n, v.L.k = v.L.M[a:b][:, c], v.CAN[a:b][:, c], b - a, len(c)
v.L.val = lambda key, late=0: np.log(pd.DataFrame(part[key].astype("float64")))
on = v.W0["on"][a:b][:, c]
fb_, fg = v.L.facts("B"), v.L.facts("G")
lean = (v.L.all243({k: v.L.rk(fb_[k] + fg[k]) for k in fb_}) + v.L.all243(v.L.facts("G", on))) / 2
pick = [10, 25, 39]
out = ROOT / "tests/fixtures/round23/coin_desk.npz"
np.savez_compressed(out, coins=np.array([C[j] for j in c]), member=v.L.M, on=on, can=v.L.CAN, bad=v.bad[a:b][:, c], days=pick, lean=lean[pick].astype("float32"),
                    flow=FLOW[a:b][:, c].astype("float32"), his_lean=his[a:b][:, c].astype("float32"), net=NET[a:b][:, c].astype("float32"),
                    swing=v.SW[a:b][:, c].astype("float32"), move=v.R1[a:b][:, c].astype("float32"), fund=v.F[a:b][:, c].astype("float32"),
                    ret=r.ret.to_numpy(), cost=r.cost.to_numpy(), **part)
print("fixture", out.stat().st_size, "bytes", len(c), "coins, return of the 40 days", round(100 * float((1 + r.ret).prod() - 1), 2))
