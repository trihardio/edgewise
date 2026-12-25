"""Pass and drop rules for every paper account, written before the results: pass_drop.csv.

The measure is what the account made above its market: X = return - beta x (index - bills) - bills. Beta is frozen here, from the reviewed file, and is 0 when the
book hardly follows its index (weekly correlation under 0.3) or trades coins without a lasting long side. Two worlds are played 6,000 times in blocks of 21 days of the reviewed
returns of December 2021 to November 2026, the same days for all accounts: PLANNED (mean = the round 22 portfolio's haircut of the reviewed mean) and NOTHING (mean 0
after costs, the friendliest book without an edge). Three looks: 31 March, 30 June and 31 December 2027.
  ends  at a look: X at or under the worst 2.5 / 5 / 10% of the planned world       keeps at a look: X at or over the best 1 / 3 / 10% of the world without an edge
  in between: stays on paper, no real money. When the last end line is above the last keep line, both become their middle.
A book is also ended by its own stop rule (halt), and no result counts until its replay agrees (0.3% of the account a month)."""
import env, json, os, sys
import numpy as np, pandas as pd
import accounts as ac
N, DAYS, BLOCK, HIST = 6000, (96, 187, 371), 21, int(os.environ.get("HIST", 1825))
TAG = "" if HIST == 1825 else f"_{HIST}"
END_Q, KEEP_Q = (.025, .05, .10), (.99, .97, .90)
D = env.HERE / "data"
books = pd.read_csv(ac.RS / "round22/portfolio/books.csv", index_col=0)
T = {t["rule"]: t for t in json.load(open(D / "tested.json"))}
IDX = pd.read_parquet(D / "index.parquet").ffill().asfreq("D").ffill().pct_change(fill_method=None)
IRX = pd.read_parquet(D / "irx.parquet")["irx"].asfreq("D").ffill() / 100 / 365.25
MARKET = {"us": "SPY", "idx": "^JKSE", "tw": "^TWII", "crypto": "BTC-USD", "mixed": "SPY"}
HAND = {"crypto-hlp-vault": .40, "us-pump-echo": .10, "crypto-weekend-snapback": .25}   # haircut where the portfolio lab gave none
# hlp: the card says 4 to 6% a year from here; pump echo: tested on 176 days; the weekend book: 0.7 years, as its later versions
CAP = {"crypto-hlp-vault": .05}
def block_days(rng):
    k = DAYS[-1] // BLOCK + 1
    u = rng.integers(0, HIST - BLOCK, (N, k))[:, :, None] + np.arange(BLOCK)
    return u.reshape(N, -1)[:, :DAYS[-1]]
def prepare():
    R, out = ac.load(), {}
    for k, r in R.items():
        if k == "crypto-hlp-vault": r = r["2025":]                       # its first two years were another vault: 52% a year
        ven = T[k]["venue"]; m = IDX[MARKET.get(ven, "SPY")]; bills = IRX if ven == "us" else 0 * IRX
        r = r[(r.index >= "2016") & (r.index <= "2026-12-21")].asfreq("D").fillna(0); m, bills = m.reindex(r.index).fillna(0), bills.reindex(r.index).ffill().fillna(0)
        w = pd.concat([r, m], axis=1).resample("W").sum(); c = w.corr().iloc[0, 1]; b = w.cov().iloc[0, 1] / w.iloc[:, 1].var()
        own = k in ("crypto-coin-rotation", "crypto-coin-rotation-trend", "crypto-calm-bulls") or ven != "crypto"
        b = b if own and abs(c) >= .3 else 0.0
        x = r - bills - b * (m - bills) if ven == "us" else r - b * m
        p = ac.A[k][2]; cut = HAND.get(k) or min(1.0, max(0.0, books.a[p] / books["mean"][p]))
        if p in books.index and k not in HAND and np.isfinite(books.c[p]): cut = min(cut, books.c[p] / books["mean"][p])
        yr = min(x.mean(), x[-HIST:].mean()) * 365.25; plan = cut * yr
        if k not in HAND: plan = min(plan, books.a[p] + (.03 if ven == "idx" else 0))      # the portfolio plan itself; rupiah books: 3 points for the rupiah it was counted without
        plan = min(plan, CAP.get(k, 9))
        out[k] = dict(x=x.to_numpy(np.float64)[-HIST:], beta=b, corr=c, tested=yr, plan=max(plan, 0.0), vol=x[-HIST:].std() * np.sqrt(365.25), cut=cut, plan_raw=plan)
    return out
def world(x, u, mean):
    """X at the three looks. The newest day is number 0; a short history is walked round again."""
    v = (x - x.mean() + mean / 365.25)[::-1]; return np.cumsum(v[u % len(v)], axis=1)[:, [d - 1 for d in DAYS]]
def judge(X, end, keep):
    res = np.zeros(len(X), int)                                    # -1 ended, 1 kept, 0 open
    for i in range(3):
        o = res == 0; res[o & (X[:, i] <= end[i])] = -1; res[o & (X[:, i] >= keep[i])] = 1
    return res
if __name__ == "__main__":
    B, rng = prepare(), np.random.default_rng(23); u = block_days(rng); rows, KEPT, X0, X1 = [], {}, {}, {}
    for k, b in B.items():
        a, z = world(b["x"], u, b["plan"]), world(b["x"], u, 0.0)
        end, keep = [np.quantile(a[:, i], END_Q[i]) for i in range(3)], [np.quantile(z[:, i], KEEP_Q[i]) for i in range(3)]
        if end[2] > keep[2]: end[2] = keep[2] = (end[2] + keep[2]) / 2
        jz, ja = judge(z, end, keep), judge(a, end, keep); KEPT[k], X0[k], X1[k] = jz == 1, z, a
        jt = judge(world(b["x"], u, b["tested"]), end, keep)
        rows.append(dict(account=k, ledger=ac.A[k][0], tier=T[k]["tier"], market=MARKET.get(T[k]["venue"]) if b["beta"] else "", beta=round(b["beta"], 2), tested_a_year=100 * b["tested"], planned_a_year=100 * b["plan"], swings_a_year=100 * b["vol"], stop_rule_fall=T[k]["halt"],
             **{f"ends_{d}": 100 * e for d, e in zip(("31mar27", "30jun27", "31dec27"), end)}, **{f"keeps_{d}": 100 * e for d, e in zip(("31mar27", "30jun27", "31dec27"), keep)},
             no_edge_keeps=100 * (jz == 1).mean(), no_edge_ends=100 * (jz == -1).mean(), planned_keeps=100 * (ja == 1).mean(), planned_ends=100 * (ja == -1).mean(), tested_keeps=100 * (jt == 1).mean(),
             years_to_know=(2.93 * b["vol"] / b["plan"]) ** 2 if b["plan"] > 0 else np.inf))
    t = pd.DataFrame(rows); t.round(2).to_csv(D / f"pass_drop_raw{TAG}.csv", index=False)
    pd.to_pickle((KEPT, X0, X1, {k: b["vol"] for k, b in B.items()}, u), D / f"worlds{TAG}.pkl")
    print(t[["account", "beta", "tested_a_year", "planned_a_year", "swings_a_year", "ends_31mar27", "keeps_31mar27", "ends_31dec27", "keeps_31dec27", "no_edge_keeps", "no_edge_ends", "planned_keeps", "planned_ends", "years_to_know"]].round(1).to_csv(sep=" ", index=False))
