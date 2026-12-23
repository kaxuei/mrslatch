// Finishing library: cleans the bounce light, casts the shadow cards with a real-size lamp, tone and grain.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdint>
#include <cstring>
#include <algorithm>
using namespace std;
static int W,H;static float lp[8];static vector<float>F,KO,KS,PS,PO,AL,NR;
// extras for episode 6 on, all off by default. 0 edge softness at the foot, 1 softness gained per unit of height, 2 warmth in the soft edge, 3 softness farther back,
// 4..7 softness of each shadow layer, 8 deep heart and lighter thin parts, 9 plaster seen inside the shadow, 10 red light coming back up from the table, 11 dark line where wall meets table,
// 12 colored light through painted wings: the last light card is then a stain, not a hole
static float EX[16]={1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0};static bool layered(){return EX[4]>0||EX[5]>0||EX[6]>0||EX[7]>0;}static float lay(int k){return k<4&&EX[4+k]>0?EX[4+k]:1.f;}
static float softk(const float*P){return EX[1]==0?EX[0]:EX[0]+EX[1]*(P[1]>0?P[1]:0)+EX[3]*(P[2]<-.4f?-.4f-P[2]:0);}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
template<class Fn>static void par(int n,Fn f){atomic<int>i{0};auto w=[&](){int k;while((k=i++)<n)f(k);};static const int N=getenv("THREADS")?atoi(getenv("THREADS")):max(1,(int)thread::hardware_concurrency());vector<thread>t;for(int j=0;j<N;j++)t.emplace_back(w);for(auto&q:t)q.join();}
extern "C"{
void extras(const float*e){for(int i=0;i<16;i++)EX[i]=e[i];} // always 16 numbers
int load(const char*fn,int*wh){FILE*f=fopen(fn,"rb");if(!f)return 1;int hd[2];if(fread(hd,4,2,f)!=2)return 1;W=hd[0];H=hd[1];if(fread(lp,4,8,f)!=8)return 1;size_t N=(size_t)W*H;size_t s[]={3,3,3,4,4,3,3};vector<float>*b[]={&F,&KO,&KS,&PS,&PO,&AL,&NR};for(int i=0;i<7;i++){b[i]->resize(N*s[i]);if(fread(b[i]->data(),4,N*s[i],f)!=N*s[i])return 1;}fclose(f);wh[0]=W;wh[1]=H;return 0;}
void clean(int iters,float sl){size_t N=(size_t)W*H;vector<float>a(N*3),b(N*3);for(size_t i=0;i<N*3;i++)a[i]=F[i]/(AL[i]+.02f);
 const float kr[3]={.375f,.25f,.0625f};
 for(int it=0;it<iters;it++){int st=1<<it;par(H,[&](int y){for(int x=0;x<W;x++){size_t p=(size_t)y*W+x;float s[3]={0,0,0},w=0;float l0=(a[p*3]+a[p*3+1]+a[p*3+2])/3;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int X=x+i*st,Y=y+j*st;if(X<0||Y<0||X>=W||Y>=H)continue;size_t q=(size_t)Y*W+X;float dn=0,da=0;for(int c=0;c<3;c++){float d=NR[p*3+c]-NR[q*3+c];dn+=d*d;d=AL[p*3+c]-AL[q*3+c];da+=d*d;}float so=PS[p*4+3]-PS[q*4+3];float l1=(a[q*3]+a[q*3+1]+a[q*3+2])/3;float dl=fabsf(l0-l1)/(sl*(l0+.05f)*(it?1.f:2.f));float ww=kr[abs(i)]*kr[abs(j)]*expf(-dn*18-da*30-so*so*20-dl);w+=ww;for(int c=0;c<3;c++)s[c]+=ww*a[q*3+c];}for(int c=0;c<3;c++)b[p*3+c]=s[c]/w;}});swap(a,b);}
 for(size_t i=0;i<N*3;i++)F[i]=a[i]*(AL[i]+.02f);}
