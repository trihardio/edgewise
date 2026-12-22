import pandas as pd, sys
D = pd.read_csv(sys.argv[1]); D = D[D.rule == sys.argv[2]] if len(sys.argv) > 2 else D
print(D["layer cagr sh dd mr rw win n_yr tot expo d_odd d_even beat beatC".split()].round(2).to_string(index=False))
