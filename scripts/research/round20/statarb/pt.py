"""Print trials of a family compactly: pt.py family [columns of years]"""
import csv, sys
for x in csv.DictReader(open(__file__.replace("pt.py", "trials.csv"))):
    if x["family"] == sys.argv[1] and (len(sys.argv) < 3 or float(x["sharpe_net"]) > float(sys.argv[2])): print(x["version"][:34].ljust(26), x["gross_pct_yr"].rjust(6), x["net_pct_yr"].rjust(6), x["sharpe_net"].rjust(6), x["maxdd"].rjust(5), x["turnover_yr"].rjust(4), x["years"])
