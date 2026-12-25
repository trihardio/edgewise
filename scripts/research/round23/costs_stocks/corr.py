"""Daily correlation of both forms of Neural Three with both forms of the Vote Book, same engine."""
from ix import *
z = np.load(ME / "data/final_idx.npz"); a = {"vote live": run(W("vote"), .01)["ret"], "vote edge": z["vote_book_trade_to_edge|1"], "three live": run(W("three"), .02, rt=0 * rate, cmax=1 / 3 + 1e-9)["ret"], "three averaged": z["neural_three_averaged|1"]}; print(pd.DataFrame({k: v[i0] for k, v in a.items()}).corr().round(2).to_string())
