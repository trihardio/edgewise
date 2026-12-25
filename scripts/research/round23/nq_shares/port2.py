"""The share version in the whole account: day half on top of the US books, cut on days without margin room; the whole book with money of its own; and both at once."""
from port import *
L = Path(__file__).parent; R, R2, T, D = M.data(); E = sys.argv[1] if len(sys.argv) > 1 else "13500"
f = pd.read_csv(M.R22 / "review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv"); v = pd.Series(np.load(M.R22 / "review_us_books_2/data/fd1.npz")["l_vL"][-len(f):], pd.to_datetime(f.iloc[:, 0]))
print("days with a known margin load:", v.index[0].date(), v.index[-1].date(), len(v)); rd = lambda n: pd.read_csv(L / f"data/{n}.csv", index_col=0, parse_dates=True).ret; rows = []; notes = []
def put(x, n): p = L / f"data/tmp_{n}.csv"; x.index.name = "date"; x.rename("ret").to_csv(p); return p
for a, acc in ACC.items():
    w, m = plain_alloc(R, 2027, M.N6, *acc); used = w["engineA"] / m["us"] * .9 + w[M.FN] / m["us"] * v * .8; books = []
    for s in (.5, 1., 1.5, 2.):
        q = [rd(f"r_day_{E}{z}") for z in ("", "_x2")]; room = ((1 - used) / .30).clip(0, s).reindex(q[0].index).ffill().fillna(1.)          # 30%: the short side's rule, used for both sides
        n = f"day{s}"; R, R2, T, D = add(R, R2, T, D, n, put(q[0] * room, "1"), put(q[1] * room, "2"), True); books.append((f"day half on top, {s}x", [], {n: 1.})); notes.append(dict(account=a, size=s, cut_days=round(100 * float((room < s).mean()), 1), mean_size=round(float(room.mean()), 2), plan=round(100 * T.loc[n, "plan"], 1), tested=round(100 * T.loc[n, "mean"], 1)))
    R, R2, T, D = add(R, R2, T, D, "nq_all", L / f"data/r_both_{E}.csv", L / f"data/r_both_{E}_x2.csv", False)
    R, R2, T, D = add(R, R2, T, D, "nq_night", L / f"data/r_night_{E}.csv", L / f"data/r_night_{E}_x2.csv", False)
    books += [("whole book, own money", ["nq_all"], {}), ("night half own money, day half on top", ["nq_night"], {"day1.0": 1.})]
    t, _ = compare(books, R, R2, T, D, (1.,), {a: acc}); rows.append(t)
t = pd.concat(rows); t.to_csv(L / f"data/port_{E}.csv", index=False); print(pd.DataFrame(notes).to_string(index=False)); print(t.drop(columns=["wm", "exbest", "glo", "ghi"]).to_string(index=False)); print(T.loc["nq_all", ["mean", "vol", "a", "b", "plan"]].astype(float).round(3).to_dict())