struct Card{float z,x0,x1,y0,y1;int w,h;const uint8_t*m;};
static float samp(const Card&c,float u,float v){float x=u*c.w-.5f,y=v*c.h-.5f;int xi=(int)floorf(x),yi=(int)floorf(y);float fx=x-xi,fy=y-yi;auto g=[&](int a,int b)->float{if(a<0||b<0||a>=c.w||b>=c.h)return 0;return c.m[(size_t)b*c.w+a]/255.f;};return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy;}
static float vis1(const float*P,float lx,float ly,float lz,const Card*cs,int n){float v=1;for(int k=0;k<n;k++){const Card&c=cs[k];if(P[2]<c.z-1e-3f){float t=(c.z-P[2])/(lz-P[2]);float x=P[0]+(lx-P[0])*t,y=P[1]+(ly-P[1])*t;float u=(x-c.x0)/(c.x1-c.x0),w=(c.y1-y)/(c.y1-c.y0);if(u>0&&u<1&&w>0&&w<1)v*=1-samp(c,u,w);}}return v;}
// the same, but every layer sees a lamp of its own size: near things blur more
// top: layers nearer the lamp than this are left out, because the real leaves already shade the real objects
static float visK(const float*P,float lx,float ly,float lz,float dx,float dy,const Card*cs,int n,float top){float v=1;for(int k=0;k<n;k++){const Card&c=cs[k];if(c.z<=top&&P[2]<c.z-1e-3f){float s=lay(k),X=lx+dx*s,Y=ly+dy*s;float t=(c.z-P[2])/(lz-P[2]);float x=P[0]+(X-P[0])*t,y=P[1]+(Y-P[1])*t;float u=(x-c.x0)/(c.x1-c.x0),w=(c.y1-y)/(c.y1-c.y0);if(u>0&&u<1&&w>0&&w<1)v*=1-samp(c,u,w);}}return v;}
// Quick answer first: every card gets a pyramid of its darkest and lightest texels, so a point whose whole lamp-sized patch
// is empty (or solid) needs no lamp samples at all. Only real shadow edges take the slow road.
struct Pyr{int n;vector<int>w,h;vector<vector<uint8_t>>lo,hi;};
static void build(const Card&c,Pyr&p){p.n=9;p.w.assign(p.n,0);p.h.assign(p.n,0);p.lo.assign(p.n,{});p.hi.assign(p.n,{});
 int k0=2,b=1<<k0;p.w[k0]=(c.w+b-1)/b;p.h[k0]=(c.h+b-1)/b;p.lo[k0].assign((size_t)p.w[k0]*p.h[k0],255);p.hi[k0].assign((size_t)p.w[k0]*p.h[k0],0);
 for(int y=0;y<c.h;y++){const uint8_t*r=c.m+(size_t)y*c.w;uint8_t*L=&p.lo[k0][(size_t)(y>>k0)*p.w[k0]],*Q=&p.hi[k0][(size_t)(y>>k0)*p.w[k0]];for(int x=0;x<c.w;x++){int q=x>>k0;if(r[x]<L[q])L[q]=r[x];if(r[x]>Q[q])Q[q]=r[x];}}
 for(int k=k0+1;k<p.n;k++){int W0=p.w[k-1],H0=p.h[k-1];p.w[k]=(W0+1)/2;p.h[k]=(H0+1)/2;p.lo[k].assign((size_t)p.w[k]*p.h[k],255);p.hi[k].assign((size_t)p.w[k]*p.h[k],0);for(int y=0;y<H0;y++)for(int x=0;x<W0;x++){size_t q=(size_t)(y/2)*p.w[k]+x/2,o=(size_t)y*W0+x;p.lo[k][q]=min(p.lo[k][q],p.lo[k-1][o]);p.hi[k][q]=max(p.hi[k][q],p.hi[k-1][o]);}}}
