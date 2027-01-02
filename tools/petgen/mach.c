// 立体（丸い円すいの集まり）を光線で描き、毛を1本ずつ重ねる。標準入力: 場面, 標準出力: RGBA 544x400
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define SS 2
#define OW 680
#define OH 500
#define W (OW*SS)
#define H (OH*SS)
#define S (2.125f*SS)
#define X0 -10.f
#define Y0 -31.f
typedef struct{float x,y,z;}V;
static V v(float x,float y,float z){V a={x,y,z};return a;}
static V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V norm(V a){float l=sqrtf(dot(a,a))+1e-9f;return mul(a,1/l);}static V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static float sst(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
// type 0 cone,1 triangle,2 eye
typedef struct{float type;V a;float ra;V b;float rb;V c;float fz,k,grp;V col;float hair;V flow;float gloss,sf,sa;V scol;float sph,wid;}P;
#define NF ((int)(sizeof(P)/sizeof(float)))
typedef struct{V a,b;float r,soft,grp;V col;float noise;}Pt;
typedef struct{V a,m,b;V col;float w,al;}Ln;
static float HD[15];static float*pg;static int npg;
static V wld(V p){float Z=HD[12];V q=v((p.x-HD[13])/Z-HD[9],(p.y-HD[14])/Z-HD[10],p.z/Z-HD[11]);return v(HD[0]*q.x+HD[3]*q.y+HD[6]*q.z+HD[9],HD[1]*q.x+HD[4]*q.y+HD[7]*q.z+HD[10],HD[2]*q.x+HD[5]*q.y+HD[8]*q.z+HD[11]);}
static P*pr;static Pt*pt;static Ln*ln;static int np,nt,nl;
static float hsh(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u;n=(n^(n>>13))*1274126177u;return((n^(n>>16))&0xffffff)/16777215.f;}
static float noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);float fx=p.x-x,fy=p.y-y,fz=p.z-z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 #define L(a,b,t) ((a)+((b)-(a))*(t))
 return L(L(L(hsh(x,y,z),hsh(x+1,y,z),fx),L(hsh(x,y+1,z),hsh(x+1,y+1,z),fx),fy),L(L(hsh(x,y,z+1),hsh(x+1,y,z+1),fx),L(hsh(x,y+1,z+1),hsh(x+1,y+1,z+1),fx),fy),fz);}
static float ext(float d,float w,float r){float a=fmaxf(d,0),b=fmaxf(w,0);return sqrtf(a*a+b*b)+fminf(fmaxf(d,w),0)-r;}
static float dseg(V p,P*q,float*t){
 if(q->type>=3){V w=wld(p);*t=0;float zc=(q->b.x+q->b.y)*.5f,hz=(q->b.y-q->b.x)*.5f,dz=fabsf(w.z-zc)-hz;
  if(q->type==4){float d=hypotf(w.x-q->a.x,w.y-q->a.y)-q->ra+q->rb;return ext(d,dz+q->rb,q->rb)*HD[12];}
  int s0=q->a.x,n=q->a.y,i,j;float*g=pg+2*s0,d=1e9,s=1;
  for(i=0,j=n-1;i<n;j=i,i++){float ex=g[2*j]-g[2*i],ey=g[2*j+1]-g[2*i+1],wx=w.x-g[2*i],wy=w.y-g[2*i+1],h=cl((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-9f),0,1),bx=wx-ex*h,by=wy-ey*h;d=fminf(d,bx*bx+by*by);
   int c1=w.y>=g[2*i+1],c2=w.y<g[2*j+1],c3=ex*wy>ey*wx;if((c1&&c2&&c3)||(!c1&&!c2&&!c3))s=-s;}
  return ext(s*sqrtf(d)+q->ra,dz+q->ra,q->ra)*HD[12];}
 if(q->type==1){V a=q->a,b=q->b,c=q->c,ba=sub(b,a),pa=sub(p,a),cb=sub(c,b),pb=sub(p,b),ac=sub(a,c),pc=sub(p,c),n=cross(ba,ac);*t=0.5f;
  #define SG(x) ((x)>0?1.f:-1.f)
  float d;if(SG(dot(cross(ba,n),pa))+SG(dot(cross(cb,n),pb))+SG(dot(cross(ac,n),pc))<2){
   V e=sub(mul(ba,cl(dot(ba,pa)/dot(ba,ba),0,1)),pa),f=sub(mul(cb,cl(dot(cb,pb)/dot(cb,cb),0,1)),pb),g=sub(mul(ac,cl(dot(ac,pc)/dot(ac,ac),0,1)),pc);
   d=fminf(dot(e,e),fminf(dot(f,f),dot(g,g)));}else{float x=dot(n,pa);d=x*x/dot(n,n);}
  return sqrtf(d)-q->ra;}
 if(q->type==2){V e=sub(p,q->a);*t=0;return sqrtf(dot(e,e))-q->ra;}
 float f=q->fz;V a=q->a,b=q->b;if(f!=1){p.z=a.z+(p.z-a.z)*f;b.z=a.z+(b.z-a.z)*f;}
 V ba=sub(b,a),pa=sub(p,a);float h=cl(dot(pa,ba)/(dot(ba,ba)+1e-6f),0,1);*t=h;V e=sub(pa,mul(ba,h));
 float d=sqrtf(dot(e,e))-(q->ra+(q->rb-q->ra)*h);return f!=1?d/f:d;}
