/* Reviewer's own voters with planned holdings, and the netted account. Row t of a signal is known at the close of t. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float f; typedef unsigned char u;
typedef struct { const f *O,*L,*C,*F,*adj,*tk,*v20,*a14,*a22,*hi22,*ma100,*smp,*r5; const u *nobuy,*nosell,*tr; const double *br; int N; } M;
#define A(x,t,j) (m->x[(long)(t)*N+(j)])
#define FB .0015
#define FS .0025
static double mn(double a,double b){return a<b?a:b;}
static double sizeof_breadth(double b){double v=.75+2*(b-.4);return v<.75?.75:v>1.25?1.25:v;}
typedef struct { int fam,K,filt,mult,cst,sized,off; double q,stop,trail,cx,cap; } S;
/* fam 0 = Leaders (cand: names by strength), 1 = neural (cand: names by score; rank: 1 = best, 0 = not in the pool). off: first decision day of the five-day clock.
   PL[t] += weights the voter will hold after the next open; HD[t] += weights it holds at the close of t. */
void voter(const M*m,const S*s,int a,int b,const int*cand,int nc,const int*rank,const u*gate,double*out,double*PL,double*HD,const u*on,double w){
  int N=m->N,K=s->K,h[64],fl[64],idle[64],o[64],no=0; double sh[64],st[64],amt[64],cash=1,eq=1; for(int k=0;k<K;k++){h[k]=-1;fl[k]=idle[k]=0;sh[k]=0;}
  for(int t=a;t<b;t++){ double sc=s->cst?s->cap/eq:s->cap;
    /* open: sell what was flagged, then fill the orders fixed at the last close */
    for(int k=0;k<K;k++) if(h[k]>=0&&fl[k]&&!A(nosell,t,h[k])){cash+=sh[k]*(A(O,t,h[k])-s->cx*A(tk,t,h[k]))*(1-FS*s->cx);h[k]=-1;fl[k]=0;}
    for(int i=0;i<no;i++){ int j=o[i],k=0; if(A(nobuy,t,j))continue; while(k<K&&h[k]>=0)k++; if(k==K)break;
      double px=A(O,t,j)+s->cx*A(tk,t,j),lot=100*px/A(adj,t,j)/sc,n=floor(mn(amt[i],cash/(1+FB*s->cx))/lot+1e-9); if(n<1)continue;
      h[k]=j;sh[k]=n*lot/px;cash-=n*lot*(1+FB*s->cx);fl[k]=idle[k]=0;st[k]=s->fam?-1:A(O,t,j)-s->stop*A(a14,t-1,j); }
    /* intraday stop, Leaders only */
    if(!s->fam)for(int k=0;k<K;k++){int j=h[k]; if(j>=0&&A(tr,t,j)&&A(L,t,j)<=st[k]&&!A(nosell,t,j)){cash+=sh[k]*(mn(A(O,t,j),st[k])-s->cx*A(tk,t,j))*(1-FS*s->cx);h[k]=-1;fl[k]=0;}}
    double v=cash; for(int k=0;k<K;k++){int j=h[k]; if(j<0)continue; double x=sh[k]*A(F,t,j); if(A(tr,t,j))idle[k]=0; else if(++idle[k]>=60){cash+=.5*x;v+=.5*x;h[k]=-1;fl[k]=0;continue;} v+=x;}
    out[t]=v/eq-1; eq=v; sc=s->cst?s->cap/eq:s->cap;
    /* close: flag exits, fix the orders for the next open */
    int act=1; if(s->fam){act=t>=s->off&&(t-s->off)%5==0; if(act)for(int k=0;k<K;k++)if(h[k]>=0){int r=rank[(long)t*N+h[k]];fl[k]=r==0||r>s->mult*K;}}
    else for(int k=0;k<K;k++){int j=h[k]; if(j>=0&&A(tr,t,j)&&(A(C,t,j)<A(hi22,t,j)-s->trail*A(a22,t,j)||A(C,t,j)<A(ma100,t,j)))fl[k]=1;}
    no=0; int room=0; double free_=cash; for(int k=0;k<K;k++){if(h[k]<0||fl[k])room++; if(h[k]>=0&&fl[k])free_+=sh[k]*A(F,t,h[k])*(1-FS*s->cx);}
    if(act&&gate[t]&&room){ double mu=s->sized?sizeof_breadth(m->br[t]):1;
      for(int c=0;c<nc&&no<room;c++){int j=cand[(long)t*nc+c]; if(j<0)break; if(s->fam&&c>=K)break;
        if(!s->fam){ if(A(smp,t,j)<s->q)continue; if(s->filt&&!(A(r5,t,j)<.2))continue; if(A(C,t,j)<A(hi22,t,j)-s->trail*A(a22,t,j)||A(C,t,j)<A(ma100,t,j))continue; }
        int have=0;for(int k=0;k<K;k++)have|=h[k]==j; if(have)continue;
        double x=mn(mn(eq/K*mu,.05*A(v20,t,j)/sc),free_); o[no]=j;amt[no++]=x>0?x:0;free_-=x>0?x:0; } }
    if(on[t]){ if(HD)for(int k=0;k<K;k++)if(h[k]>=0)HD[(long)t*N+h[k]]+=w*sh[k]*A(F,t,h[k])/eq;
      if(PL){for(int k=0;k<K;k++)if(h[k]>=0&&!fl[k])PL[(long)t*N+h[k]]+=w*sh[k]*A(F,t,h[k])/eq; for(int i=0;i<no;i++)PL[(long)t*N+o[i]]+=w*amt[i]/eq;} } } }
