/* Engine of lab idx_books_2. Grown from round20/review_idx_improve/core.c (same fills, fees, ticks, lots, 5% volume limit, half written off after 60 sessions without a trade).
   New: a start-day phase and a buy mask in the weekly voter, a buy mask and two bands in the account. Row t-1 is known when day t opens. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef float f; typedef unsigned char u;
typedef struct { const f *O,*L,*C,*F,*adj,*tk,*v20,*a14,*a22,*hi22,*ma100,*smp,*r5; const u *nobuy,*nosell,*tr; const double *br; int N; } M;
#define AT(x,t,j) (m->x[(long)(t)*m->N+(j)])
#define BUY .0015
#define SELL .0025
static double size(double b){ double v=.75+2*(b-.4); return v<.75?.75:v>1.25?1.25:v; }
static double min(double a,double b){ return a<b?a:b; }
/* Weekly slots book. rank: 0 = not ranked. top: columns to buy from, best first. A holding is sold when its rank is 0 or over keep. Orders fixed at the close as the lab did (a name that cannot be bought is not replaced) when labq. veto (T x N, may be null): sell at the next open on any day. */
void weekly(const M*m,int a,int b,int t0,int every,const int*rank,const int*top,int nt,const u*gate,int K,int keep,double cx,int sized,int labq,const u*veto,double*out,double*W,const u*on,double*turn,double*WI){
  double sh[64]={0},cash=1,eq=1; int jj[64],fl[64]={0},idle[64]={0}; for(int k=0;k<K;k++)jj[k]=-1;
  for(int t=a;t<b;t++){ double sc=1e8/eq; int s=t-1,go=s>=t0&&(s-t0)%every==0; double e0=eq;
    if(go)for(int k=0;k<K;k++)if(jj[k]>=0){int r=rank[(long)s*m->N+jj[k]];fl[k]=r==0||r>keep;}
    if(veto)for(int k=0;k<K;k++)if(jj[k]>=0&&veto[(long)s*m->N+jj[k]])fl[k]=1;
    int room=0,old[64]; for(int k=0;k<K;k++){room+=jj[k]<0||fl[k];old[k]=labq?jj[k]:-1;}
    if(WI&&on[s]){ for(int k=0;k<K;k++)if(jj[k]>=0&&!fl[k])WI[(long)s*m->N+jj[k]]+=sh[k]*AT(F,s,jj[k])/eq; if(go&&gate[s]){double mu=sized?size(m->br[s]):1;int w=room; for(int c=0;c<nt&&w;c++){int j=top[(long)s*nt+c]; if(j<0)break; int h=0;for(int k=0;k<K;k++)h|=jj[k]==j; if(h)continue; w--; WI[(long)s*m->N+j]+=min(mu/K,.05*AT(v20,s,j)/1e8);}} }
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&fl[k]&&!AT(nosell,t,j)){double g=sh[k]*(AT(O,t,j)-cx*AT(tk,t,j))*(1-SELL*cx);cash+=g;turn[t]+=g/e0;jj[k]=-1;fl[k]=0;}}
    if(go&&gate[s]){int fr=0;for(int k=0;k<K;k++)fr+=jj[k]<0; int wantn=labq?room:fr; double mu=sized?size(m->br[s]):1;
      for(int c=0;c<nt&&fr&&wantn;c++){int j=top[(long)s*nt+c]; if(j<0)break; int h=0;for(int k=0;k<K;k++)h|=jj[k]==j||old[k]==j; if(h)continue; if(labq)wantn--; if(AT(nobuy,t,j))continue;
        double px=AT(O,t,j)+cx*AT(tk,t,j),amt=min(min(eq/K*mu,.05*AT(v20,s,j)/sc),cash/(1+BUY*cx)),lot=100*px/AT(adj,t,j)/sc,n=floor(amt/lot+1e-9); if(n<1)continue;
        for(int k=0;k<K;k++)if(jj[k]<0){jj[k]=j;sh[k]=n*lot/px;fl[k]=0;idle[k]=0;cash-=n*lot*(1+BUY*cx);turn[t]+=n*lot/e0;break;} fr--; }}
    double v=cash; for(int k=0;k<K;k++){int j=jj[k]; if(j<0)continue; double x=sh[k]*AT(F,t,j); if(AT(tr,t,j))idle[k]=0; else if(++idle[k]>=60){cash+=.5*x;v+=.5*x;jj[k]=-1;continue;} v+=x;}
    out[t]=v/eq-1;eq=v; if(W&&on[t])for(int k=0;k<K;k++)if(jj[k]>=0)W[(long)t*m->N+jj[k]]+=sh[k]*AT(F,t,jj[k])/eq; }}
