"""Treasury auctions fetched afresh (fiscaldata + tentative schedule; both sites leave scripts open). Prices and bill rates come from files saved by earlier rounds."""
import os, requests, pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__)))
B='https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query'
F='cusip,security_type,security_term,original_security_term,reopening,inflation_index_security,floating_rate,announcemt_date,auction_date,issue_date,maturity_date'
r=requests.get(B,params={'fields':F,'filter':'security_type:in:(Bond,Note),auction_date:gte:2000-01-01','sort':'auction_date','page[size]':5000},timeout=60,headers={'User-Agent':'paper-research-reader'})
print(r.status_code,r.text[:200]); a=pd.DataFrame(r.json()['data']); a.to_csv('data/auctions_raw.csv',index=False); print(len(a),a.auction_date.max())
r=requests.get('https://home.treasury.gov/system/files/221/Tentative-Auction-Schedule.xml',timeout=60,headers={'User-Agent':'paper-research-reader'}); print(r.status_code,len(r.content)); open('data/tentative.xml','wb').write(r.content)