static int lst[H/16+1][W/16+1][260],cnt[H/16+1][W/16+1];
typedef struct{V col,flow;float hair,gloss,wid;int g,eye;}M;
static float map(V p,int*l,int n,M*m){
 float gd[16];int gu[16];V gc[16],gf[16];float gh[16],gg[16],gw[16];int ge[16];int i;for(i=0;i<16;i++)gu[i]=0;
 for(i=0;i<n;i++){P*q=pr+l[i];int g=q->grp;float t,d=dseg(p,q,&t);
  if(!m){if(!gu[g]){gd[g]=d;gu[g]=1;}else{float k=q->k,h=fmaxf(k-fabsf(gd[g]-d),0)/k;gd[g]=fminf(gd[g],d)-h*h*k*.25f;}continue;}
  V c=q->col;if(q->sa>0){float w=q->sph==9?noise(mul(p,q->sf)):.5f+.5f*sinf(6.2832f*(t*q->sf+q->sph)+3*(noise(mul(p,.09f))-.5f)*1.6f);c=mixv(c,q->scol,q->sa*sst(.5f,.72f,w));}
  if(!gu[g]){gd[g]=d;gu[g]=1;gc[g]=c;gf[g]=q->flow;gh[g]=q->hair;gg[g]=q->gloss;gw[g]=q->wid;ge[g]=q->type==2?l[i]+1:0;}
  else{float k=q->k,h=cl(.5f+.5f*(gd[g]-d)/k,0,1),x=fmaxf(k-fabsf(gd[g]-d),0)/k;gd[g]=fminf(gd[g],d)-x*x*k*.25f;gc[g]=mixv(gc[g],c,h);gf[g]=mixv(gf[g],q->flow,h);gh[g]+=(q->hair-gh[g])*h;gg[g]+=(q->gloss-gg[g])*h;gw[g]+=(q->wid-gw[g])*h;if(h>.5f)ge[g]=q->type==2?l[i]+1:0;}
 }
 float b=1e9;int bi=-1;for(i=0;i<16;i++)if(gu[i]&&gd[i]<b){b=gd[i];bi=i;}
 if(m&&bi>=0){m->col=gc[bi];m->flow=gf[bi];m->hair=gh[bi];m->gloss=gg[bi];m->wid=gw[bi];m->g=bi;m->eye=ge[bi];}
 return b;}
