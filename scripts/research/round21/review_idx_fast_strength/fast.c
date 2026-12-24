/* Own fast voter: row t-1 is known when day t opens. Reuses only the array struct and costs of the round 20 reviewer's core.c. */
#include "../../round20/review_idx_improve/core.c"
static int PH=0; void set_ph(int x){PH=x;}
void fast(const M*m,int a,int b,const int*cand,int nc,const f*rk,double q,const u*state,int every,int K,double stop,double trail,double cx,int sized,const double*rate,double*out,double*W,const u*on){
  double sh[32]={0},st[32]={0},cash=1,eq=1; int jj[32],fl[32]={0},idle[32]={0}; for(int k=0;k<K;k++)jj[k]=-1;
  for(int t=a;t<b;t++){ double sc=1e8/eq; int s=t-1,room=0,want[32],nw=0;
    for(int k=0;k<K;k++)room+=jj[k]<0||fl[k];
    if(state[s]&&(s+PH)%every==0) for(int c=0;c<nc&&nw<room;c++){ int j=cand[(long)s*nc+c]; if(j<0||rk[(long)s*m->N+j]<q)break; int h=0; for(int k=0;k<K;k++)h|=jj[k]==j; if(h||AT(C,s,j)<AT(hi22,s,j)-trail*AT(a22,s,j))continue; want[nw++]=j; }
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&fl[k]&&!AT(nosell,t,j)){cash+=sh[k]*(AT(O,t,j)-cx*AT(tk,t,j))*(1-SELL*cx);jj[k]=-1;fl[k]=0;}}
    double mu=sized?size(m->br[s]):1;
    for(int i=0;i<nw;i++){ int j=want[i],k=0; while(k<K&&jj[k]>=0)k++; if(k==K)break; if(AT(nobuy,t,j))continue;
      double px=AT(O,t,j)+cx*AT(tk,t,j),amt=min(min(eq/K*mu,.05*AT(v20,s,j)/sc),cash/(1+BUY*cx)),lot=100*px/AT(adj,t,j)/sc,n=floor(amt/lot+1e-9); if(n<1)continue;
      jj[k]=j;sh[k]=n*lot/px;st[k]=AT(O,t,j)-stop*AT(a14,s,j);fl[k]=0;idle[k]=0;cash-=n*lot*(1+BUY*cx); }
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&AT(tr,t,j)&&AT(L,t,j)<=st[k]&&!AT(nosell,t,j)){cash+=sh[k]*(min(AT(O,t,j),st[k])-cx*AT(tk,t,j))*(1-SELL*cx);jj[k]=-1;fl[k]=0;}}
    cash*=1+rate[t]; double v=cash; for(int k=0;k<K;k++){int j=jj[k]; if(j<0)continue; double x=sh[k]*AT(F,t,j);
      if(AT(tr,t,j)){idle[k]=0; if(AT(C,t,j)<AT(hi22,t,j)-trail*AT(a22,t,j))fl[k]=1;} else if(++idle[k]>=60){cash+=.5*x;v+=.5*x;jj[k]=-1;continue;} v+=x;}
    out[t]=v/eq-1;eq=v; if(on[t])for(int k=0;k<K;k++)if(jj[k]>=0)W[(long)t*m->N+jj[k]]+=sh[k]*AT(F,t,jj[k])/eq; }}
