// Own boosted trees: squared loss, 64 bins, level by level, half of the rows per tree. Full binary tree of depth D stored as arrays.
#include <pthread.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define B 64
typedef struct{const unsigned char*x;const float*r;const unsigned char*nd;long n;int nn,f0,f1;double*hs;double*hc;}Job;
static void*hist(void*a){Job*j=a;for(int f=j->f0;f<j->f1;f++){double*s=j->hs+(long)f*j->nn*B,*c=j->hc+(long)f*j->nn*B;memset(s,0,sizeof(double)*j->nn*B);memset(c,0,sizeof(double)*j->nn*B);
 const unsigned char*x=j->x+(long)f*j->n;for(long i=0;i<j->n;i++){if(j->nd[i]==255)continue;int k=j->nd[i]*B+x[i];s[k]+=j->r[i];c[k]+=1;}}return 0;}
int fit(const unsigned char*x,const float*y,long n,int nf,int T,int D,double lr,double lam,double minc,int nt,unsigned seed,int*tf,int*tb,double*tv){
 float*r=malloc(n*4);memcpy(r,y,n*4);unsigned char*nd=malloc(n),*full=malloc(n);int M=1<<D;double*hs=malloc(sizeof(double)*nf*(M/2)*B),*hc=malloc(sizeof(double)*nf*(M/2)*B);unsigned long s=seed*2654435761u+1;
 for(int t=0;t<T;t++){int*F=tf+t*(M-1),*C=tb+t*(M-1);double*V=tv+t*M;
  for(long i=0;i<n;i++){s^=s<<13;s^=s>>7;s^=s<<17;nd[i]=(s&1)?0:255;}
  memset(full,0,n);
  for(int d=0;d<D;d++){int nn=1<<d;pthread_t th[16];Job jb[16];
   for(int k=0;k<nt;k++){jb[k]=(Job){x,r,nd,n,nn,nf*k/nt,nf*(k+1)/nt,hs,hc};pthread_create(&th[k],0,hist,&jb[k]);}for(int k=0;k<nt;k++)pthread_join(th[k],0);
   for(int q=0;q<nn;q++){double best=1e-12;int bf=0,bb=B-1;double S=0,N=0;for(int b=0;b<B;b++){S+=hs[q*B+b];N+=hc[q*B+b];}
    for(int f=0;f<nf;f++){double*h=hs+((long)f*nn+q)*B,*c=hc+((long)f*nn+q)*B,a=0,m=0;for(int b=0;b<B-1;b++){a+=h[b];m+=c[b];if(m<minc||N-m<minc)continue;double g=a*a/(m+lam)+(S-a)*(S-a)/(N-m+lam)-S*S/(N+lam);if(g>best){best=g;bf=f;bb=b;}}}
    F[nn-1+q]=bf;C[nn-1+q]=bb;}
   for(long i=0;i<n;i++){int q=full[i],p=nn-1+q;int g=2*q+(x[(long)F[p]*n+i]>C[p]);full[i]=g;if(nd[i]!=255)nd[i]=g;}}
  double S[256]={0},N[256]={0};for(long i=0;i<n;i++)if(nd[i]!=255){S[nd[i]]+=r[i];N[nd[i]]+=1;}
  for(int q=0;q<M;q++)V[q]=lr*S[q]/(N[q]+lam);
  for(long i=0;i<n;i++)r[i]-=V[full[i]];}
 free(r);free(nd);free(full);free(hs);free(hc);return 0;}
void pred(const unsigned char*x,long n,int T,int D,const int*tf,const int*tb,const double*tv,float*out){int M=1<<D;for(long i=0;i<n;i++){double s=0;for(int t=0;t<T;t++){int q=0;for(int d=0;d<D;d++){int p=(1<<d)-1+q;q=2*q+(x[(long)tf[t*(M-1)+p]*n+i]>tb[t*(M-1)+p]);}s+=tv[t*M+q];}out[i]=s;}}