static float dep[H][W],al[H][W];static V img[H][W],nrm[H][W],alb[H][W],flo[H][W];static float hai[H][W],wdt[H][W],shd[H][W];
static V Lt;
static void put(int x,int y,float z,V c,float a,float eps){if(x<0||y<0||x>=W||y>=H||a<=0)return;if(z<dep[y][x]-eps)return;img[y][x]=mixv(img[y][x],c,a);if(al[y][x]<a)al[y][x]=al[y][x]+(1-al[y][x])*a;}
static void stroke(float x0,float y0,float z0,float x1,float y1,float z1,float x2,float y2,float z2,V c0,V c1,float w,float a,float eps,int taper){
 float len=hypotf(x1-x0,y1-y0)+hypotf(x2-x1,y2-y1);int n=len/.8f+2,i;
 for(i=0;i<=n;i++){float t=(float)i/n,u=1-t,x=u*u*x0+2*u*t*x1+t*t*x2,y=u*u*y0+2*u*t*y1+t*t*y2,z=u*u*z0+2*u*t*z1+t*t*z2,r=w*(taper?1-t*.8f:1)*.5f;
  int X,Y;V c=mixv(c0,c1,t);for(Y=floorf(y-r-.5f);Y<=y+r+.5f;Y++)for(X=floorf(x-r-.5f);X<=x+r+.5f;X++){float d=hypotf(X-x,Y-y),q=cl(r+.5f-d,0,1);put(X,Y,z,c,q*a*(taper?1-t*.35f:1),eps);}}}
