"""Returns of Insider Scorecard with and without the evening purchase, 2024-01 to 2026-03 (the months with minute bars), and its trading statistics."""
from us import *
k=np.load(D/"ah_book_2024-01_2026-03.npz"); m=k["m"]
for nm,q in (("insider_evening_2024_2026","ins"),("insider_today_2024_2026","bi")):
    r=k[q]; pd.DataFrame({"date":days[m],"ret":r[m]}).to_csv(ME/f"returns_{nm}.csv",index=False); s=stats(r,"2024-01-01","2026-04-01"); print(nm,m.sum(),"days",round(s["cagr"],1),round(s["sh"],2),"over bills",round(s["sx"],2),"fall",round(s["dd"],1),"without best year",round(s["wo"],1),"green",np.round(s["green"],1),s["years"])