/* 52-week leaders voter, as in core.c with labq=1, plus a veto: 1 = do not buy, 2 = also sell at the next open. */
void leaders(const M*m,int a,int b,const int*cand,int nc,const u*gate,double q,int K,int filt,double stop,double trail,double cx,int sized,const u*veto,double*out,double*W,const u*on,double*turn,double*WI){
  double sh[64]={0},st[64]={0},cash=1,eq=1; int jj[64],fl[64]={0},idle[64]={0}; for(int k=0;k<K;k++)jj[k]=-1;
  for(int t=a;t<b;t++){ double sc=1e8/eq,e0=eq; int room=0,old[64]; if(veto)for(int k=0;k<K;k++)if(jj[k]>=0&&veto[(long)(t-1)*m->N+jj[k]]>1)fl[k]=1;
    for(int k=0;k<K;k++){room+=jj[k]<0||fl[k];old[k]=jj[k];}
    if(WI&&on[t-1]){ int s=t-1; for(int k=0;k<K;k++)if(jj[k]>=0&&!fl[k])WI[(long)s*m->N+jj[k]]+=sh[k]*AT(F,s,jj[k])/eq; if(gate[s]){double mu=sized?size(m->br[s]):1;int w=room; for(int c=0;c<nc&&w;c++){int j=cand[(long)s*nc+c]; if(j<0||AT(smp,s,j)<q)break; if(filt&&!(AT(r5,s,j)<.2))continue; if(veto&&veto[(long)s*m->N+j])continue; int h=0;for(int k=0;k<K;k++)h|=jj[k]==j; if(h)continue; if(AT(C,s,j)<AT(hi22,s,j)-trail*AT(a22,s,j)||AT(C,s,j)<AT(ma100,s,j))continue; w--; WI[(long)s*m->N+j]+=min(mu/K,.05*AT(v20,s,j)/1e8);}} }
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&fl[k]&&!AT(nosell,t,j)){double g=sh[k]*(AT(O,t,j)-cx*AT(tk,t,j))*(1-SELL*cx);cash+=g;turn[t]+=g/e0;jj[k]=-1;fl[k]=0;}}
    if(gate[t-1]){int fr=0;for(int k=0;k<K;k++)fr+=jj[k]<0; int wantn=room; double mu=sized?size(m->br[t-1]):1;
      for(int c=0;c<nc&&fr&&wantn;c++){int j=cand[(long)(t-1)*nc+c]; if(j<0||AT(smp,t-1,j)<q)break; if(filt&&!(AT(r5,t-1,j)<.2))continue; if(veto&&veto[(long)(t-1)*m->N+j])continue; int h=0;for(int k=0;k<K;k++)h|=jj[k]==j||old[k]==j; if(h)continue; if(AT(C,t-1,j)<AT(hi22,t-1,j)-trail*AT(a22,t-1,j)||AT(C,t-1,j)<AT(ma100,t-1,j))continue; wantn--; if(AT(nobuy,t,j))continue;
        double px=AT(O,t,j)+cx*AT(tk,t,j),amt=min(min(eq/K*mu,.05*AT(v20,t-1,j)/sc),cash/(1+BUY*cx)),lot=100*px/AT(adj,t,j)/sc,n=floor(amt/lot+1e-9); if(n<1)continue;
        for(int k=0;k<K;k++)if(jj[k]<0){jj[k]=j;sh[k]=n*lot/px;st[k]=AT(O,t,j)-stop*AT(a14,t-1,j);fl[k]=0;idle[k]=0;cash-=n*lot*(1+BUY*cx);turn[t]+=n*lot/e0;break;} fr--; }}
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&AT(tr,t,j)&&AT(L,t,j)<=st[k]&&!AT(nosell,t,j)){double g=sh[k]*(min(AT(O,t,j),st[k])-cx*AT(tk,t,j))*(1-SELL*cx);cash+=g;turn[t]+=g/e0;jj[k]=-1;fl[k]=0;}}
    double v=cash; for(int k=0;k<K;k++){int j=jj[k]; if(j<0)continue; double x=sh[k]*AT(F,t,j);
      if(AT(tr,t,j)){idle[k]=0; if(AT(C,t,j)<AT(hi22,t,j)-trail*AT(a22,t,j)||AT(C,t,j)<AT(ma100,t,j))fl[k]=1;} else if(++idle[k]>=60){cash+=.5*x;v+=.5*x;jj[k]=-1;continue;} v+=x;}
    out[t]=v/eq-1;eq=v; if(W&&on[t])for(int k=0;k<K;k++)if(jj[k]>=0)W[(long)t*m->N+jj[k]]+=sh[k]*AT(F,t,jj[k])/eq; }}
