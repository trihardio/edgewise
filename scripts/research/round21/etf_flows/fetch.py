import sys; sys.path.insert(0,"scripts/research/round20"); from net import get
print(get("https://accounts.profunds.com/etfdata/historical_nav.csv","scripts/research/round21/etf_flows/data/historical_nav.csv",timeout=120))
