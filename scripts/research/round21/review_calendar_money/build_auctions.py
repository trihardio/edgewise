import os, pandas as pd, xml.etree.ElementTree as ET
from rebuild import auctions, yrs
a=auctions().rename(columns={'announcemt_date':'ann','auction_date':'auc'})
t=[{c.tag:c.text for c in e} for e in ET.parse('data/tentative.xml').getroot().iter('AuctionCalendarDate')]
t=pd.DataFrame(t); t['y']=t.SecurityTermWeekYear.map(yrs)
t=t[t.y.round().isin([10,20,30])&(t.AuctionDate>a.auc.max())]
t=pd.DataFrame({'ann':t.AnnouncementDate,'auc':t.AuctionDate,'y':t.y,'tips':t.TIPS.eq('Y'),'src':'tentative'})
x=pd.concat([a,t]); x['ann']=pd.to_datetime(x.ann); x['auc']=pd.to_datetime(x.auc); x['ann']=x.ann.fillna(x.auc-pd.offsets.BDay(3))
x.to_csv('data/auctions_all.csv',index=False)
print(x[x.src=='tentative'].to_string()); g=x.assign(Y=x.auc.dt.year,b=x.y.round()); print(g.groupby(['Y','b','tips']).size().unstack([1,2]).fillna(0).astype(int).to_string())
print('lead days',(x.auc-x.ann).dt.days.value_counts().sort_index().to_dict())
