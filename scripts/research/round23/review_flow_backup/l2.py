"""Which members lack a Bybit value, and why?"""
from base import *
Q = D.parents[3] / "data/cache/round11_positioning"; inst = json.loads((Q / "bybit_instruments.json").read_text()) if (json := __import__("json")) else 0
print(type(inst), str(inst)[:300]); print((Q / "missing.jsonl").read_text()[:400])
new = pd.read_parquet(D.parent / "flow_backup/data/bybit_new.parquet"); print("new", new.shape, new.index[0], new.index[-1])
y0 = pd.DataFrame(Z["Y_ls"].astype(float), days, C); print("old panel last value day", y0.notna().any(axis=1)[::-1].idxmax()); n2 = new.copy(); n2.index = pd.DatetimeIndex(n2.index) - pd.Timedelta(days=1)
y = y0.combine_first(n2.reindex(index=days, columns=C).where(lambda v: v > 0)); np.save(D / "data/y_full.npy", y.to_numpy()); m = pd.DataFrame(M & CAN, days, C)
miss = m & y.isna(); late = days >= "2023-11-01"; k_ = miss[late].sum(); k_ = k_[k_ > 0].sort_values(ascending=False); print("coins ever missing", len(k_), "member days", int(k_.sum()))
some = y.notna().any(); print("never any value:", int((~some[k_.index]).sum()), "coins,", int(k_[~some[k_.index]].sum()), "days;", list(k_[~some[k_.index]].items())[:60])
part = k_[some[k_.index]]; print("some value:", len(part), [(c, int(v), str(y[c].first_valid_index())[:10], str(y[c].last_valid_index())[:10], str(m.index[miss[c]][0])[:10], str(m.index[miss[c]][-1])[:10]) for c, v in part.items()][:40])
