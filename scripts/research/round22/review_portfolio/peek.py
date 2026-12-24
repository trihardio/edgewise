import pandas as pd
RS="scripts/research/"
for f in ["round21/review_portfolio/Rc.parquet","round22/portfolio/data/pairs_lean.parquet","round22/portfolio/data/pairs_idx.parquet","round22/portfolio/data/R.parquet"]:
    d=pd.read_parquet(RS+f); print(f,d.shape,d.index[0],d.index[-1]); c=[x for x in ("flowc","flow2","flow1","lean","lean_two","lean_old","lean_hist","vote_new1","three_new","engineA","fresh_d","fast_d") if x in d]
    for x in c: s=d[x].dropna(); print("  ",x,len(s),s.index[0].date(),s.index[-1].date(),round(s.mean()*365*100,1),"min",round(s.min(),3),"zeros",round((s==0).mean(),2))
for f in ["round19/review_us_leverage/data/A_like_for_like.csv","round22/review_us_dead/returns_filing_drift_fresh_hedged_dead_in.csv","round22/review_coin_books_2/returns_lean_two_accounts_in_one_all_coins.csv","round22/review_idx_books_2/returns_repaired_vote_book_sooner.csv","round22/review_idx_books_2/returns_repaired_neural_three_five_days.csv","round22/portfolio/returns_steady.csv"]:
    try: d=pd.read_csv(RS+f)
    except Exception as e: print(f,e); continue
    print(f,d.shape); print(d.iloc[[0,-1]].to_string())
