/* Own voters and account for the 'IDX Vote Book'. Row t-1 is known when day t opens. All matrices are T x N, row major. */
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef float f; typedef unsigned char u;
static int LABQ=0; void set_labq(int x){LABQ=x;}  /* 1: orders are fixed at the close (no substitute for a name that cannot be bought), names already past their exit are skipped */
typedef struct { const f *O,*L,*C,*F,*adj,*tk,*v20,*a14,*a22,*hi22,*ma100,*smp,*r5; const u *nobuy,*nosell,*tr; const double *br; int N; } M;
#define AT(x,t,j) (m->x[(long)(t)*m->N+(j)])
#define BUY .0015
#define SELL .0025
static double size(double b){ double v=.75+2*(b-.4); return v<.75?.75:v>1.25?1.25:v; }
static double min(double a,double b){ return a<b?a:b; }
/* F: last close carried forward without a limit */
void leaders(const M*m,int a,int b,const int*cand,int nc,const u*gate,double q,int K,int filt,double stop,double trail,double cx,int cst,int sized,double*out,double*W,const u*on){
  double sh[64]={0},st[64]={0},cash=1,eq=1; int jj[64],fl[64]={0},idle[64]={0}; for(int k=0;k<K;k++)jj[k]=-1;
  for(int t=a;t<b;t++){ double sc=cst?1e8/eq:1e8; int room=0,old[64]; for(int k=0;k<K;k++){room+=jj[k]<0||fl[k];old[k]=LABQ?jj[k]:-1;}
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&fl[k]&&!AT(nosell,t,j)){cash+=sh[k]*(AT(O,t,j)-cx*AT(tk,t,j))*(1-SELL*cx);jj[k]=-1;fl[k]=0;}}
    if(gate[t-1]){int fr=0;for(int k=0;k<K;k++)fr+=jj[k]<0; int wantn=LABQ?room:fr; double mu=sized?size(m->br[t-1]):1;
      for(int c=0;c<nc&&fr&&wantn;c++){int j=cand[(long)(t-1)*nc+c]; if(j<0||AT(smp,t-1,j)<q)break; if(filt&&!(AT(r5,t-1,j)<.2))continue; int h=0;for(int k=0;k<K;k++)h|=jj[k]==j||old[k]==j; if(h)continue; if(LABQ&&(AT(C,t-1,j)<AT(hi22,t-1,j)-trail*AT(a22,t-1,j)||AT(C,t-1,j)<AT(ma100,t-1,j)))continue; if(LABQ)wantn--; if(AT(nobuy,t,j))continue;
        double px=AT(O,t,j)+cx*AT(tk,t,j),amt=min(min(eq/K*mu,.05*AT(v20,t-1,j)/sc),cash/(1+BUY*cx)),lot=100*px/AT(adj,t,j)/sc,n=floor(amt/lot+1e-9); if(n<1)continue;
        for(int k=0;k<K;k++)if(jj[k]<0){jj[k]=j;sh[k]=n*lot/px;st[k]=AT(O,t,j)-stop*AT(a14,t-1,j);fl[k]=0;idle[k]=0;cash-=n*lot*(1+BUY*cx);break;} fr--; }}
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&AT(tr,t,j)&&AT(L,t,j)<=st[k]&&!AT(nosell,t,j)){cash+=sh[k]*(min(AT(O,t,j),st[k])-cx*AT(tk,t,j))*(1-SELL*cx);jj[k]=-1;fl[k]=0;}}
    double v=cash; for(int k=0;k<K;k++){int j=jj[k]; if(j<0)continue; double x=sh[k]*AT(F,t,j);
      if(AT(tr,t,j)){idle[k]=0; if(AT(C,t,j)<AT(hi22,t,j)-trail*AT(a22,t,j)||AT(C,t,j)<AT(ma100,t,j))fl[k]=1;} else if(++idle[k]>=60){cash+=.5*x;v+=.5*x;jj[k]=-1;continue;} v+=x;}
    out[t]=v/eq-1;eq=v; if(on[t])for(int k=0;k<K;k++)if(jj[k]>=0)W[(long)t*m->N+jj[k]]+=sh[k]*AT(F,t,jj[k])/eq; }}
