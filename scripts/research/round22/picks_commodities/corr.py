"""Correlation of the two claims with the books named in the report, how often luck does as well in China, and both at double costs."""
from final import *
if __name__ == "__main__":
    a, c = (pd.read_csv(Path(__file__).parent / f"returns_{n}.csv", index_col=0, parse_dates=True).iloc[:, 0] for n in ("west_mix_no_curve", "china_picks"))
    for p in ("round19/macro/returns_trend_carry_1x.csv", "round21/physical_weekly/returns_grain_flow.csv", "round21/physical_weekly/returns_farm_suppliers.csv", "round20/macro_new/returns_physical_book.csv", "round20/macro_new/returns_export_crops.csv"):
        b = pd.read_csv(RS / p, index_col=0, parse_dates=True).iloc[:, 0]; j = pd.concat([a, c, b], axis=1).set_axis(["mix", "china", "b"], axis=1); w = j.resample("W").sum(min_count=3); print(p.split("returns_")[1], "daily / weekly with the mix", round(j.mix.corr(j.b), 2), round(w.mix.corr(w.b), 2), "with China", round(j.china.corr(j.b), 2), round(w.china.corr(w.b), 2))
    j = pd.concat([a, c], axis=1).set_axis(["mix", "china"], axis=1)["2019-06":]; w = j.resample("W").sum(); print("mix and China", round(j.mix.corr(j.china), 2), round(w.mix.corr(w.china), 2))
    z = Z.cn_panel(); q = pd.read_pickle(D / "cn_chain.pkl")["all", "best third"][0]; real = sr(c); rng = np.random.default_rng(9); x = []; y = []; ok = z["ok"].reindex(q.index)[q.columns]
    for i in range(300): p = rng.permutation(q.shape[1]); x.append(sr(live(Z.cn_run(q.iloc[:, p].set_axis(q.columns, axis=1).where(ok, 0), z, 1)))); n = int(rng.integers(120, 900)); y.append(sr(Z.cn_run(q.shift(n).fillna(0).where(ok, 0), z, 1).iloc[n + 20:]))
    print("China real", round(real, 2), "luck as good: wrong products", round(100 * np.mean(np.array(x) >= real), 1), "%, late signals", round(100 * np.mean(np.array(y) >= real), 1), "%")