// 1: whole lamp sees the point, 0: none of it does, -1: an edge
static int quick(const float*P,float lx,float ly,float lz,float r,const Card*cs,const Pyr*py,int n,bool own=false,float top=1e9f){int res=1;for(int k=0;k<n;k++){const Card&c=cs[k];if(c.z>top||!(P[2]<c.z-1e-3f))continue;float t=(c.z-P[2])/(lz-P[2]);float X=(P[0]+(lx-P[0])*t-c.x0)/(c.x1-c.x0)*c.w,Y=(c.y1-(P[1]+(ly-P[1])*t))/(c.y1-c.y0)*c.h;float rk=own?r*lay(k):r;float rx=fabsf(t)*rk*c.w/(c.x1-c.x0)+1.6f,ry=fabsf(t)*rk*c.h/(c.y1-c.y0)+1.6f;
  float x0=X-rx,x1=X+rx,y0=Y-ry,y1=Y+ry;if(x1<0||y1<0||x0>=c.w||y0>=c.h)continue;bool edge=x0<0||y0<0||x1>=c.w||y1>=c.h;int a0=max(0,(int)x0),a1=min(c.w-1,(int)x1),b0=max(0,(int)y0),b1=min(c.h-1,(int)y1);int sp=max(a1-a0,b1-b0)+1,l=2;while((1<<l)<sp)l++;const Pyr&p=py[k];if(l>=p.n)return -1;int lo=255,hi=0;for(int j=b0>>l;j<=b1>>l;j++)for(int i=a0>>l;i<=a1>>l;i++){size_t q=(size_t)j*p.w[l]+i;lo=min(lo,(int)p.lo[l][q]);hi=max(hi,(int)p.hi[l][q]);}
  if(hi==0)continue;if(lo==255&&!edge)return 0;res=-1;}return res;}
