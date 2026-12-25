"""More phrases of drug news in 8-Ks (press releases attached), SEC full-text search -> data/fts/<name>_<year>.parquet"""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_text")); import fts
fts.D = H / "data/fts"; fts.D.mkdir(parents=True, exist_ok=True)
L = [("fail1", '"did not meet its primary" OR "did not meet the primary" OR "failed to meet the primary" OR "failed to meet its primary" OR "did not achieve the primary" OR "did not achieve its primary" OR "missed the primary endpoint"', "8-K"),
     ("fail2", '"did not reach statistical significance" OR "was not statistically significant" OR "did not demonstrate a statistically significant" OR "not achieve statistical significance" OR "did not show a statistically significant"', "8-K"),
     ("stop1", '"discontinue development" OR "discontinue the development" OR "discontinuing development" OR "discontinue further development" OR "discontinue the trial" OR "discontinue the study" OR "discontinued the trial" OR "terminate the study"', "8-K"),
     ("futil", '"futility"', "8-K"),
     ("crl2", '"received a complete response letter" OR "issued a complete response letter" OR "receipt of a complete response letter" OR "received a complete response" OR "issued a complete response"', "8-K"),
     ("hold2", '"placed on clinical hold" OR "clinical hold on" OR "full clinical hold" OR "partial clinical hold"', "8-K"),
     ("adcom", '"advisory committee voted"', "8-K"),
     ("appr2", '"FDA approves" OR "FDA approval of" OR "FDA has approved" OR "(FDA) has approved" OR "(FDA) approved" OR "announces FDA approval" OR "receives FDA approval"', "8-K")]
for n, q, f in L:
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    fts.pull(n, q, f, 2010, 2026)
