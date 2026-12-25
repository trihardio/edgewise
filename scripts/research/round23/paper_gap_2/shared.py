"""How much of the coin accounts' loss since 22 December is one shared bet?  From hourly.parquet: the first common factor of the books' hourly results."""
import env, numpy as np, pandas as pd
P = pd.read_parquet(env.HERE / "data" / "hourly.parquet")
for names, start in ((["flow_book", "flow_v2", "flow_machine", "ml_book", "ml_picker"], "2026-12-22 16:00"), (["flow_book", "flow_v2", "flow_machine", "ml_book", "ml_picker", "miner_all", "unlock_short"], "2026-12-23 15:00"),
                     (["flow_book", "flow_v2", "flow_machine", "ml_book", "ml_picker", "miner_all", "unlock_short", "big_money_lean", "venue_fade"], "2026-12-24 05:00")):
    Q = P.loc[start:, names].dropna(); Z = Q - Q.mean(); w, v = np.linalg.eigh(np.corrcoef(Z.T)); f = v[:, -1] * np.sign(v[:, -1].sum()); pc = (Q / Q.std()) @ f
    b = {n: np.polyfit(pc - pc.mean(), Z[n], 1)[0] for n in names}; share = {n: b[n] * pc.sum() for n in names}; tot = Q.sum()
    C = Q.corr().to_numpy()[np.triu_indices(len(names), 1)]
    print(start, len(Q), "hours,", len(names), f"books: correlation {C.mean():.2f}, first factor {100*w[-1]/len(names):.0f}% of swings, independent bets {len(names)**2/(w**2).sum():.1f}; price result {tot.sum()*1000:.0f}$, of it the shared factor {sum(share.values())*1000:.0f}$ ({100*sum(share.values())/tot.sum():.0f}%)")
    print("   ", " ".join(f"{n}:{tot[n]*1000:.0f}/{share[n]*1000:.0f}" for n in names))