static const double*G; static int cmp(const void*x,const void*y){double a=G[*(const int*)x],b=G[*(const int*)y];return a>b?-1:a<b;}
/* Target book: W[t-1-lag] at the open of t. bandn: a name not held is bought only when its target is over this share. band: a held name is changed only when it is further off than this; edge=1 trades to the edge of the band, 0 to the target. okbuy (may be null): rises allowed only when okbuy[t-1]. */
void account(const M*m,int a,int b,const double*W,const double*rate,double cap,double cx,double band,double bandn,int edge,double cmax,int lag,const u*okbuy,double*out,double*turn,double*inv,f*H){
  int N=m->N; double*sh=calloc(N,8),*cur=calloc(N,8),*want=calloc(N,8),*gap=calloc(N,8),cash=1,eq=1; int*idle=calloc(N,4),*o=malloc(N*4L);
  for(int t=a;t<b;t++){ double sc=cap/eq,e=cash; const double*w=W+(long)(t-1-lag)*N;
    for(int j=0;j<N;j++){cur[j]=0; if(sh[j]>0){cur[j]=sh[j]*(AT(tr,t,j)?AT(O,t,j):AT(F,t-1,j)); e+=cur[j];}}
    for(int j=0;j<N;j++){want[j]=min(w[j],cmax)*e; if(edge&&sh[j]>0&&w[j]>0){ if(cur[j]-want[j]>band*e)want[j]+=band*e; else if(want[j]-cur[j]>band*e)want[j]-=band*e; else want[j]=cur[j]; }}
    double bd=edge?.002*e:band*e;
    for(int j=0;j<N;j++){ if(sh[j]<=0||AT(nosell,t,j))continue; double O=AT(O,t,j),px=O-cx*AT(tk,t,j),lot=100*O/AT(adj,t,j)/sc,n;
      if(w[j]<=0)n=sh[j]; else if(cur[j]-want[j]>bd)n=min(sh[j],floor((cur[j]-want[j])/lot+1e-9)*lot/O); else continue;
      cash+=n*px*(1-SELL*cx); turn[t]+=n*px/e; sh[j]-=n; cur[j]=sh[j]*O; if(sh[j]<1e-15)sh[j]=0; }
    int nb=0; for(int j=0;j<N;j++){gap[j]=want[j]-cur[j]; if(w[j]>0&&gap[j]>(sh[j]>0?bd:bandn*e))o[nb++]=j;} G=gap; qsort(o,nb,4,cmp);
    for(int i=0;i<nb;i++){int j=o[i]; if(AT(nobuy,t,j)||(okbuy&&!okbuy[(long)(t-1)*N+j]))continue;
      double px=AT(O,t,j)+cx*AT(tk,t,j),lot=100*px/AT(adj,t,j)/sc,amt=min(min(gap[j],.05*AT(v20,t-1,j)/sc),cash/(1+BUY*cx)),n=floor(amt/lot+1e-9); if(n<1)continue;
      cash-=n*lot*(1+BUY*cx); sh[j]+=n*lot/px; turn[t]+=n*lot/e; }
    double v=cash,iv=0; for(int j=0;j<N;j++){ if(sh[j]<=0)continue; double x=sh[j]*AT(F,t,j);
      if(AT(tr,t,j))idle[j]=0; else if(++idle[j]>=60){cash+=.5*x;v+=.5*x;sh[j]=0;idle[j]=0;continue;} iv+=x; }
    double in=cash*rate[t]; cash+=in; v+=iv+in; if(H)for(int j=0;j<N;j++)H[(long)t*N+j]=sh[j]>0?sh[j]*AT(F,t,j)/v:0; inv[t]=iv/v; out[t]=v/eq-1; eq=v; }
  free(sh);free(cur);free(want);free(gap);free(idle);free(o); }