void neural(const M*m,int a,int b,int t0,const int*rank,const int*top,int nt,const u*gate,int K,int mult,double cx,int cst,int sized,double*out,double*W,const u*on){
  double sh[64]={0},cash=1,eq=1; int jj[64],fl[64]={0},idle[64]={0}; for(int k=0;k<K;k++)jj[k]=-1;
  for(int t=a;t<b;t++){ double sc=cst?1e8/eq:1e8; int s=t-1,go=s>=t0&&(s-t0)%5==0;
    if(go)for(int k=0;k<K;k++)if(jj[k]>=0){int r=rank[(long)s*m->N+jj[k]];fl[k]=r==0||r>mult*K;}
    int room=0,old[64]; for(int k=0;k<K;k++){room+=jj[k]<0||fl[k];old[k]=LABQ?jj[k]:-1;}
    for(int k=0;k<K;k++){int j=jj[k]; if(j>=0&&fl[k]&&!AT(nosell,t,j)){cash+=sh[k]*(AT(O,t,j)-cx*AT(tk,t,j))*(1-SELL*cx);jj[k]=-1;fl[k]=0;}}
    if(go&&gate[s]){int fr=0;for(int k=0;k<K;k++)fr+=jj[k]<0; int wantn=LABQ?room:fr; double mu=sized?size(m->br[s]):1;
      for(int c=0;c<K&&fr&&wantn;c++){int j=top[(long)s*nt+c]; if(j<0)break; int h=0;for(int k=0;k<K;k++)h|=jj[k]==j||old[k]==j; if(h)continue; if(LABQ)wantn--; if(AT(nobuy,t,j))continue;
        double px=AT(O,t,j)+cx*AT(tk,t,j),amt=min(min(eq/K*mu,.05*AT(v20,s,j)/sc),cash/(1+BUY*cx)),lot=100*px/AT(adj,t,j)/sc,n=floor(amt/lot+1e-9); if(n<1)continue;
        for(int k=0;k<K;k++)if(jj[k]<0){jj[k]=j;sh[k]=n*lot/px;fl[k]=0;idle[k]=0;cash-=n*lot*(1+BUY*cx);break;} fr--; }}
    double v=cash; for(int k=0;k<K;k++){int j=jj[k]; if(j<0)continue; double x=sh[k]*AT(F,t,j); if(AT(tr,t,j))idle[k]=0; else if(++idle[k]>=60){cash+=.5*x;v+=.5*x;jj[k]=-1;continue;} v+=x;}
    out[t]=v/eq-1;eq=v; if(on[t])for(int k=0;k<K;k++)if(jj[k]>=0)W[(long)t*m->N+jj[k]]+=sh[k]*AT(F,t,jj[k])/eq; }}
static const double*G; static int cmp(const void*x,const void*y){double a=G[*(const int*)x],b=G[*(const int*)y];return a>b?-1:a<b;}
/* The traded account: target W[t-1-lag] at the open of t. slip: extra cost a side as a share of price. H gets the weights at each close. pnl gets rupiah-free gain per name as a share of equity. */
void account(const M*m,int a,int b,const double*W,const double*rate,double cap,int cst,double cx,double band,double cmax,int lag,double slip,double*out,double*turn,double*inv,f*H,double*pnl){
  int N=m->N; double*sh=calloc(N,8),*cur=calloc(N,8),*want=calloc(N,8),*gap=calloc(N,8),cash=1,eq=1; int*idle=calloc(N,4),*o=malloc(N*4L);
  for(int t=a;t<b;t++){ double sc=cst?cap/eq:cap,e=cash; const double*w=W+(long)(t-1-lag)*N;
    for(int j=0;j<N;j++){cur[j]=0; if(sh[j]>0){cur[j]=sh[j]*(AT(tr,t,j)?AT(O,t,j):AT(F,t-1,j)); e+=cur[j]; if(pnl)pnl[(long)t*N+j]+=(cur[j]-sh[j]*AT(F,t-1,j))/eq;}}
    for(int j=0;j<N;j++)want[j]=min(w[j],cmax)*e;
    for(int j=0;j<N;j++){ if(sh[j]<=0||AT(nosell,t,j))continue; double O=AT(O,t,j),px=O*(1-slip)-cx*AT(tk,t,j),lot=100*O/AT(adj,t,j)/sc,n;
      if(w[j]<=0)n=sh[j]; else if(cur[j]-want[j]>band*e)n=min(sh[j],floor((cur[j]-want[j])/lot+1e-9)*lot/O); else continue;
      double got=n*px*(1-SELL*cx); cash+=got; turn[t]+=n*px/e; if(pnl)pnl[(long)t*N+j]+=(got-n*O)/eq; sh[j]-=n; cur[j]=sh[j]*O; if(sh[j]<1e-15)sh[j]=0; }
    for(int j=0;j<N;j++){gap[j]=want[j]-cur[j];o[j]=j;} G=gap; qsort(o,N,4,cmp);
    for(int i=0;i<N;i++){int j=o[i]; if(gap[j]<=band*e)break; if(AT(nobuy,t,j)||w[j]<=0)continue;
      double px=AT(O,t,j)*(1+slip)+cx*AT(tk,t,j),lot=100*px/AT(adj,t,j)/sc,amt=min(min(gap[j],.05*AT(v20,t-1,j)/sc),cash/(1+BUY*cx)),n=floor(amt/lot+1e-9); if(n<1)continue;
      double pay=n*lot*(1+BUY*cx),q=n*lot/px; cash-=pay; sh[j]+=q; turn[t]+=n*lot/e; if(pnl)pnl[(long)t*N+j]+=(q*AT(O,t,j)-pay)/eq; }
    double v=cash,iv=0; for(int j=0;j<N;j++){ if(sh[j]<=0)continue; double x=sh[j]*AT(F,t,j); if(pnl)pnl[(long)t*N+j]+=(x-sh[j]*(AT(tr,t,j)?AT(O,t,j):AT(F,t-1,j)))/eq;
      if(AT(tr,t,j))idle[j]=0; else if(++idle[j]>=60){cash+=.5*x;v+=.5*x;if(pnl)pnl[(long)t*N+j]-=.5*x/eq;sh[j]=0;idle[j]=0;continue;} iv+=x; }
    double in=cash*rate[t]; cash+=in; v+=iv+in; for(int j=0;j<N;j++)H[(long)t*N+j]=sh[j]>0?sh[j]*AT(F,t,j)/v:0; inv[t]=iv/v; out[t]=v/eq-1; eq=v; }
  free(sh);free(cur);free(want);free(gap);free(idle);free(o); }
