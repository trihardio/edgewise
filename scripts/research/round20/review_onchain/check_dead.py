import sys; sys.path.insert(0,"scripts/research/round20/review_onchain"); sys.dont_write_bytecode=True
from drain import *
from drain import SC
coins,q,u=load(); s,r,f,ok=market(coins); i=D.get_loc("2023-03-01")
last=pd.Series({c:SC[f"{c}USDT"].last_valid_index() for c in coins}); el=ok[i:].any(0)
print("eligible coins",int(el.sum()),"spot ended before Oct 2026",int((last[el]<pd.Timestamp("2026-10-01")).sum()))
print("largest daily moves used", np.sort(np.abs(np.where(ok,r,0)).ravel())[-6:].round(2), "share of eligible days with 0 return", round(float((r[i:][ok[i:]]==0).mean()),4))
print("funding missing on eligible days (to 29 Nov 2026)", round(float(1-(FU.reindex(columns=[perp_of(c) for c in coins]).to_numpy()[i:-22][ok[i:-22]]==FU.reindex(columns=[perp_of(c) for c in coins]).to_numpy()[i:-22][ok[i:-22]]).mean()),4))
