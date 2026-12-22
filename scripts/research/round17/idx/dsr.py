"""Deflated Sharpe of the design book against the number of versions logged (Bailey and Lopez de Prado 2014)."""
import csv,numpy as np,pandas as pd
from scipy.stats import norm,skew,kurtosis
e=pd.read_parquet("cache/design_eq.parquet")["eq"]; r=e.pct_change().dropna(); sr=r.mean()/r.std(); n=len(r)
sh=np.array([float(x[-2]) for x in list(csv.reader(open("versions.csv")))[1:]]); N=len(sh); s=np.nanstd(sh)/243**.5; g=.5772
sr0=s*((1-g)*norm.ppf(1-1/N)+g*norm.ppf(1-1/(N*np.e))); 
psr=lambda b:norm.cdf((sr-b)*np.sqrt(n-1)/np.sqrt(1-skew(r)*sr+(kurtosis(r,fisher=False)-1)/4*sr**2))
print("versions",N,"sd of their Sharpes",round(np.nanstd(sh),2),"best-of-N bar (annual)",round(sr0*243**.5,2),"design Sharpe",round(sr*243**.5,2),"DSR",round(psr(sr0),4),"DSR if the spread of a true null is 1/sqrt(years)=0.26:",round(psr(.26/243**.5*((1-g)*norm.ppf(1-1/N)+g*norm.ppf(1-1/(N*np.e)))),4))