static int cmp(const void*a,const void*b){float x=((float*)a)[0],y=((float*)b)[0];return x<y?-1:x>y;}
int main(){
 int hd[4];if(fread(hd,4,4,stdin)!=4||fread(HD,4,15,stdin)!=15)return 1;npg=hd[3];pg=malloc(8*(npg+1));np=hd[0];nt=hd[1];nl=hd[2];
 pr=malloc(sizeof(P)*(np+1));pt=malloc(sizeof(Pt)*(nt+1));ln=malloc(sizeof(Ln)*(nl+1));
 if(fread(pr,sizeof(P),np,stdin)!=(size_t)np||fread(pt,sizeof(Pt),nt,stdin)!=(size_t)nt||fread(ln,sizeof(Ln),nl,stdin)!=(size_t)nl||fread(pg,8,npg,stdin)!=(size_t)npg)return 2;
 Lt=norm(v(-.38f,-.78f,.62f));int i,x,y;
 for(i=0;i<np;i++){P*q=pr+i;float r=fmaxf(q->ra,q->rb)+q->k*.6f+4,x0=fminf(q->a.x,q->b.x),x1=fmaxf(q->a.x,q->b.x),y0=fminf(q->a.y,q->b.y),y1=fmaxf(q->a.y,q->b.y);
  if(q->type==1){x0=fminf(x0,q->c.x);x1=fmaxf(x1,q->c.x);y0=fminf(y0,q->c.y);y1=fmaxf(y1,q->c.y);}if(q->type==2){x0=x1=q->a.x;y0=y1=q->a.y;}if(q->type>=3){x0=q->c.x;y0=q->c.y;x1=q->c.z;y1=q->flow.x;r=3;}
  int a=((x0-r-X0)*S)/16,b=((x1+r-X0)*S)/16,c=((y0-r-Y0)*S)/16,d=((y1+r-Y0)*S)/16;
  for(y=c<0?0:c;y<=d&&y<=H/16;y++)for(x=a<0?0:a;x<=b&&x<=W/16;x++)if(cnt[y][x]<260)lst[y][x][cnt[y][x]++]=i;}
 for(y=0;y<H;y++)for(x=0;x<W;x++){dep[y][x]=-1e9;int*l=lst[y/16][x/16],n=cnt[y/16][x/16];if(!n)continue;
  V p=v(X0+(x+.5f)/S,Y0+(y+.5f)/S,170);int s,hit=0;for(s=0;s<260&&p.z>-170;s++){float d=map(p,l,n,0);if(d<.035f){hit=1;break;}p.z-=fmaxf(d*.8f,.05f);}if(!hit)continue;
  M m;map(p,l,n,&m);float e=.16f;V N=norm(v(map(v(p.x+e,p.y,p.z),l,n,0)-map(v(p.x-e,p.y,p.z),l,n,0),map(v(p.x,p.y+e,p.z),l,n,0)-map(v(p.x,p.y-e,p.z),l,n,0),map(v(p.x,p.y,p.z+e),l,n,0)-map(v(p.x,p.y,p.z-e),l,n,0)));
  if(!m.eye)for(i=0;i<nt;i++){Pt*q=pt+i;if(q->grp>=0&&q->grp!=m.g&&!(q->grp==0&&m.g==7))continue;V ba=sub(q->b,q->a),pa=sub(p,q->a);float h=cl(dot(pa,ba)/(dot(ba,ba)+1e-6f),0,1);V ee=sub(pa,mul(ba,h));float d=sqrtf(dot(ee,ee))+(noise(mul(p,.22f))-.5f)*q->noise+(noise(mul(p,.7f))-.5f)*q->noise*.5f;m.col=mixv(m.col,q->col,1-sst(q->r-q->soft,q->r+q->soft,d));}
  float ao=0,o;for(o=2;o<=14;o*=2)ao+=(o-map(add(p,mul(N,o)),l,n,0))/o*.25f;ao=cl(1-ao*.95f,.25f,1);
  float df=dot(N,Lt),sh=(.30f+.16f*(-N.y)+.80f*fmaxf(df*.8f+.2f,0))*ao;V c;
  if(m.eye){P*q=pr+m.eye-1;V g=norm(q->b),d=norm(sub(p,q->a));float ca=dot(g,d);
   if(q->rb<0){float t=fabsf(d.y-.18f+.25f*(1-ca)*0);c=mul(q->col,sh*(t<.13f?.25f:.95f));}
   else{V bl=v(.02f,.015f,.012f);c=ca>q->rb?bl:mixv(mul(q->col,.55f+.6f*sst(-.6f,.9f,d.y)),bl,1-sst(q->fz,q->fz+.10f,ca));
    V hl=norm(v(-.30f,-.42f,.85f));float hh=dot(d,hl);c=mixv(c,v(1,1,1),sst(.915f,.95f,hh));V h2=norm(v(.42f,.45f,.78f));c=add(c,mul(v(.5f,.55f,.6f),.35f*sst(.93f,1,dot(d,h2))));}
   m.hair=0;}
  else{float tx=(noise(mul(p,1.1f))-.5f)*.05f;V h=norm(add(Lt,v(0,0,1)));float sp=powf(fmaxf(dot(N,h),0),m.gloss>.6f?60:22)*m.gloss;if(m.gloss>1){ /* 金属のつや */
    float ry=-(2*N.z*N.y),rx=2*N.z*N.x,e2=sst(-.15f,.75f,ry-.25f*rx);V mc=mixv(m.col,v(m.col.y*.8f+m.col.x*.2f,m.col.z*.7f+m.col.y*.3f,m.col.x*.6f+m.col.z*.5f),.45f*(1-N.z));
    c=mul(mc,(.18f+1.35f*e2)*(.45f+.55f*ao)*(1+tx));c=add(c,mul(v(1,1,1),powf(fmaxf(dot(N,h),0),70)*.8f));}
   else{c=mul(m.col,(m.col.y>1.01f?1.f:sh)*(1+tx)*(m.hair>.5f?.74f:1.f));c=add(c,mul(v(1,1,1),sp));}}
  dep[y][x]=p.z;al[y][x]=1;img[y][x]=c;nrm[y][x]=N;alb[y][x]=m.col;flo[y][x]=m.flow;hai[y][x]=m.hair;wdt[y][x]=m.wid;shd[y][x]=sh;}
 // 毛
 static float od[H][W];memcpy(od,dep,sizeof od);
 int cap=W*H/3,ns=0;float(*sd)[3]=malloc(cap*12);
 for(i=0;i<W*H/5;i++){float fx=hsh(i,1,7)*W,fy=hsh(i,2,9)*H;x=fx;y=fy;if(x>=W||y>=H||od[y][x]<-1e8||hai[y][x]<.5f)continue;V f=norm(flo[y][x]);sd[ns][0]=-(f.x*x+f.y*y)+hsh(i,3,3)*26;sd[ns][1]=fx;sd[ns][2]=fy;ns++;if(ns>=cap)break;}
 qsort(sd,ns,12,cmp);
 for(i=0;i<ns;i++){float fx=sd[i][1],fy=sd[i][2];x=fx;y=fy;int q=(int)(fx*31)+(int)(fy*57)*977;V N=nrm[y][x],F=flo[y][x];F=sub(F,mul(N,dot(F,N)));F=norm(add(F,v(0,.12f,0)));
  float a1=(hsh(q,5,1)-.5f)*.75f;V T=cross(N,F);F=norm(add(mul(F,cosf(a1)),mul(T,sinf(a1))));float L=hai[y][x]*S*(.55f+.8f*hsh(q,8,2)),z=od[y][x];
  V d1=norm(add(F,mul(N,.55f))),d2=norm(add(F,mul(N,.18f)));float j=hsh(q,4,4),wh=.72f+.62f*j;V B=norm(add(N,mul(F,-.25f)));float df=dot(B,Lt),sh=shd[y][x]*.55f+.45f*(.30f+.16f*(-B.y)+.8f*fmaxf(df*.8f+.2f,0));sh=fminf(sh,shd[y][x]*1.35f);
  V c=mul(alb[y][x],sh*wh),c1=mul(c,1.22f),c0=mul(c,.72f);float mx=fx+d1.x*L*.5f,my=fy+d1.y*L*.5f;
  stroke(fx,fy,z+.3f,mx,my,z+d1.z*L*.5f/S+.6f,mx+d2.x*L*.5f,my+d2.y*L*.5f,z+(d1.z+d2.z)*L*.5f/S+.8f,c0,c1,(1.25f+.5f*hsh(q,6,6))*wdt[y][x],.62f,2.2f,1);}
 for(i=0;i<nl;i++){Ln*q=ln+i;stroke((q->a.x-X0)*S,(q->a.y-Y0)*S,q->a.z,(q->m.x-X0)*S,(q->m.y-Y0)*S,q->m.z,(q->b.x-X0)*S,(q->b.y-Y0)*S,q->b.z,q->col,q->col,q->w*S,q->al,q->w<.9f?9:5,q->w<.9f);}
 // 縮小＋黒い縁取り
 static float A[OH][OW],D[OH][OW];static V C[OH][OW];
 for(y=0;y<OH;y++)for(x=0;x<OW;x++){V c=v(0,0,0);float a=0;int u,w;for(u=0;u<SS;u++)for(w=0;w<SS;w++){float q=al[y*SS+u][x*SS+w];c=add(c,mul(img[y*SS+u][x*SS+w],q));a+=q;}A[y][x]=a/(SS*SS);C[y][x]=mul(c,1.f/(SS*SS));}
 for(y=0;y<OH;y++)for(x=0;x<OW;x++){float b=0;int u,w;for(u=-5;u<=5;u++)for(w=-5;w<=5;w++){int Y=y+u,X=x+w;if(X<0||Y<0||X>=OW||Y>=OH||A[Y][X]<.35f)continue;float d=hypotf(u,w),q=cl(4.2f-d,0,1)*.94f;if(q>b)b=q;}D[y][x]=b;}
 static unsigned char o[OH*OW*4];
 for(y=0;y<OH;y++)for(x=0;x<OW;x++){float a=A[y][x],t=a+(1-a)*D[y][x];unsigned char*p=o+(y*OW+x)*4;if(t<.004f)continue;V c=mul(C[y][x],1/t);p[0]=powf(cl(c.x,0,1),1/2.2f)*255;p[1]=powf(cl(c.y,0,1),1/2.2f)*255;p[2]=powf(cl(c.z,0,1),1/2.2f)*255;p[3]=t*255;}
 fwrite(o,1,sizeof o,stdout);return 0;}
