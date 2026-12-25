"""What luck alone does to 68 accounts, and how much faster a group of accounts can be judged than one."""
import env, sys
import numpy as np, pandas as pd
import pass_drop as pd_
KEPT, X0, X1, VOL, u = pd.read_pickle(env.HERE / "data" / f"worlds{pd_.TAG}.pkl"); names = list(KEPT)
K = np.column_stack([KEPT[k] for k in names]); LOOK = ("31 Mar", "30 Jun", "31 Dec 2027")
q = lambda x, *p: " / ".join(f"{v:.1f}" for v in np.quantile(x, p))
print(f"{len(names)} accounts, none with an edge: kept by luck, middle case {np.median(K.sum(1)):.0f}, 1 in 20 at least {np.quantile(K.sum(1), .95):.0f}; at least one kept in {100*(K.sum(1)>0).mean():.0f}% of worlds")
for i, l in enumerate(LOOK):
    X = np.column_stack([X0[k][:, i] for k in names]) * 100; Y = np.column_stack([X1[k][:, i] for k in names]) * 100
    b = X.max(1); z = np.column_stack([X0[k][:, i] / VOL[k] for k in names]).max(1) / np.sqrt(pd_.DAYS[i] / 365.25)
    print(f"{l}: no edge at all: best of 68 shows (middle, 1 in 20) {q(b,.5,.95)}% ; its Sharpe {q(z*1,.5,.95)}; accounts in profit {q((X>0).sum(1),.05,.5,.95)} | all as planned: in profit {q((Y>0).sum(1),.05,.5,.95)}")
F = {"Coin flow (5)": ["crypto-flow-book-v2", "crypto-flow-machine", "crypto-flow-book-v2-ban", "crypto-miner-all", "crypto-ml-book"],
     "Lean (4)": [k for k in names if "lean" in k], "Learned coin picks (3)": ["crypto-winner-picker", "crypto-winner-picker-ban", "crypto-coin-pick-book"],
     "Coin event shorts (10)": ["crypto-listing-short-2", "crypto-unlock-jump-short", "crypto-venue-fade", "crypto-venue-fade-all", "crypto-upgrade-fade", "crypto-prize-fade", "crypto-kickoff-short", "crypto-reopen-fade", "crypto-team-fund-exit", "crypto-failed-bounce-short"],
     "Crash and weekend (6)": ["crypto-crash-net", "crypto-crash-net-all", "crypto-cascade-rebound", "crypto-weekend-snapback", "crypto-weekend-snapback-exits", "crypto-weekend-snapback-late"],
     "Jakarta (12)": [k for k in names if k.startswith("idx")], "US filings (4)": [k for k in names if "filing" in k], "US funds (3)": ["us-discount-snapback", "us-winter-shield", "us-snapback-shield"],
     "Taiwan (3)": [k for k in names if k.startswith("tw")], "All coin accounts": [k for k in names if k.startswith("crypto")], "All stock accounts": [k for k in names if not k.startswith(("crypto",))], "All 68": names,
     "The six of the plan": ["crypto-flow-book-v2-ban", "crypto-big-money-lean-ban", "crypto-lean-okx", "idx-vote-early", "idx-neural-three", "us-leveraged-engine-a", "us-filing-drift-fresh-hedged"]}
rows = []
for f, ks in F.items():
    # equal risk: each account's X divided by its own yearly swing, averaged, and brought back to 10% a year of swing
    a, z = (sum(X[k] / VOL[k] for k in ks) / len(ks) for X in (X1, X0)); s = .10 / (z[:, 2].std() / np.sqrt(pd_.DAYS[2] / 365.25)); a, z = a * s, z * s
    end, keep = [np.quantile(a[:, i], pd_.END_Q[i]) for i in range(3)], [np.quantile(z[:, i], pd_.KEEP_Q[i]) for i in range(3)]
    if end[2] > keep[2]: end[2] = keep[2] = (end[2] + keep[2]) / 2
    ja, jz = pd_.judge(a, end, keep), pd_.judge(z, end, keep); sr = a[:, 2].mean() / a[:, 2].std() / np.sqrt(pd_.DAYS[2] / 365.25)
    rows.append(dict(group=f, planned_sharpe=sr, years_to_know=(2.93 / sr) ** 2, planned_keeps=100 * (ja == 1).mean(), planned_ends=100 * (ja == -1).mean(), no_edge_keeps=100 * (jz == 1).mean(), no_edge_ends=100 * (jz == -1).mean(), scale_per_account=s / len(ks),
                     **{f"ends_{n}": 100 * e for n, e in zip(("31mar27", "30jun27", "31dec27"), end)}, **{f"keeps_{n}": 100 * e for n, e in zip(("31mar27", "30jun27", "31dec27"), keep)}, accounts=" ".join(ks)))
t = pd.DataFrame(rows); t.round(3).to_csv(env.HERE / f"group_rules{pd_.TAG}.csv", index=False); print(t.drop(columns=["accounts", "scale_per_account"]).round(1).to_csv(sep="|", index=False))