static const double*G; static int cmp(const void*x,const void*y){double a=G[*(const int*)x],b=G[*(const int*)y];return a>b?-1:a<b;}
/* Account: at the open of t trade every name further than band[t] (share of equity) from target W[t-1-lag]; sell names whose target is 0. px0: the price used for fills, O by default. */
void account(const M*m,const f*X,int a,int b,const double*W,const double*rate,const double*band,double cap,int cst,double cx,double cmax,int lag,double slip,double*out,double*turn,double*inv,f*H,double*pnl){
  int N=m->N; double*sh=calloc(N,8),*cur=calloc(N,8),*gap=calloc(N,8),cash=1,eq=1; int*idle=calloc(N,4),*o=malloc(N*4L);
  for(int t=a;t<b;t++){ const double*w=W+(long)(t-1-lag)*N; double e=cash,sc=cst?cap/eq:cap;
    #define PX(t,j) (X[(long)(t)*N+(j)])
    for(int j=0;j<N;j++){cur[j]=0; if(sh[j]>0){cur[j]=sh[j]*(A(tr,t,j)?PX(t,j):A(F,t-1,j));e+=cur[j]; if(pnl)pnl[(long)t*N+j]-=sh[j]*A(F,t-1,j)/eq;}}
    for(int j=0;j<N;j++){ gap[j]=mn(w[j],cmax)*e-cur[j]; o[j]=j; if(sh[j]<=0||A(nosell,t,j))continue; if(w[j]>0&&-gap[j]<=band[t]*e)continue;
      double lot=100*PX(t,j)/A(adj,t,j)/sc,n=w[j]<=0?sh[j]:mn(sh[j],floor(-gap[j]/lot+1e-9)*lot/PX(t,j)),got=n*(PX(t,j)*(1-slip)-cx*A(tk,t,j))*(1-FS*cx);
      if(n<=0)continue; cash+=got;turn[t]+=n*PX(t,j)/e;sh[j]-=n;if(sh[j]<1e-15)sh[j]=0; if(pnl)pnl[(long)t*N+j]+=got/eq; }
    G=gap;qsort(o,N,4,cmp);
    for(int i=0;i<N;i++){int j=o[i]; if(gap[j]<=band[t]*e)break; if(w[j]<=0||A(nobuy,t,j))continue;
      double px=PX(t,j)*(1+slip)+cx*A(tk,t,j),lot=100*px/A(adj,t,j)/sc,n=floor(mn(mn(gap[j],.05*A(v20,t-1,j)/sc),cash/(1+FB*cx))/lot+1e-9); if(n<1)continue;
      double pay=n*lot*(1+FB*cx); cash-=pay;sh[j]+=n*lot/px;turn[t]+=n*lot/e; if(pnl)pnl[(long)t*N+j]-=pay/eq; }
    double v=cash,iv=0; for(int j=0;j<N;j++){ if(sh[j]<=0)continue; double x=sh[j]*A(F,t,j); if(A(tr,t,j))idle[j]=0; else if(++idle[j]>=60){cash+=.5*x;v+=.5*x;if(pnl)pnl[(long)t*N+j]+=.5*x/eq;sh[j]=0;idle[j]=0;continue;} iv+=x; if(pnl)pnl[(long)t*N+j]+=x/eq; }
    double in=cash>0?cash*rate[t]:0; cash+=in;v+=iv+in; if(H)for(int j=0;j<N;j++)H[(long)t*N+j]=sh[j]*A(F,t,j)/v; inv[t]=iv/v;out[t]=v/eq-1;eq=v; }
  free(sh);free(cur);free(gap);free(idle);free(o); }
