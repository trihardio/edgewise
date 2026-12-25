"""LSE Data minutes 08:00-10:30 New York for the trades since 2017 (and the mornings that opened 5 to 10% lower): was the opening there, and does a decision on the pre-market price work? -> data/min.parquet"""
import sys, time; from core import *
sys.path.insert(0, str(RS.parents[1] / "src")); from lemma.data import lse
a = pd.read_parquet(ME / "data/tr_w.parquet"); a = a[(a.k >= np.searchsorted(days, np.datetime64("2017-01-01"))) & (YS[a.j] != "")]; a["c"] = (a.ret * a["size"]).abs()
g = pd.read_parquet(ME / "data/evA.parquet"); near = g[g.clean & g.gap.between(-.1, -.05) & (g.p0 >= 1) & g.mc.between(2e7, 2e9) & (g.dv >= 3e5) & (g.fee <= .5) & (g.k >= np.searchsorted(days, np.datetime64("2017-01-01"))) & (YS[g.j] != "")]
print("trades", len(a), "near", len(near), flush=True)
rng = np.random.default_rng(1); top = a.sort_values("c").tail(40); rest = a.drop(top.index).sample(frac=1, random_state=1); near = near.sample(frac=1, random_state=1).iloc[:120]
Q = [(j, k, "top") for j, k in zip(top.j, top.k)] + [x for p in zip([(j, k, "t") for j, k in zip(rest.j, rest.k)], [(j, k, "n") for j, k in zip(near.j, near.k)] + [None] * len(rest)) for x in p if x]
rows = []; f = ME / "data/min.parquet"; miss = 0; t0 = time.time()
for q, (j, k, kind) in enumerate(Q):
    if time.time() - t0 > 40 * 60: break
    s = YS[j]; day = pd.Timestamp(days[k]); u = lambda h: pd.Timestamp(f"{day.date()} {h}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"); x = None
    for n in range(20):
        try: x = lse._lse_bars(("us_stocks", s), f"NASDAQ:{s}", "1m", u("08:00"), u("10:30"), 200); break
        except Exception as e:
            if "calls a minute" in str(e) or "429" in str(e): time.sleep(10); continue
            miss += 1; break
    time.sleep(1.1)
    if x is not None: x = x.reset_index(); x["j"], x["k"], x["kind"] = j, k, kind; rows.append(x)
    if q % 40 == 39 and rows: pd.concat(rows).to_parquet(f); print(q + 1, len(rows), "missing", miss, sum(map(len, rows)), "rows", flush=True)
pd.concat(rows).to_parquet(f); print("done", len(rows), miss)
