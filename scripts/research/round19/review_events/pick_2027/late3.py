from picks_v import *
g=("UB",3,True,True,False); a=("UBC",14,True,True,False)
for sh in (0,1,3,6,12,24):
    E=full(sh); b=[]
    for q in (g,a):
        x=book(E,q[1],q[2],q[3],q[4],q[0])[0]; b.append((st(x["2022":]),st(x["2025":])))
    print(sh,b)
