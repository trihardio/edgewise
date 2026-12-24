from prep import *
days={"NQ":["2018-09-17","2019-06-17","2022-12-13","2023-03-14","2023-06-13","2023-09-12","2023-12-12","2024-03-12","2024-06-18","2024-09-17","2024-12-18","2025-03-19","2025-06-17","2025-09-17","2025-12-16","2026-03-17","2026-06-16","2026-09-15","2026-12-15"]}
for m in days:
    d=load(m); u=d.time
    lr=np.log(d.open/d.close.shift())*1e4
    for x in days[m]:
        a=pd.Timestamp(x,tz="America/New_York"); s=d[(d.ny>=a-pd.Timedelta(hours=8+48*(a.day_of_week==0)))&(d.ny<=a+pd.Timedelta(hours=16))].index
        t=lr[s].abs().sort_values(ascending=False).head(3)
        print(x,[(str(d.ny[i])[5:16],round(float(lr[i]),0)) for i in t.index])