// prm: lampx,lampy,lampz,lampr, key gain, fill gain, exposure, sat, dawnEdgeX, dawnSoft, dawnR,G,B, grain, seed, shadowTintR,G,B, black, dawnSlope
void blendF(const float*other,float t){size_t N=(size_t)W*H*3;for(size_t i=0;i<N;i++)F[i]=F[i]*(1-t)+other[i]*t;}
float*ptr(int k){vector<float>*b[]={&F,&KO,&KS,&PS,&PO,&AL,&NR};return b[k]->data();}
// lc: cards that let extra warm light through (words, keyholes)
void shade(const float*prm,const Card*cs,int nc,const Card*lc,int nl,uint8_t*out){const Card*st=EX[12]>0&&nl>1?&lc[--nl]:nullptr;float lx=prm[0],ly=prm[1],lz=prm[2],lr=prm[3];const int NS=64;float sx[NS],sy[NS];for(int i=0;i<NS;i++){float r=sqrtf((i+.5f)/NS)*lr,a=i*2.399963f;sx[i]=r*cosf(a);sy[i]=r*sinf(a);}
 float tx8[8],ty8[8];for(int i=0;i<8;i++){tx8[i]=lr*cosf(i*.7853982f);ty8[i]=lr*sinf(i*.7853982f);}
 vector<Pyr>pc(nc),pl(nl);par(nc+nl,[&](int i){if(i<nc)build(cs[i],pc[i]);else build(lc[i-nc],pl[i-nc]);});
 const bool LY=layered(),TN=EX[8]>0||EX[9]>0||EX[10]>0||EX[11]>0;vector<float>VV((size_t)W*H*2,1.f);
 par(H,[&](int y){for(int x=0;x<W;x++){size_t p=(size_t)y*W+x;float*V=&VV[p*2];const float*Ps[2]={&PS[p*4],&PO[p*4]};for(int s=0;s<2;s++)if(Ps[s][3]>.004f&&nc&&!(s&&EX[13]>0&&!(EX[14]>0))){if(s&&EX[13]>0){float a=0,g=softk(Ps[s]);for(int i=0;i<NS;i++)a+=vis1(Ps[s],lx+sx[i]*g,ly+sy[i]*g,lz,cs+nc-1,1);V[s]=a/NS;continue;}const float sk=s?1.f:softk(Ps[s]),top=LY&&s?cs[0].z:1e9f;int q=quick(Ps[s],lx,ly,lz,lr*1.25f*sk,cs,pc.data(),nc,LY,top);if(q>=0){V[s]=q;continue;}auto vis=[&](float dx,float dy){return LY?visK(Ps[s],lx,ly,lz,dx,dy,cs,nc,top):vis1(Ps[s],lx+dx,ly+dy,lz,cs,nc);};float a=0;for(int i=0;i<8;i++)a+=vis(tx8[i]*1.25f*sk,ty8[i]*1.25f*sk);if(a<.002f||a>7.998f){V[s]=a/8;}else{a=0;for(int i=0;i<NS;i++)a+=vis(sx[i]*sk,sy[i]*sk);V[s]=a/NS;}}}});
 // how deep inside a shadow each point lies (small blurred copy), and the bumps the lamp shows in the plaster
 int w4=(W+3)/4,h4=(H+3)/4;vector<float>core,rel;if(TN){core.assign((size_t)w4*h4,0);vector<float>lo((size_t)w4*h4,0),tmp((size_t)w4*h4);auto lum=[&](size_t p){return .5f*KS[p*3]+.4f*KS[p*3+1]+.1f*KS[p*3+2];};
  par(h4,[&](int y){for(int x=0;x<w4;x++){float a=0,b=0;int n=0;for(int j=y*4;j<min(H,y*4+4);j++)for(int i=x*4;i<min(W,x*4+4);i++){size_t p=(size_t)j*W+i;a+=1-VV[p*2];b+=lum(p);n++;}core[(size_t)y*w4+x]=a/n;lo[(size_t)y*w4+x]=b/n;}});
  auto blur=[&](vector<float>&v,int r,int times){for(int t=0;t<times;t++){par(h4,[&](int y){float*s=&v[(size_t)y*w4],*d=&tmp[(size_t)y*w4];double a=0;for(int i=-r;i<=r;i++)a+=s[min(max(i,0),w4-1)];for(int x=0;x<w4;x++){d[x]=a/(2*r+1);a+=s[min(x+r+1,w4-1)]-s[max(x-r,0)];}});par(w4,[&](int x){double a=0;for(int i=-r;i<=r;i++)a+=tmp[(size_t)min(max(i,0),h4-1)*w4+x];for(int y=0;y<h4;y++){v[(size_t)y*w4+x]=a/(2*r+1);a+=tmp[(size_t)min(y+r+1,h4-1)*w4+x]-tmp[(size_t)max(y-r,0)*w4+x];}});}};
  blur(core,max(1,(int)(w4*.030f)),3);blur(lo,1,1);rel.assign((size_t)W*H,0);par(H,[&](int y){for(int x=0;x<W;x++){size_t p=(size_t)y*W+x;float a=(x-1.5f)/4,b=(y-1.5f)/4;int i=min(max((int)floorf(a),0),w4-2),j=min(max((int)floorf(b),0),h4-2);float fx=cl(a-i,0,1),fy=cl(b-j,0,1);float m=(lo[(size_t)j*w4+i]*(1-fx)+lo[(size_t)j*w4+i+1]*fx)*(1-fy)+(lo[(size_t)(j+1)*w4+i]*(1-fx)+lo[(size_t)(j+1)*w4+i+1]*fx)*fy;rel[p]=m>.01f?cl(lum(p)/m-1,-.35f,.35f):0;}});}
 par(H,[&](int y){uint32_t rs=(uint32_t)(y*7919+prm[14]*104729+1)*2654435761u;for(int x=0;x<W;x++){size_t p=(size_t)y*W+x;const float*V=&VV[p*2];const float*Ps[2]={&PS[p*4],&PO[p*4]};
  float T=0;if(nl){for(int s=0;s<(EX[13]>0?1:2);s++)if(Ps[s][3]>.004f){int q=quick(Ps[s],lx,ly,lz,lr*prm[21]*1.25f,lc,pl.data(),nl);if(q>=0){T+=(1-q)*Ps[s][3];continue;}float a=0;for(int i=0;i<8;i++)a+=1-vis1(Ps[s],lx+tx8[i]*prm[21]*1.25f,ly+ty8[i]*prm[21]*1.25f,lz,lc,nl);if(a>.002f&&a<7.998f){a=0;for(int i=0;i<NS;i+=2)a+=1-vis1(Ps[s],lx+sx[i]*prm[21],ly+sy[i]*prm[21],lz,lc,nl);a/=NS/2;}else a/=8;T+=a*Ps[s][3];}}
  float dw=0;if(prm[9]>0&&Ps[0][3]>.004f){float e=Ps[0][0]+(Ps[0][1])*prm[19]+Ps[0][2]*prm[20]-prm[8];dw=cl(e/prm[9]+.5f,0,1);dw=dw*dw*(3-2*dw);}
  float dO=0;if(prm[9]>0&&Ps[1][3]>.004f){float e=Ps[1][0]+Ps[1][1]*prm[19]+Ps[1][2]*prm[20]-prm[8];dO=cl(e/(prm[9]*3)+.5f,0,1);}
  float tn[3]={1,1,1};if(TN&&Ps[0][3]>.004f&&V[0]<.998f){float a=cl((x-1.5f)/4,0,w4-1.001f),b=cl((y-1.5f)/4,0,h4-1.001f);int i=min((int)a,w4-2),j=min((int)b,h4-2);float fx=a-i,fy=b-j;float k=(core[(size_t)j*w4+i]*(1-fx)+core[(size_t)j*w4+i+1]*fx)*(1-fy)+(core[(size_t)(j+1)*w4+i]*(1-fx)+core[(size_t)(j+1)*w4+i+1]*fx)*fy;
   bool wl=Ps[0][2]<lp[4]+.03f;float yy=Ps[0][1],sh=1-V[0];float m=1+EX[8]*(.62f-k);if(wl){m*=1-EX[9]*rel[p];m*=1-EX[11]*expf(-max(yy,0.f)/.10f);}else m*=1-EX[11]*.7f*expf(-max(Ps[0][2]-lp[4],0.f)/.12f);
   float up=wl?EX[10]*expf(-max(yy,0.f)/1.25f):0;const float wc[3]={1.f,.55f,.40f};for(int q=0;q<3;q++)tn[q]=1+sh*(m*(1+up*wc[q])-1);}
  float c[3];for(int i=0;i<3;i++){float f=F[p*3+i]*prm[5]*tn[i]*(1+dw*(prm[29+i]-1))*(1+(prm[15+i]-1)*(1-V[0]));if(EX[13]>0&&EX[14]>0)f*=1+(prm[15+i]*.60f-1)*(1-V[1]);c[i]=f+(KO[p*3+i]*V[1]*(1+dO*(prm[26+i]-1))+KS[p*3+i]*V[0])*prm[4];if(dw>0)c[i]+=KS[p*3+i]*prm[4]*dw*(prm[10+i]*(.10f+.90f*V[0])-V[0]);c[i]=max(0.f,c[i]*prm[6]-prm[18]);}
  if(EX[2]>0&&Ps[0][3]>.004f&&V[0]>.002f&&V[0]<.998f){float e=4*V[0]*(1-V[0])*EX[2]*Ps[0][3];c[0]*=1+.16f*e;c[1]*=1-.10f*e;c[2]*=1-.16f*e;}
  if(T>0){float al=(AL[p*3]+AL[p*3+1]+AL[p*3+2]);float g=prm[25]>0?cl(al/prm[25],.8f,1.15f):1;for(int i=0;i<3;i++)c[i]=c[i]*(1-T)+T*prm[22+i]*g;}
  if(st&&Ps[0][3]>.004f&&V[0]>.03f){float s=0;for(int i=0;i<8;i++)s+=1-vis1(Ps[0],lx+tx8[i]*.7f,ly+ty8[i]*.7f,lz,st,1);s*=EX[12]*.125f*Ps[0][3];c[0]*=1+.10f*s;c[1]*=1+1.15f*s;c[2]*=1-.10f*s;}
  float L=.2126f*c[0]+.7152f*c[1]+.0722f*c[2];rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;float n=((rs&0xffff)/65536.f+((rs>>16)&0xffff)/65536.f-1);
  for(int i=0;i<3;i++){float v=L+(c[i]-L)*prm[7];v=max(v,0.f);v=v<.6f?v:.6f+.4f*(1-expf(-(v-.6f)/.4f));v=v<=.0031308f?12.92f*v:1.055f*powf(v,1/2.4f)-.055f;v+=n*prm[13]*(.35f+.65f*(1-fabsf(2*v-1)));out[p*3+2-i]=(uint8_t)cl(v*255+.5f,0,255);}}});}
}

