"""The paper account replayed under other house rules, in account money (ledger P&L, not re-simulated, unless noted)."""
import json; from slice import *
d = json.load(open("data/paper_snapshot.json")); raw = {x["id"]: x for x in d["trades"]}
miss = t.id.map(lambda i: str((raw[i].get("setup") or {}).get("missing")))
c, i = t[t.mkt == "crypto"], t[t.mkt == "idx"]
print("crypto net %.0f gross %.0f fees %.0f funding %.0f" % (c.pnl.sum(), c.gross.sum(), c.fee.sum(), c.funding.sum()))
print("IDX net %.0f gross %.0f fees %.0f; near-miss %d of %d; missing the breadth/regime line %d" % (i.pnl.sum(), i.gross.sum(), i.fee.sum(), (i.fired == False).sum(), len(i), miss[i.index].str.contains("breadth|regime").sum()))
bear = c.alts.eq("bear"); L = c.side == "long"
print("crypto: longs opened while the bot itself said alts bear: n %d pnl %.0f; shorts then: n %d pnl %.0f" % ((bear & L).sum(), c.pnl[bear & L].sum(), (bear & ~L).sum(), c.pnl[bear & ~L].sum()))
print("without them the account is", round(c.pnl[~(bear & L)].sum()))
lim = c.type == "limit"; print("maker 2 bps on limit entries and targets saves", round((c["not"][lim].sum() + c["not"][c.reason == "target"].sum()) * 3e-4))
for m, x in (("crypto", c), ("idx", i)):
    k = x.groupby("day").pnl.agg(["sum", "size"]); top = k.sort_values("size").tail(3); print(m, "busiest days", {str(a): (int(n), round(p)) for a, p, n in top.itertuples()}, "worst day", round(k["sum"].min()))
    eq = x.risk.median(); print("  equal risk (median) total", round((x.pnl / x.risk * eq).sum()), "| R total", round((x.pnl / x.risk).sum(), 1), "| avg R", round(x.r.mean(), 3))
sp = pd.cut(c.stop_pct, [0, 1, 2, 4, 8, 50]); print(c.groupby(sp, observed=True).agg(n=("r", "size"), R=("r", "mean"), feeR=("fee", lambda f: (f / c.risk[f.index]).mean()), pnl=("pnl", "sum")).round(3).to_string())
print("hold hours median", c.groupby("kind").hold_h.median().round(1).to_dict())
from replay import bars
pos = pd.read_csv("data/positions.csv"); pc = pos[pos.mkt == "crypto"]; u = 0
for p in pc.itertuples():
    B = bars(p.sym); 
    if B is not None: u += (1 if p.side == "long" else -1) * (B[-1, 4] - p.entry) * p.qty
print("open crypto positions at last 1m bar kept (about 10 days after entry, or 21 Dec):", round(u), "on", len(pc))
