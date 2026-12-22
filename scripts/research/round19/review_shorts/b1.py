import subprocess, sys
from unl import *
D = "/private/tmp/claude-501/s/212262796806/scratchpad/ea.git"
git = lambda *a: subprocess.run(["git", "--git-dir", D, *a], capture_output=True, text=True).stdout
print("last commit", git("log", "-1", "--format=%ad", "--date=iso").strip())
log, cur = {}, None
for l in git("log", "--format=@%ct", "--name-only", "--no-renames", "--", "protocols").splitlines():
    if l.startswith("@"): cur = int(l[1:])
    elif l.endswith(".ts"): log.setdefault(l, []).append(cur)
A = {l.split(",", 1)[1].strip(): int(l.split(",")[0]) for l in open(H.parent / "shorts/data/adapters.csv")}
bad = {f: (min(log[f]), A[f]) for f in A if f in log and min(log[f]) != A[f]}; print("adapter dates", len(A), "not in log", sum(f not in log for f in A), "differ from first commit", len(bad), list(bad.items())[:3])
r, w, pc = run(detail=True); used = [k for k in w if (w.loc["2022":, k] > 0).any()]
rev = {}
for f in log: rev.setdefault(norm(f.split("/")[-1][:-3]), f)
rows = []
for k in used:
    f = [x for x in rev if min(log[rev[x]]) // 86400 + 1 == pub[k]]
    names = [x for x in f if x in norm(k) or norm(k.split(":")[1].removesuffix("USDT")) in x] or f
    d = w.index[w[k] > 0]; a = d[0].timestamp(); t = log[rev[names[0]]]
    rows.append((k, rev[names[0]], str(pd.Timestamp(min(t), unit="s").date()), str(d[0].date()), len(d), sum(x > a for x in t), len(names), round(pc.loc["2022":, k].sum() * 100, 1)))
T = pd.DataFrame(rows, columns="key file first trade0 days edits_after amb pnl".split()).sort_values("pnl", ascending=False); T.to_csv(H / "data/unl_coins.csv", index=False)
print(T.to_string(index=False)[:3700])