// where each pixel comes from when the camera moves for real. D: distance of every pixel of the still picture, below 0 where it can't be trusted.
// Near things win over far things. N gets the distance of every pixel of the new picture, -1 where something hidden came into view.
extern "C" void travelmap(const float*D,int w,int h,float f,float dolly,float truck,float rise,float*qx,float*qy,float*N,uint8_t*hole){
 const float cx=(w-1)*.5f,cy=(h-1)*.5f,FAR_=1e9f;for(size_t i=0;i<(size_t)w*h;i++)N[i]=FAR_;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float d=D[(size_t)y*w+x];if(d<=0)continue;float k=(d-dolly)/d;float X=cx+(x-cx-f*truck/d)/k,Y=cy+(y-cy+f*rise/d)/k;int i=(int)floorf(X),j=(int)floorf(Y);
  for(int b=0;b<2;b++)for(int a=0;a<2;a++){int I=i+a,J=j+b;if(I<0||J<0||I>=w||J>=h)continue;float&n=N[(size_t)J*w+I];if(d<n)n=d;}}
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){size_t p=(size_t)y*w+x;float d=N[p];hole[p]=d>=FAR_;if(hole[p]){N[p]=-1;qx[p]=x;qy[p]=y;continue;}float k=(d-dolly)/d;qx[p]=cx+(x-cx)*k+f*truck/d;qy[p]=cy+(y-cy)*k-f*rise/d;}
}

