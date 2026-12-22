// Daily long-only slot simulator, IDX. Day order: queued sells at the open, buys at the open, stops in the day, exit rule at the close.
#include <math.h>
#include <string.h>
#define A(x) x[t*N+i]
typedef struct { int i, t0; double sh, stop, cost; int pend; } Pos;
static double tick(double p){ return p<200?1:p<500?2:p<2000?5:p<5000?10:25; }
static double up(double p){ return p<=200?.35:p<=5000?.25:.20; }
static double dn(int day,double p){ // days since 1970
  if(day>=18331&&day<19513) return .07; if(day>=19513&&day<19604) return .15; if(day>=20186) return .15; return up(p); }
// par: slots, volscale, gate, exitmode, cap, chandK, costmult, start equity, partcap (share of 20d value), deadcut, delay
int sim(int T,int N,const float*O,const float*H,const float*L,const float*C,const float*RC,const float*V20,const unsigned char*tr,const unsigned char*listed,
        const float*atr,const float*atr22,const float*hh,const float*s100,const float*s200,const float*score,const unsigned char*gate,const int*day,
        const double*par,int t1,double*eq,double*exp_,double*trades,int maxtr){
  int K=par[0],vs=par[1],g=par[2],xm=par[3],cap=par[4],np=0,ntr=0; double ck=par[5],cm=par[6],cash=par[7],pc=par[8],dead=par[9]; int delay=par[10];
  double e=cash; Pos P[64]; double impact=par[11],acct=par[12];
  for(int t=0;t<t1;t++){ eq[t]=e; exp_[t]=0; }
  for(int t=t1;t<T;t++){
    double e0=e;
    for(int k=0;k<np;k++){ int i=P[k].i; if(!P[k].pend) continue;
      double rp=RC[(t-1)*N+i], lim=dn(day[t],rp), pcl=C[(t-1)*N+i];
      if(!listed[t*N+i]&&t+60<T){ int gone=1; for(int u=t;u<t+60;u++) if(listed[u*N+i]) {gone=0;break;}
        if(gone){ cash+=P[k].sh*pcl*(1-dead); goto sold; } }
      if(!A(tr)) continue;
      if(A(H)==A(L)&&A(C)<=pcl*(1-lim)+tick(rp)*C[t*N+i]/RC[t*N+i]) continue;
      { double r=RC[t*N+i]/A(C), px=A(O)*r; px=px-cm*tick(px); if(impact>0) px*=1-impact*sqrt(fmin(1,P[k].sh*A(C)*(acct>0?acct/e0:1)/V20[(t-1)*N+i])); double pr=px/r*(1-cm*.0025); cash+=P[k].sh*pr;
        if(ntr<maxtr){double*q=trades+ntr*5;q[0]=i;q[1]=P[k].t0;q[2]=t;q[3]=P[k].sh*pr/P[k].cost-1;q[4]=P[k].sh*pr-P[k].cost;ntr++;} }
      goto rm;
      sold: if(ntr<maxtr){double*q=trades+ntr*5;q[0]=i;q[1]=P[k].t0;q[2]=t;q[3]=P[k].sh*pcl*(1-dead)/P[k].cost-1;q[4]=P[k].sh*pcl*(1-dead)-P[k].cost;ntr++;}
      rm: P[k]=P[--np]; k--; }
    int d=t-1-delay;
    if(np<K&&d>=0&&(!g||gate[d])){
      // pick best scores one at a time
      unsigned char used[4096]; memset(used,0,N); for(int k=0;k<np;k++) used[P[k].i]=1;
      while(np<K){ int b=-1; float bs=-1e30f; for(int i=0;i<N;i++) if(!used[i]&&score[d*N+i]==score[d*N+i]&&score[d*N+i]>bs){bs=score[d*N+i];b=i;}
        if(b<0) break; int i=b; used[i]=1; if(!A(tr)) continue;
        double rp=RC[(t-1)*N+i],pcl=C[(t-1)*N+i],r=RC[t*N+i]/A(C),px=A(O)*r;
        if(A(O)>=pcl*(1+up(rp))-tick(rp)*C[(t-1)*N+i]/rp) continue;
        double a=atr[d*N+i]/C[d*N+i], w=vs?fmin(1.5,.03/a):1, want=e0/K*w; double sc=acct>0?acct/e0:1; if(pc>0) want=fmin(want,pc*V20[d*N+i]/sc); // acct: size against volume as if the account stayed this big
        double q=want*sc/V20[d*N+i]; double fill=(px+cm*tick(px))*(1+impact*sqrt(q)); want=fmin(want,cash/(1+cm*.0015));
        double lots=floor(want/(fill*100)); if(lots<1) continue;
        double sh=lots*100*r, cost=lots*100*fill*(1+cm*.0015); cash-=cost; // sh in adjusted units
        P[np].i=i;P[np].t0=t;P[np].sh=sh;P[np].stop=A(O)-3*atr[d*N+i];P[np].cost=cost;P[np].pend=0;np++; } }
    e=cash; double x=0;
    for(int k=0;k<np;k++){ int i=P[k].i;
      if(!P[k].pend&&A(tr)&&A(L)<=P[k].stop){ double pcl=C[(t-1)*N+i],rp=RC[(t-1)*N+i],lim=dn(day[t],rp);
        if(A(H)==A(L)&&A(C)<=pcl*(1-lim)+tick(rp)*A(C)/RC[t*N+i]) P[k].pend=1;
        else { double r=RC[t*N+i]/A(C),px=fmin(P[k].t0==t?1e30:A(O),P[k].stop)*r; px-=cm*tick(px); double pr=px/r*(1-cm*.0025); cash+=P[k].sh*pr; e+=P[k].sh*pr;
          if(ntr<maxtr){double*q=trades+ntr*5;q[0]=i;q[1]=P[k].t0;q[2]=t;q[3]=P[k].sh*pr/P[k].cost-1;q[4]=P[k].sh*pr-P[k].cost;ntr++;}
          P[k]=P[--np]; k--; continue; } }
      double c=A(C); x+=P[k].sh*c;
      if(!listed[t*N+i]&&t+60<T){ int gone=1; for(int u=t;u<t+60;u++) if(listed[u*N+i]) {gone=0;break;} if(gone) P[k].pend=1; } // no row for 60 sessions: written down at the next pass
      if(!P[k].pend&&A(tr)){ int o=t-P[k].t0+1>=cap;
        if(xm==0||xm==1||xm==2) o|=c<A(hh)-ck*A(atr22);
        if(xm==1||xm==3) o|=c<A(s100); if(xm==2) o|=c<A(s200);
        P[k].pend=o; } }
    e+=x; eq[t]=e; exp_[t]=x/e; }
  return ntr; }
