from acct import *
R, R2 = load(), load(2); pd.options.display.width = 200
print("PLAN MEANS"); p = plan(R); r = R["2022":END]; print(pd.DataFrame(dict(tested22=r.mean() * 365, full=R[:END].mean() * 365, plan=p, half=plan(R, True))).mul(100).round(1).T.to_string())
rows = []
for mn, menu in (("FULL", FULL), ("HOT", HOT)):
    for how in "EQ":
        for f in (1, 1.5, 2, 3, 4, 5):
            for vt in (None, 1., 1.5):
                x, W = chain2(R, menu, f, how, vt=vt); s = summ(x); s2 = stat(chain2(R2, menu, f, how, vt=vt)[0])["yr"]; rows.append(dict(menu=mn, how=how, f=f, vt=vt or 0, L=round(np.mean([w.sum() for w in W.values()]), 2), **s, x2=round(s2, 1)))
T = pd.DataFrame(rows); T.to_csv(H / "trials2.csv", index=False); print(T[T.vt == 0].to_string(index=False)); v = T.pivot_table(index=["menu", "how", "f"], columns="vt", values=["yr", "sr", "dd"]); print(v.round(2).to_string())
for mn, menu in (("FULL", FULL), ("HOT", HOT)):
    W = {y: weights(R, y, menu)[0] for y in range(2022, 2028)}; print((100 * pd.DataFrame(W)).fillna(0).round(1).to_string()); print(pd.DataFrame({y: weights(R, y, menu)[1] for y in range(2022, 2028)}).round(2).to_string())
