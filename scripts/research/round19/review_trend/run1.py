from rot import *
R = np.load(H / "data/grid.npz")["R"]; a0 = ybounds(2020)[0]
r, e, tv, picks, WW = chain(R); np.savez(H / "data/chain.npz", r=r, e=e, tv=tv, WW=WW.astype(np.float32))
print("mine", stats(r, dates[a0:]), "expo", round(e.mean(), 3), "turnover/day", round(tv.mean(), 3))
print("2x cost", stats(chain(R, cost=2 * COST)[0], dates[a0:]))
x = pd.read_csv(H.parent / "trend/returns_rotation.csv", parse_dates=["date"]).set_index("date").ret
m = pd.Series(r, dates[a0:]); m.rename("ret").to_csv(H / "returns_rotation_rebuilt.csv", index_label="date"); print("lab", stats(x.to_numpy(), x.index), "corr", round(m.corr(x), 4))
d = (m - x).abs().sort_values(ascending=False); print(pd.DataFrame({"mine": m, "lab": x}).loc[d.index[:8]].round(3))
for y in picks: print(y, [tuple(VERS[j].values()) for j in picks[y][:4]])
