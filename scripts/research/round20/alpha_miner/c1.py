from am import *
r = {t: pd.read_parquet(ME / f"data/s5_{t}.parquet") for t in ("1_150", "2new_150")}
A = {"all_div300": r["1_150"]["div300 .2 5"], "all_div40": r["1_150"]["div40 .2 5"], "all_mean": r["1_150"].mean(axis=1), "new_div40": r["2new_150"]["div40 .2 5"], "new_mean": r["2new_150"].mean(axis=1)}
R19 = ME.parents[1] / "round19"
for k, f in {"flow_machine": "flowbook/returns_flow_machine.csv", "flow_v2": "flowbook/returns_flow_v2.csv", "ml_avg": "ml_crypto/returns_ml_average_gross1.csv", "picker": "ml_crypto/returns_ml_picker_average_gross1.csv"}.items():
    d = pd.read_csv(R19 / f); A[k] = pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None))
A = pd.DataFrame(A)["2022":"2026-11-30"]; print(A.corr().round(2).to_string()); print(((1 + A).resample("W").prod() - 1).corr().round(2).iloc[:5, 5:].to_string())
for k in A: s = stat(A[k].dropna()); print(k, {a: round(float(b), 2) for a, b in s.items()})
z = A.fillna(0) / A.std()
for m in (["flow_machine", "ml_avg"], ["flow_machine", "ml_avg", "all_mean"], ["flow_machine", "ml_avg", "new_mean"], ["flow_machine", "new_mean"], ["all_mean", "new_mean"], ["flow_machine", "ml_avg", "picker"], ["flow_machine", "ml_avg", "picker", "new_mean"]): print(m, round(z[m].mean(axis=1).pipe(lambda x: x.mean() / x.std() * 365**.5), 2))
X = np.column_stack([np.ones(len(z)), z[["flow_machine", "ml_avg"]]])
for k in ("all_mean", "all_div300", "new_mean", "new_div40"): b, *_ = np.linalg.lstsq(X, z[k], rcond=None); e = z[k] - X[:, 1:] @ b[1:]; print(k, "alpha left after flow machine and ML average: sharpe", round(e.mean() / e.std() * 365**.5, 2), "t", round(e.mean() / e.std() * len(e)**.5, 2))
