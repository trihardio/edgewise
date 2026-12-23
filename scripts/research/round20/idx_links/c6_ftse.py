"""Unseen check: FTSE exits whose lists the Indonesian press printed in full (katadata, viva, bisnis). Same rule, no choice made here."""
from msci_book import *
F_ = {"2025-09-19": "BDMN BEST TEBE PSSI MTMH KKGI SMBR UCID", "2026-06-19": "DSSA DAAZ HILL MLIA GOTO NCKL DOID CNMA", "2026-09-18": "SILO BSDE BBYB BJBR BTPS LPKR LPPF MNCN PNLF SMRA SCMA ADHI ASSA ALII AGRO BVIC CASS CFIN BWPT CMNP WOOD DILD JKON OMED KEEN MAIN MFIN ABBA MSTI HEAL MLPL PBID PANS PNIN PTPP PRDA RALS ISSP TPMA", "2026-12-18": "BRIS MTEL TBIG MAPI TKIM MAYA IMAS MLBI SAME CLEO SSMS SGRO TMAS TSPC"}
p = load("2020-01-02"); idx, C, O, tk, v20, U = (p[x] for x in ("idx", "Cf", "O", "tick", "v20", "U")); tot = []
for d, s in F_.items():
    f = idx.searchsorted(pd.Timestamp(d), "right") - 1; js = [p["pos"][c] for c in s.split() if c in p["pos"]]; js = [j for j in js if v20[f - 1, j] >= 1e9]; o = [d, len(js)]; fall = 100 * np.mean([C[f, j] / C[f - 15, j] - 1 for j in js]) - 100 * np.nanmean(np.where(U[f], C[f] / C[f - 15] - 1, np.nan))
    for h in (1, 2, 3, 5):
        if f + h < len(idx): g = np.array([C[f + h, j] / C[f, j] - 1 for j in js]); net = np.array([(1 + x) * (1 - 2 * tk[f, j]) * .996 - 1 for x, j in zip(g, js)]); m = np.nanmean(np.where(U[f], C[f + h] / C[f] - 1, np.nan)); o.append(f"h{h} gross {100 * g.mean():+.1f} net {100 * net.mean():+.1f} mkt {100 * m:+.1f} win {100 * (net > 0).mean():.0f}")
        if h == 1: tot += list(net)
    print(*o, f"| fell {fall:+.1f}% against the market in the 15 sessions before")
print("all", len(tot), f"{100 * np.mean(tot):+.2f}%"); log("c6_ftse", 1, "FTSE exits 2025-26, unseen")
# session after the panel ends, from the exchange, for the December exits' second day
