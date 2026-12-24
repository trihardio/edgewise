"""Unlock Jump Short: the one version picked each January (what the live account trades) against the average of all 80.  The round 19 reviewer's engine, read only."""
import sys, time, pathlib; sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; RS = HERE.parents[2] / "round19/review_shorts"; sys.path.insert(0, str(RS))
from b2 import *
(HERE / "data").mkdir(exist_ok=True); t0 = time.time()
def table(**k): return {g: run(*g[:3], hedge_=g[3], **k) for g in Gd}
def mean(res): return sum(v["2022":] for v in res.values()) / len(res)
A = table(); print("80 runs take", round(time.time() - t0), "s"); one, pk = roll(A); avg = mean(A); live = A[(30, .2, 30, "alt")]["2022":]
p("picked each January", one); p("live version all years", live); p("average of 80", avg); print(pk)
d = avg - one * avg.std() / one.std(); print("difference at equal risk by year", (100 * d.groupby(d.index.year).sum()).round(1).to_dict(), "t", round(float(d.mean() / d.std() * len(d) ** .5), 2))
s = pd.Series({g: float(stats(v["2022":])["sharpe"]) for g, v in A.items()}); print("Sharpe of the 80 since 2022", s.quantile([0, .25, .5, .75, 1]).round(2).tolist(), "above 0:", int((s > 0).sum())); print({i: s.groupby([g[i] for g in s.index]).mean().round(2).to_dict() for i in range(4)})
p("average, 2x costs", mean(table(slip=2.))); p("average, 1 day late", mean(table(delay=1))); p("average, coins over 10m", mean(table(minq=1e7)))
D = [run(*g[:3], hedge_=g[3], detail=True)[2]["2022":] for g in Gd[::4]]; pc = (sum(D) / len(D)).sum(); pc = pc[pc != 0].sort_values(ascending=False); print("coins", len(pc), "won", int((pc > 0).sum()), "best", pc.head(5).round(3).to_dict(), "worst", pc.tail(3).round(3).to_dict())
p("average without its best 5 coins", mean(table(keep=[k for k in S if k not in pc.index[:5]])))
rng = np.random.default_rng(22); z = []
while time.time() - t0 < 1500 and len(z) < 60:
    sh = int(rng.integers(60, 400)) * (1 if rng.random() < .5 else -1); s2 = S.copy(); s2.index = s2.index + sh; z.append(float(stats(sum(run(*g[:3], hedge_=g[3], S=s2)["2022":] for g in Gd[::4]) / len(Gd[::4]))["sharpe"]))
sub = float(stats(sum(A[g]["2022":] for g in Gd[::4]) / len(Gd[::4]))["sharpe"]); z = np.array(z); print("schedules shifted 60 to 400 days,", len(z), "runs of a 20-version average: mean", z.mean().round(2), "95th", np.percentile(z, 95).round(2), "real", round(sub, 2), "beaten by", round(float((z >= sub).mean()), 3))
w = (1 + avg).groupby(pd.Grouper(freq="W")).prod() - 1; m = (1 + avg).groupby(pd.Grouper(freq="ME")).prod() - 1; print("green days", round(100 * float((avg[avg != 0] > 0).mean()), 1), "weeks", round(100 * float((w[w != 0] > 0).mean()), 1), "months", round(100 * float((m[m != 0] > 0).mean()), 1), "worst day", round(100 * float(avg.min()), 2), avg.idxmin().date())
avg.index.name = "date"; avg.rename("ret").round(8).to_csv(HERE.parent / "returns_unlock_short_average.csv"); pd.DataFrame({"one": one, "avg": avg, "live": live}).to_csv(HERE / "data/series.csv")