// colors the places that were hidden behind something before the camera moved. room: how far the bare wall or table would be at every pixel.
// Each gap looks up, down, left and right. If it meets the wall or the table, that is what it shows. Else it shows the farthest thing beside it.
// The color comes from the same surface in the same row, both sides mixed by how near they are. The thing in front never lends its color.
extern "C" void fillholes(const uint8_t*in,uint8_t*out,int w,int h,const float*N,const uint8_t*hole,const float*room,int reach){
 memcpy(out,in,(size_t)w*h*3);static const int dx[4]={-1,1,0,0},dy[4]={0,0,-1,1};vector<float> A((size_t)w*h,0),B((size_t)w*h,1e9f);vector<uint8_t> R((size_t)w*h,0);auto bare=[&](size_t q){return !hole[q]&&fabsf(N[q]-room[q])<.12f;};
 par(h,[&](int y){for(int x=0;x<w;x++){size_t p=(size_t)y*w+x;if(!hole[p])continue;for(int k=0;k<4;k++){int X=x,Y=y;while(X>=0&&Y>=0&&X<w&&Y<h&&hole[(size_t)Y*w+X])X+=dx[k],Y+=dy[k];if(X>=0&&Y>=0&&X<w&&Y<h){size_t q=(size_t)Y*w+X;A[p]=max(A[p],N[q]);B[p]=min(B[p],N[q]);if(bare(q))R[p]=1;}}}});
 par(h,[&](int y){for(int x=0;x<w;x++){size_t p=(size_t)y*w+x;if(!hole[p])continue;bool rm=R[p];if(!rm&&A[p]-B[p]<.35f)for(int X=max(0,x-reach/2);X<=min(w-1,x+reach/2)&&!rm;X++)rm=R[(size_t)y*w+X]; // a gap shut in between two things asks the gaps beside it
  double s[3]={0,0,0},W_=0;auto side=[&](int k,int up){int got=0,first=0,n=max(2,reach/24);double c[3]={0,0,0};int Y=y+up;if(Y<0||Y>=h)return;for(int i=1;i<=reach&&got<n;i++){int X=x+dx[k]*i;if(X<0||X>=w)break;size_t q=(size_t)Y*w+X;if(hole[q]||(rm?!bare(q):fabsf(N[q]-A[p])>.25f))continue;if(!got)first=i;got++;for(int b=0;b<3;b++)c[b]+=in[q*3+b];}
   if(got){double g=1.0/(first*(double)first);for(int b=0;b<3;b++)s[b]+=g*c[b]/got;W_+=g;}};
  side(0,0);side(1,0);for(int r=1;W_==0&&r<reach/3;r++){side(0,-r);side(1,-r);}if(W_>0)for(int b=0;b<3;b++)out[p*3+b]=(uint8_t)(s[b]/W_+.5);}});}
