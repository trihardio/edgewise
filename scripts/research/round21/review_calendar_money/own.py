import rebuild as b
b.OWN=0
p,r,idx,cal,au=b.load(); rf=b.rf_daily(idx); S=b.signals(cal,au); n=len(idx); R=r.values; F=rf.values; m=idx.year>=2008
w=b.target(S,b.pick(b.ver_ret(S[:n],R,F),rf,idx),idx); x,_=b.account(w[m],R[m],F[m]); print('own cash earns bills while short',b.stats(b.pd.Series(x,idx[m]),rf[m]))
k=idx.year>=2022; print('bills 2022-26 %/yr',((1+F[k]).prod()**(252/k.sum())-1)*100)
