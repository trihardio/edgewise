"""The nine hourly IDX files: trades of hourly.py read by file, exit, gate and window, then one Rp 100 million account over both windows."""
import pickle

from hourly import EX, STEMS
from base import *  # noqa: F403

m = panel(); T = Table(m); D = {w: pickle.load(open(DATA / f"hourly_{w}.pkl", "rb")) for w in ("replay", "design")}; out = []
def line(t):  # noqa: E302
    if len(t) < 5: return dict(n=len(t))  # noqa: E701
    g = t.groupby("tin").ret.mean(); return dict(n=len(t), days=len(g), win=round(100 * (t.ret > 0).mean()), R=round(t.R.mean(), 2), avg=round(100 * t.ret.mean(), 2), t=round(g.mean() / g.std() * len(g) ** .5, 1))
for i, st in enumerate(STEMS):  # noqa: E305
    for e, ex in enumerate(EX):
        for gate in ("all", "bull", "S>1", "bull, S>1"):
            q = {w: d[(d.si == i) & (d.ex == e) & (d.cost == 1.) & (d.bull | ("bull" not in gate)) & ((d.S > 1) | ("S>1" not in gate))] for w, d in D.items()}; a, b = line(q["replay"]), line(q["design"]); s = []
            for w, st_, en in (("replay", "2020-05-29", "2023-01-06"), ("design", "2025-04-24", "2026-12-21")):
                s.append(account(T, q[w].drop(columns=["ex", "cost", "si"]), start=st_, seed=0)[:en])
            s = pd.concat(s); r = dict(file=st[13:], exit=ex, gate=gate, **{f"1:{k}": v for k, v in a.items()}, **{f"2:{k}": v for k, v in b.items()}, **stats(s)); out.append(r)
            if e == 0 and gate == "all":
                c = {w: line(d[(d.si == i) & (d.ex == 0) & (d.cost == 2.)]) for w, d in D.items()}; print(st[13:].ljust(26), "2020-22", a, "| 2025-26", b, "| account", stats(s), years(s), "| 2x costs R", c["replay"].get("R"), c["design"].get("R"), flush=True)
o = pd.DataFrame(out); o.to_csv(DATA / "hourly_grid.csv", index=False); pd.set_option("display.width", 250)
print("versions", len(o), "| positive R in both windows", int(((o["1:R"] > 0) & (o["2:R"] > 0)).sum()), "| and t over 1.5 in both", int(((o["1:t"] > 1.5) & (o["2:t"] > 1.5)).sum()))
print("mean R by exit", o.groupby("exit")[["1:R", "2:R", "cagr"]].mean().round(2).to_dict("index")); print("mean R by gate", o.groupby("gate")[["1:R", "2:R", "cagr"]].mean().round(2).to_dict("index"))
print(o[(o["1:R"] > 0) & (o["2:R"] > 0)].sort_values("sh", ascending=False).head(12)[["file", "exit", "gate", "1:n", "1:days", "1:R", "1:t", "2:n", "2:days", "2:R", "2:t", "cagr", "sh", "dd"]].to_string(index=False))
