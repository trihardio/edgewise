// Daily portfolio simulator for trend rules. All decisions for day d use arrays at d-1; fills at d's open or at a stop set before d.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { double risk,katr,step,capcoin,gross,trim,stopslip,kk; int maxunits,maxpos,be; } Par;
typedef struct { double q,entry,lastadd,atr0,stop,ext,cash; int units,day0; double cost,risk0; } Pos;
#define A(M,d,i) M[(size_t)(d)*n+(i)]
// sig: +1 long entry, -1 short entry (known at close of d). ex: bit1 = exit long, bit2 = exit short. score: higher first.
int sim(int T,int n,const float*o,const float*h,const float*l,const float*c,const float*fund,const float*atr,
        const signed char*sig,const signed char*ex,const float*score,const float*side,const float*size,Par*p,int start,
        double*ret,double*gro,double*net,double*trades,int maxtr){
  Pos*P=calloc(n,sizeof(Pos)); int*cand=malloc(n*sizeof(int)); double eq=1.0; int nt=0,np=0;
  for(int d=0;d<T;d++) ret[d]=gro[d]=net[d]=0;
  for(int d=start>1?start:1; d<T && eq>0.001; d++){
    double eq0=eq, G=0;
    // mark at open and gap P&L is captured through close-to-open-to-close accounting per position
    #define CLOSEPOS(i,px,cst) { double v=P[i].q*(px); double f=fabs(v)*(cst); eq-=f; P[i].cost+=f; \
       if(nt<maxtr){ double*t=trades+nt*8; double pnl=P[i].cash+v-P[i].cost; t[0]=i;t[1]=P[i].day0;t[2]=d;t[3]=P[i].q>0?1:-1; \
       t[4]=P[i].risk0>0?pnl/P[i].risk0:0;t[5]=pnl/eq0;t[6]=P[i].units;t[7]=(px)/P[i].entry-1;nt++;} \
       P[i].q=0; np--; }
    for(int i=0;i<n;i++) if(P[i].q!=0){
      if(isnan(A(o,d,i))){ double px=A(c,d-1,i); CLOSEPOS(i,px,side[i]+0.02); continue; }
      eq+=P[i].q*(A(o,d,i)-A(c,d-1,i));
      int e=A(ex,d-1,i); int s=A(sig,d-1,i);
      if((P[i].q>0&&((e&1)||s<0))||(P[i].q<0&&((e&2)||s>0))) CLOSEPOS(i,A(o,d,i),side[i])
      else G+=fabs(P[i].q)*A(o,d,i);
    }
    // trim oversized winners
    if(p->trim>0) for(int i=0;i<n;i++) if(P[i].q!=0){ double v=fabs(P[i].q)*A(o,d,i);
      if(v>1.2*p->trim*eq){ double nq=P[i].q*(p->trim*eq/v), dv=v-p->trim*eq; double f=dv*side[i]; eq-=f; P[i].cost+=f; P[i].cash+=(P[i].q-nq)*A(o,d,i); P[i].q=nq; G-=dv; } }
    // pyramid
    if(p->maxunits>1) for(int i=0;i<n;i++) if(P[i].q!=0&&P[i].units<p->maxunits){
      double sg=P[i].q>0?1:-1, at=A(atr,d-1,i);
      if(sg*(A(c,d-1,i)-P[i].lastadd)>=p->step*P[i].atr0){
        double px=A(o,d,i), sd=p->katr*at/px, v=p->risk*A(size,d-1,i)*eq/sd, have=fabs(P[i].q)*px;
        if(v>p->capcoin*eq-have) v=p->capcoin*eq-have; if(v>p->gross*eq-G) v=p->gross*eq-G;
        if(v>0.001*eq){ double q=sg*v/px; P[i].q+=q; P[i].cash-=q*px; double f=v*side[i]; eq-=f; P[i].cost+=f; P[i].units++; P[i].lastadd=px; G+=v; }
      } }
    // entries, best score first
    int nc=0; for(int i=0;i<n;i++) if(P[i].q==0&&A(sig,d-1,i)!=0&&!isnan(A(o,d,i))&&A(atr,d-1,i)>0&&A(size,d-1,i)>0) cand[nc++]=i;
    while(nc>0&&np<p->maxpos){
      int b=0; for(int j=1;j<nc;j++) if(A(score,d-1,cand[j])>A(score,d-1,cand[b])) b=j;
      int i=cand[b]; cand[b]=cand[--nc];
      double px=A(o,d,i), at=A(atr,d-1,i), sg=A(sig,d-1,i), sd=p->katr*at/px, v=p->risk*A(size,d-1,i)*eq/sd;
      if(v>p->capcoin*eq) v=p->capcoin*eq; if(v>p->gross*eq-G) v=p->gross*eq-G;
      if(v<0.001*eq) continue;
      Pos z={0}; z.q=sg*v/px; z.entry=z.lastadd=px; z.atr0=at; z.stop=px-sg*p->katr*at; z.ext=px; z.cash=-z.q*px; z.units=1; z.day0=d;
      z.cost=v*side[i]; z.risk0=v*sd; eq-=z.cost; P[i]=z; np++; G+=v;
    }
    double N=0; gro[d]=G/eq;
    for(int i=0;i<n;i++) if(P[i].q!=0){
      double op=A(o,d,i), q=P[i].q, sg=q>0?1:-1, st=P[i].stop; N+=q*op;
      double f=A(fund,d,i); if(isnan(f)) f=0; f*=q*op;
      int hit = sg>0 ? A(l,d,i)<=st : A(h,d,i)>=st;
      if(hit){ double px = sg>0 ? (op<st?op:st) : (op>st?op:st); eq+=q*(px-op); if(f>0){eq-=f;P[i].cost+=f;} CLOSEPOS(i,px,side[i]+p->stopslip) continue; }
      eq+=q*(A(c,d,i)-op)-f; P[i].cost+=f;
      double cl=A(c,d,i); if(sg*(cl-P[i].ext)>0) P[i].ext=cl;
      double at=A(atr,d,i); if(isnan(at)) at=P[i].atr0;
      double k=p->katr; if(p->kk>0 && sg*(P[i].ext-P[i].entry)>5*P[i].atr0) k=p->kk; // tighter or wider trail once far in profit
      double ns=P[i].ext-sg*k*at; if(sg*(ns-P[i].stop)>0) P[i].stop=ns;
    }
    net[d]=N/eq0; ret[d]=eq/eq0-1;
  }
  // mark open trades at the end so the trade list is complete
  for(int i=0;i<n;i++) if(P[i].q!=0){ double px=A(c,T-1,i); if(!isnan(px)&&nt<maxtr){double*t=trades+nt*8; double pnl=P[i].cash+P[i].q*px-P[i].cost;
     t[0]=i;t[1]=P[i].day0;t[2]=T;t[3]=P[i].q>0?1:-1;t[4]=P[i].risk0>0?pnl/P[i].risk0:0;t[5]=pnl/eq;t[6]=P[i].units;t[7]=px/P[i].entry-1;nt++;} }
  free(P); free(cand); return nt;
}
