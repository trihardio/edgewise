import env, pandas as pd
d = pd.read_parquet(env.HERE / "data/index.parquet"); print(d["2026-11-28":].round(0).to_csv(sep=" ")); 
import accounts as ac; R = ac.load()
x = pd.DataFrame({k: 100 * R[k]["2026-12-01":] for k in ("crypto-small-coin-carry", "crypto-winner-picker", "idx-neural-rank", "idx-52w-leaders", "idx-vote-book")}); print(x.round(2).to_csv(sep=" "))
r = R["crypto-small-coin-carry"]; m = (1 + r).resample("ME").prod() - 1; print("carry worst months", (100 * m).nsmallest(5).round(2).to_dict()); print((100 * m).tail(12).round(2).to_dict())
