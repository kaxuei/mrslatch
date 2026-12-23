// Finishing library: cleans the bounce light, casts the shadow cards with a real-size lamp, tone and grain.
// The fast twin of comp.cpp: 16 dots at a time, same formulas, same grain. The two differ by at most 1 step of 255. Needs AVX-512, see SPEED.md
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <immintrin.h>
#include <string>
#include <list>
#include <fcntl.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/stat.h>
using namespace std;
static int W,H;static float lp[8];static vector<float>F;static const float*KO,*KS,*PS,*PO,*AL,*NR; // only the bounce light is ever changed, the rest is read straight from the file
struct Map{string name;void*p;size_t n;ino_t ino;timespec t;};static list<Map> maps; // the last few drawings stay open
// extras for episode 6 on, all off by default. 0 edge softness at the foot, 1 softness gained per unit of height, 2 warmth in the soft edge, 3 softness farther back,
// 4..7 softness of each shadow layer, 8 deep heart and lighter thin parts, 9 plaster seen inside the shadow, 10 red light coming back up from the table, 11 dark line where wall meets table,
// 12 colored light through painted wings: the last light card is then a stain, not a hole
static float EX[16]={1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0};static bool layered(){return EX[4]>0||EX[5]>0||EX[6]>0||EX[7]>0;}static float lay(int k){return k<4&&EX[4+k]>0?EX[4+k]:1.f;}
static float softk(const float*P){return EX[1]==0?EX[0]:EX[0]+EX[1]*(P[1]>0?P[1]:0)+EX[3]*(P[2]<-.4f?-.4f-P[2]:0);}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
template<class Fn>static void par(int n,Fn f){atomic<int>i{0};auto w=[&](){int k;while((k=i++)<n)f(k);};static const int N=getenv("THREADS")?atoi(getenv("THREADS")):max(1,(int)thread::hardware_concurrency());vector<thread>t;for(int j=0;j<N;j++)t.emplace_back(w);for(auto&q:t)q.join();}
extern "C"{
void extras(const float*e){for(int i=0;i<16;i++)EX[i]=e[i];} // always 16 numbers
int load(const char*fn,int*wh){int fd=open(fn,O_RDONLY);if(fd<0)return 1;struct stat st;if(fstat(fd,&st)||st.st_size<40){close(fd);return 1;}auto it=maps.begin();for(;it!=maps.end();++it)if(it->name==fn&&it->ino==st.st_ino&&it->n==(size_t)st.st_size&&it->t.tv_sec==st.st_mtim.tv_sec&&it->t.tv_nsec==st.st_mtim.tv_nsec)break;
 if(it==maps.end()){void*p=mmap(nullptr,st.st_size,PROT_READ,MAP_SHARED|MAP_POPULATE,fd,0);if(p==MAP_FAILED){close(fd);return 1;}maps.push_front({fn,p,(size_t)st.st_size,st.st_ino,st.st_mtim});while(maps.size()>4){munmap(maps.back().p,maps.back().n);maps.pop_back();}}else maps.splice(maps.begin(),maps,it);close(fd);
 const char*b=(const char*)maps.front().p;int hd[2];memcpy(hd,b,8);W=hd[0];H=hd[1];memcpy(lp,b+8,32);size_t N=(size_t)W*H;if(maps.front().n<40+N*92)return 1;const float*f=(const float*)(b+40);F.assign(f,f+N*3);KO=f+N*3;KS=f+N*6;PS=f+N*9;PO=f+N*13;AL=f+N*17;NR=f+N*20;wh[0]=W;wh[1]=H;return 0;}
typedef __m512 V16;typedef __mmask16 M16;
static inline V16 S(float a){return _mm512_set1_ps(a);}
extern __m512 _ZGVeN16v_expf(__m512);extern __m512 _ZGVeN16vv_powf(__m512,__m512);
void clean(int iters,float sl){const size_t N=(size_t)W*H;vector<float> A(N*11);float*a=&A[0],*n=&A[N*3],*c=&A[N*6],*so=&A[N*9],*lu=&A[N*10];vector<float> B(N*3);float*b=B.data(); // one channel after the other, 16 dots at a time
 par(H,[&](int y){for(size_t i=(size_t)y*W;i<(size_t)(y+1)*W;i++){for(int k=0;k<3;k++){a[i+N*k]=F[i*3+k]/(AL[i*3+k]+.02f);n[i+N*k]=NR[i*3+k];c[i+N*k]=AL[i*3+k];}so[i]=PS[i*4+3];}});
 const float kr[3]={.375f,.25f,.0625f};
 for(int it=0;it<iters;it++){const int st=1<<it;par(H,[&](int y){for(size_t i=(size_t)y*W;i<(size_t)(y+1)*W;i++)lu[i]=(a[i]+a[i+N]+a[i+N*2])/3;});
  par(H,[&](int y){for(int x=0;x<W;x+=16){const size_t p=(size_t)y*W+x;const M16 m=W-x>=16?0xffff:(1<<(W-x))-1;auto L=[&](const float*q){return _mm512_maskz_loadu_ps(m,q+p);};const V16 l0=L(lu),n0=L(n),n1=L(n+N),n2=L(n+N*2),c0=L(c),c1=L(c+N),c2=L(c+N*2),s0=L(so),id=_mm512_div_ps(S(1),_mm512_mul_ps(S(sl*(it?1.f:2.f)),_mm512_add_ps(l0,S(.05f))));V16 w=S(0),r0=w,r1=w,r2=w;
   for(int j=-2;j<=2;j++){const int Y=y+j*st;if(Y<0||Y>=H)continue;for(int i=-2;i<=2;i++){const int X=x+i*st;M16 g=m;if(X<0)g&=X<=-16?0:(M16)(0xffff<<-X);if(X+16>W)g&=X>=W?0:(M16)(0xffff>>min(16,X+16-W));if(!g)continue;const float*o=(const float*)0+((ptrdiff_t)Y*W+X);auto K=[&](const float*q){return _mm512_maskz_loadu_ps(g,q+(o-(const float*)0));};
     auto sq=[&](V16 u,V16 v,V16 t){V16 d=_mm512_sub_ps(u,v);return _mm512_fmadd_ps(d,d,t);};V16 dn=sq(n2,K(n+N*2),sq(n1,K(n+N),sq(n0,K(n),S(0)))),da=sq(c2,K(c+N*2),sq(c1,K(c+N),sq(c0,K(c),S(0)))),ds=sq(s0,K(so),S(0)),dl=_mm512_mul_ps(_mm512_abs_ps(_mm512_sub_ps(l0,K(lu))),id);
     V16 e=_mm512_fmadd_ps(dn,S(18),_mm512_fmadd_ps(da,S(30),_mm512_fmadd_ps(ds,S(20),dl)));V16 ww=_mm512_maskz_mul_ps(g,S(kr[abs(i)]*kr[abs(j)]),_ZGVeN16v_expf(_mm512_sub_ps(S(0),e)));w=_mm512_add_ps(w,ww);r0=_mm512_fmadd_ps(ww,K(a),r0);r1=_mm512_fmadd_ps(ww,K(a+N),r1);r2=_mm512_fmadd_ps(ww,K(a+N*2),r2);}}
   V16 iw=_mm512_div_ps(S(1),w);_mm512_mask_storeu_ps(b+p,m,_mm512_mul_ps(r0,iw));_mm512_mask_storeu_ps(b+N+p,m,_mm512_mul_ps(r1,iw));_mm512_mask_storeu_ps(b+N*2+p,m,_mm512_mul_ps(r2,iw));}});swap(a,b);}
 par(H,[&](int y){for(size_t i=(size_t)y*W;i<(size_t)(y+1)*W;i++)for(int k=0;k<3;k++)F[i*3+k]=a[i+N*k]*(c[i+N*k]+.02f);});}
}
struct Card{float z,x0,x1,y0,y1;int w,h;const uint8_t*m;};
typedef __m512i I16;struct P3{V16 x,y,z,w;};struct C3{V16 c[3];};
static inline V16 cl(V16 x,V16 a,V16 b){return _mm512_min_ps(_mm512_max_ps(x,a),b);}
static inline V16 cl(V16 x,float a,float b){return cl(x,S(a),S(b));}
static inline V16 sel(M16 m,V16 a,V16 b){return _mm512_mask_blend_ps(m,b,a);}
static inline M16 lt(V16 a,V16 b){return _mm512_cmp_ps_mask(a,b,_CMP_LT_OQ);}
static inline I16 I(int a){return _mm512_set1_epi32(a);}
static inline P3 get4(const float*p,int n){__m512 a,b,c,d;if(n>=16){a=_mm512_loadu_ps(p);b=_mm512_loadu_ps(p+16);c=_mm512_loadu_ps(p+32);d=_mm512_loadu_ps(p+48);}else{float t[64]={0};memcpy(t,p,n*16);a=_mm512_loadu_ps(t);b=_mm512_loadu_ps(t+16);c=_mm512_loadu_ps(t+32);d=_mm512_loadu_ps(t+48);}
 const I16 e=_mm512_setr_epi32(0,4,8,12,16,20,24,28,1,5,9,13,17,21,25,29),o=_mm512_setr_epi32(2,6,10,14,18,22,26,30,3,7,11,15,19,23,27,31);__m512 ab=_mm512_permutex2var_ps(a,e,b),cd=_mm512_permutex2var_ps(c,e,d),ab2=_mm512_permutex2var_ps(a,o,b),cd2=_mm512_permutex2var_ps(c,o,d);
 return{_mm512_shuffle_f32x4(ab,cd,0x44),_mm512_shuffle_f32x4(ab,cd,0xEE),_mm512_shuffle_f32x4(ab2,cd2,0x44),_mm512_shuffle_f32x4(ab2,cd2,0xEE)};}
static inline C3 get3(const float*p,int n){__m512 a,b,c;if(n>=16){a=_mm512_loadu_ps(p);b=_mm512_loadu_ps(p+16);c=_mm512_loadu_ps(p+32);}else{float t[48]={0};memcpy(t,p,n*12);a=_mm512_loadu_ps(t);b=_mm512_loadu_ps(t+16);c=_mm512_loadu_ps(t+32);}
 C3 r;r.c[0]=_mm512_permutex2var_ps(_mm512_permutex2var_ps(a,_mm512_setr_epi32(0,3,6,9,12,15,18,21,24,27,30,0,0,0,0,0),b),_mm512_setr_epi32(0,1,2,3,4,5,6,7,8,9,10,17,20,23,26,29),c);
 r.c[1]=_mm512_permutex2var_ps(_mm512_permutex2var_ps(a,_mm512_setr_epi32(1,4,7,10,13,16,19,22,25,28,31,0,0,0,0,0),b),_mm512_setr_epi32(0,1,2,3,4,5,6,7,8,9,10,18,21,24,27,30),c);
 r.c[2]=_mm512_permutex2var_ps(_mm512_permutex2var_ps(a,_mm512_setr_epi32(2,5,8,11,14,17,20,23,26,29,0,0,0,0,0,0),b),_mm512_setr_epi32(0,1,2,3,4,5,6,7,8,9,16,19,22,25,28,31),c);return r;}
// A shadow card, with an empty rim so no lookup falls outside, and a pyramid of its darkest and lightest texels:
// a dot whose whole lamp-sized patch is empty (or solid) needs no lamp samples at all. Only real shadow edges take the slow road.
struct Pc{float z,x0,x1,y0,y1;int w,h,st;vector<uint8_t> d;vector<uint8_t> p;alignas(64) int off[16],pw[16];};
static void build(const Card&c,Pc&q){q.z=c.z;q.x0=c.x0;q.x1=c.x1;q.y0=c.y0;q.y1=c.y1;const int w=q.w=c.w,h=q.h=c.h;q.st=w+8;q.d.assign((size_t)q.st*(h+4)+8,0);for(int y=0;y<h;y++)memcpy(&q.d[(size_t)(y+2)*q.st+4],c.m+(size_t)y*w,w);
 int hh[9],o=0;for(int k=0;k<16;k++)q.off[k]=q.pw[k]=0;for(int k=2;k<9;k++){int b=1<<k;q.pw[k]=(w+b-1)/b;hh[k]=(h+b-1)/b;q.off[k]=o;o+=q.pw[k]*hh[k];}q.p.assign((size_t)o*2+8,0);
 vector<uint8_t> lo(w+3,255),hi(w+3,0);for(int y=0;y<h;y+=4){for(int x=0;x<w;x++){lo[x]=255;hi[x]=0;}for(int j=y;j<min(h,y+4);j++){const uint8_t*r=c.m+(size_t)j*w;uint8_t*a=lo.data(),*b=hi.data();for(int x=0;x<w;x++){a[x]=min(a[x],r[x]);b[x]=max(b[x],r[x]);}}lo[w]=lo[w+1]=lo[w+2]=255;hi[w]=hi[w+1]=hi[w+2]=0;
  uint8_t*t=&q.p[(size_t)(q.off[2]+(y>>2)*q.pw[2])*2];for(int x=0;x<q.pw[2];x++){const uint8_t*a=&lo[x*4],*b=&hi[x*4];t[x*2]=min(min(a[0],a[1]),min(a[2],a[3]));t[x*2+1]=max(max(b[0],b[1]),max(b[2],b[3]));}}
 for(int k=3;k<9;k++){const int W0=q.pw[k-1],H0=hh[k-1];const uint8_t*s=&q.p[(size_t)q.off[k-1]*2];uint8_t*t=&q.p[(size_t)q.off[k]*2];for(int y=0;y<hh[k];y++)for(int x=0;x<q.pw[k];x++){int a=255,b=0;for(int j=y*2;j<min(H0,y*2+2);j++)for(int i=x*2;i<min(W0,x*2+2);i++){const uint8_t*e=s+((size_t)j*W0+i)*2;a=min(a,(int)e[0]);b=max(b,(int)e[1]);}t[((size_t)y*q.pw[k]+x)*2]=a;t[((size_t)y*q.pw[k]+x)*2+1]=b;}}}
struct Quick{M16 dark,edge;M16 on[16];}; // dark: none of the lamp is seen. edge: some of it. on: which cards matter for which dots
static inline Quick quick(const P3&P,M16 m,float lx,float ly,float lz,V16 r,const Pc*cs,int n,bool own,V16 top){Quick R;R.dark=R.edge=0;for(int k=0;k<n;k++){R.on[k]=0;const Pc&c=cs[k];M16 g=m&(M16)~R.dark&lt(P.z,S(c.z-1e-3f))&(M16)~lt(top,S(c.z));if(!g)continue;const V16 t=_mm512_div_ps(_mm512_sub_ps(S(c.z),P.z),_mm512_sub_ps(S(lz),P.z));const float kx=c.w/(c.x1-c.x0),ky=c.h/(c.y1-c.y0);
  const V16 X=_mm512_mul_ps(_mm512_sub_ps(_mm512_fmadd_ps(_mm512_sub_ps(S(lx),P.x),t,P.x),S(c.x0)),S(kx)),Y=_mm512_mul_ps(_mm512_sub_ps(S(c.y1),_mm512_fmadd_ps(_mm512_sub_ps(S(ly),P.y),t,P.y)),S(ky)),rk=_mm512_mul_ps(_mm512_abs_ps(t),own?_mm512_mul_ps(r,S(lay(k))):r),rx=_mm512_fmadd_ps(rk,S(kx),S(1.6f)),ry=_mm512_fmadd_ps(rk,S(ky),S(1.6f));
  const V16 x0=_mm512_sub_ps(X,rx),x1=_mm512_add_ps(X,rx),y0=_mm512_sub_ps(Y,ry),y1=_mm512_add_ps(Y,ry),w=S(c.w),h=S(c.h),o=S(0);g&=(M16)~(lt(x1,o)|lt(y1,o)|(M16)~lt(x0,w)|(M16)~lt(y0,h));if(!g)continue;const M16 rim=lt(x0,o)|lt(y0,o)|(M16)~lt(x1,w)|(M16)~lt(y1,h);
  const I16 z=_mm512_setzero_si512(),a0=_mm512_max_epi32(z,_mm512_cvttps_epi32(x0)),a1=_mm512_min_epi32(I(c.w-1),_mm512_cvttps_epi32(x1)),b0=_mm512_max_epi32(z,_mm512_cvttps_epi32(y0)),b1=_mm512_min_epi32(I(c.h-1),_mm512_cvttps_epi32(y1)),sp=_mm512_max_epi32(_mm512_sub_epi32(a1,a0),_mm512_sub_epi32(b1,b0));
  I16 l=_mm512_max_epi32(I(2),_mm512_sub_epi32(I(32),_mm512_lzcnt_epi32(sp)));const M16 big=_mm512_cmpgt_epi32_mask(l,I(8));l=_mm512_min_epi32(l,I(8));const I16 of=_mm512_permutexvar_epi32(l,_mm512_load_si512(c.off)),pw=_mm512_permutexvar_epi32(l,_mm512_load_si512(c.pw));const I16 ca=_mm512_srlv_epi32(a0,l),cb=_mm512_srlv_epi32(a1,l),ra=_mm512_mullo_epi32(_mm512_srlv_epi32(b0,l),pw),rb=_mm512_mullo_epi32(_mm512_srlv_epi32(b1,l),pw);
  auto at=[&](I16 row,I16 col){return _mm512_mask_i32gather_epi32(z,g,_mm512_add_epi32(of,_mm512_add_epi32(row,col)),c.p.data(),2);};const I16 q0=at(ra,ca),q1=at(ra,cb),q2=at(rb,ca),q3=at(rb,cb),u=_mm512_or_si512(_mm512_or_si512(q0,q1),_mm512_or_si512(q2,q3)),v=_mm512_and_si512(_mm512_and_si512(q0,q1),_mm512_and_si512(q2,q3));
  const M16 some=(_mm512_test_epi32_mask(u,I(0xff00))|big)&g,all=_mm512_cmpeq_epi32_mask(_mm512_and_si512(v,I(0xff)),I(0xff))&g&(M16)~rim&(M16)~big;R.dark|=all;R.edge|=some&(M16)~all;R.on[k]=some&(M16)~all;}R.edge&=(M16)~R.dark;return R;}
// how much of the lamp 16 of its points see from one dot, through the cards that matter there
static inline V16 see(float px,float py,float pz,float lx,float ly,float lz,V16 dx,V16 dy,const Pc*cs,uint32_t on,bool own){V16 v=S(1);for(;on;on&=on-1){const int k=__builtin_ctz(on);const Pc&c=cs[k];const float s=own?lay(k):1.f,t=(c.z-pz)/(lz-pz),kx=c.w/(c.x1-c.x0),ky=c.h/(c.y1-c.y0);
  const V16 x=_mm512_fmadd_ps(dx,S(s*t*kx),S((px+(lx-px)*t-c.x0)*kx)),y=_mm512_fmadd_ps(dy,S(-s*t*ky),S((c.y1-(py+(ly-py)*t))*ky));const M16 in=lt(S(0),x)&lt(x,S(c.w))&lt(S(0),y)&lt(y,S(c.h));if(!in)continue;const V16 X=_mm512_sub_ps(x,S(.5f)),Y=_mm512_sub_ps(y,S(.5f)),xf=_mm512_floor_ps(X),yf=_mm512_floor_ps(Y),fx=_mm512_sub_ps(X,xf),fy=_mm512_sub_ps(Y,yf);
  const I16 i=_mm512_add_epi32(_mm512_mullo_epi32(_mm512_add_epi32(_mm512_cvtps_epi32(yf),I(2)),I(c.st)),_mm512_add_epi32(_mm512_cvtps_epi32(xf),I(4))),z=_mm512_setzero_si512(),a=_mm512_mask_i32gather_epi32(z,in,i,c.d.data(),1),b=_mm512_mask_i32gather_epi32(z,in,_mm512_add_epi32(i,I(c.st)),c.d.data(),1),f=I(255);
  auto two=[&](I16 q){V16 u=_mm512_cvtepi32_ps(_mm512_and_si512(q,f)),w=_mm512_cvtepi32_ps(_mm512_and_si512(_mm512_srli_epi32(q,8),f));return _mm512_fmadd_ps(_mm512_sub_ps(w,u),fx,u);};const V16 u=two(a),w=two(b);v=_mm512_fnmadd_ps(_mm512_mul_ps(_mm512_fmadd_ps(_mm512_sub_ps(w,u),fy,u),S(1/255.f)),v,v);}return v;}
extern "C"{
// prm: lampx,lampy,lampz,lampr, key gain, fill gain, exposure, sat, dawnEdgeX, dawnSoft, dawnR,G,B, grain, seed, shadowTintR,G,B, black, dawnSlope
void blendF(const float*other,float t){size_t N=(size_t)W*H*3;for(size_t i=0;i<N;i++)F[i]=F[i]*(1-t)+other[i]*t;}
const float*ptr(int k){const float*b[]={F.data(),KO,KS,PS,PO,AL,NR};return b[k];}
// lc: cards that let extra warm light through (words, keyholes)
void shade(const float*prm,const Card*cs,int nc,const Card*lc,int nl,uint8_t*out){const Card*st=EX[12]>0&&nl>1?&lc[--nl]:nullptr;const float lx=prm[0],ly=prm[1],lz=prm[2],lr=prm[3];const int NS=64;alignas(64) float sx[NS],sy[NS],hx[NS/2],hy[NS/2],tx8[16],ty8[16];for(int i=0;i<NS;i++){float r=sqrtf((i+.5f)/NS)*lr,a=i*2.399963f;sx[i]=r*cosf(a);sy[i]=r*sinf(a);if(!(i&1)){hx[i/2]=sx[i];hy[i/2]=sy[i];}}
 for(int i=0;i<16;i++){tx8[i]=lr*cosf(i*.7853982f);ty8[i]=lr*sinf(i*.7853982f);}const V16 TX=_mm512_load_ps(tx8),TY=_mm512_load_ps(ty8);const M16 E8=0xff;
 vector<Pc>pc(nc),pl(nl),ps(st?1:0);par(nc+nl+(st?1:0),[&](int i){if(i<nc)build(cs[i],pc[i]);else if(i<nc+nl)build(lc[i-nc],pl[i-nc]);else build(*st,ps[0]);});
 const bool LY=layered(),TN=EX[8]>0||EX[9]>0||EX[10]>0||EX[11]>0,own=EX[13]>0;const size_t N=(size_t)W*H;static vector<float> V0,V1;V0.assign(N+16,1.f);V1.assign(N+16,1.f);const V16 one=S(1),zero=S(0);
 const float z0=nc?cs[0].z:0;const bool over=own&&EX[14]>0&&nc>0; // over: the last dark card is the viewer, who shades the real objects too
 par(H,[&](int y){for(int x=0;x<W;x+=16){const size_t p=(size_t)y*W+x;const int n=min(16,W-x);const M16 all=(1u<<n)-1;for(int s=0;s<(own&&!over?1:2);s++){if(!nc)break;const bool Y=s&&over;const Pc*cd=pc.data()+(Y?nc-1:0);const int nd=Y?1:nc;const bool each=LY&&!Y;const P3 P=get4((s?PO:PS)+p*4,n);const M16 m=all&lt(S(.004f),P.w);if(!m)continue;
   const V16 sk=s&&!Y?one:EX[1]==0?S(EX[0]):_mm512_fmadd_ps(S(EX[1]),_mm512_max_ps(P.y,zero),_mm512_fmadd_ps(S(EX[3]),_mm512_max_ps(_mm512_sub_ps(S(-.4f),P.z),zero),S(EX[0])));Quick q=quick(P,m,lx,ly,lz,_mm512_mul_ps(sk,S(lr*1.25f)),cd,nd,each,S(each&&s?z0:1e9f));
   alignas(64) float v[16];_mm512_store_ps(v,_mm512_mask_mov_ps(one,q.dark,zero));if(q.edge){alignas(64) float a[4][16];_mm512_store_ps(a[0],P.x);_mm512_store_ps(a[1],P.y);_mm512_store_ps(a[2],P.z);_mm512_store_ps(a[3],sk);
    for(uint32_t b=q.edge;b;b&=b-1){const int i=__builtin_ctz(b);uint32_t on=0;for(int k=0;k<nd;k++)on|=(uint32_t)(q.on[k]>>i&1)<<k;const float k=a[3][i];float e=_mm512_mask_reduce_add_ps(E8,see(a[0][i],a[1][i],a[2][i],lx,ly,lz,_mm512_mul_ps(TX,S(1.25f*k)),_mm512_mul_ps(TY,S(1.25f*k)),cd,on,each));
     if(e<.002f||e>7.998f)e/=8;else{V16 t=zero;for(int j=0;j<NS;j+=16)t=_mm512_add_ps(t,see(a[0][i],a[1][i],a[2][i],lx,ly,lz,_mm512_mul_ps(_mm512_load_ps(sx+j),S(k)),_mm512_mul_ps(_mm512_load_ps(sy+j),S(k)),cd,on,each));e=_mm512_reduce_add_ps(t)/NS;}v[i]=e;}}
   _mm512_mask_storeu_ps(&(s?V1:V0)[p],all,_mm512_load_ps(v));}}});
 // how deep inside a shadow each point lies (small blurred copy), and the bumps the lamp shows in the plaster
 const int w4=(W+3)/4,h4=(H+3)/4;vector<float>core,lo;if(TN){core.assign((size_t)w4*h4+8,0);lo.assign((size_t)w4*h4+8,0);vector<float> tmp((size_t)w4*h4);auto lum=[&](size_t p){return .5f*KS[p*3]+.4f*KS[p*3+1]+.1f*KS[p*3+2];};
  par(h4,[&](int y){for(int x=0;x<w4;x++){float a=0,b=0;int n=0;for(int j=y*4;j<min(H,y*4+4);j++)for(int i=x*4;i<min(W,x*4+4);i++){size_t p=(size_t)j*W+i;a+=1-V0[p];b+=lum(p);n++;}core[(size_t)y*w4+x]=a/n;lo[(size_t)y*w4+x]=b/n;}});
  auto blur=[&](vector<float>&v,int r,int times){for(int t=0;t<times;t++){par(h4,[&](int y){float*s=&v[(size_t)y*w4],*d=&tmp[(size_t)y*w4];double a=0;for(int i=-r;i<=r;i++)a+=s[min(max(i,0),w4-1)];for(int x=0;x<w4;x++){d[x]=a/(2*r+1);a+=s[min(x+r+1,w4-1)]-s[max(x-r,0)];}});vector<double> a(w4,0);for(int i=-r;i<=r;i++){const float*q=&tmp[(size_t)min(max(i,0),h4-1)*w4];for(int x=0;x<w4;x++)a[x]+=q[x];}for(int y=0;y<h4;y++){float*d=&v[(size_t)y*w4];const float*u=&tmp[(size_t)min(y+r+1,h4-1)*w4],*l=&tmp[(size_t)max(y-r,0)*w4];for(int x=0;x<w4;x++){d[x]=a[x]/(2*r+1);a[x]+=u[x]-l[x];}}}};
  blur(core,max(1,(int)(w4*.030f)),3);blur(lo,1,1);}
 const I16 up=_mm512_setr_epi32(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15);auto grid=[&](const vector<float>&g,int y,V16 a,float b){int j=min(max((int)floorf(b),0),h4-2);const V16 fy=S(cl(b-j,0,1));const I16 i=_mm512_min_epi32(_mm512_max_epi32(_mm512_cvtps_epi32(_mm512_floor_ps(a)),I(0)),I(w4-2));const V16 fx=cl(_mm512_sub_ps(a,_mm512_cvtepi32_ps(i)),0,1);const float*r=&g[(size_t)j*w4],*s=r+w4;auto row=[&](const float*q){V16 u=_mm512_i32gather_ps(i,q,4),v=_mm512_i32gather_ps(i,q+1,4);return _mm512_fmadd_ps(_mm512_sub_ps(v,u),fx,u);};V16 u=row(r),v=row(s);return _mm512_fmadd_ps(_mm512_sub_ps(v,u),fy,u);};
 par(H,[&](int y){volatile float g1=fmaf(prm[14],104729.f,1.f),g2=g1+y*7919;uint32_t rs=(uint32_t)g2*2654435761u;for(int x=0;x<W;x+=16){const size_t p=(size_t)y*W+x;const int n=min(16,W-x);const M16 all=(1u<<n)-1;const P3 A=get4(PS+p*4,n);P3 B;const bool two=!own||prm[9]>0;if(two)B=get4(PO+p*4,n);else B.w=zero;const M16 ma=all&lt(S(.004f),A.w),mb=two?all&lt(S(.004f),B.w):0;const V16 v0=_mm512_loadu_ps(&V0[p]),v1=_mm512_loadu_ps(&V1[p]);
  V16 T=zero;if(nl)for(int s=0;s<(own?1:2);s++){const P3&P=s?B:A;const M16 m=s?mb:ma;if(!m)continue;Quick q=quick(P,m,lx,ly,lz,S(lr*prm[21]*1.25f),pl.data(),nl,false,S(1e9f));alignas(64) float t[16];_mm512_store_ps(t,_mm512_maskz_mov_ps(q.dark,one));if(q.edge){alignas(64) float a[3][16];_mm512_store_ps(a[0],P.x);_mm512_store_ps(a[1],P.y);_mm512_store_ps(a[2],P.z);for(uint32_t b=q.edge;b;b&=b-1){const int i=__builtin_ctz(b);uint32_t on=0;for(int k=0;k<nl;k++)on|=(uint32_t)(q.on[k]>>i&1)<<k;const V16 k=S(prm[21]);float e=8-_mm512_mask_reduce_add_ps(E8,see(a[0][i],a[1][i],a[2][i],lx,ly,lz,_mm512_mul_ps(TX,S(prm[21]*1.25f)),_mm512_mul_ps(TY,S(prm[21]*1.25f)),pl.data(),on,false));
    if(e>.002f&&e<7.998f){V16 u=zero;for(int j=0;j<NS/2;j+=16)u=_mm512_add_ps(u,see(a[0][i],a[1][i],a[2][i],lx,ly,lz,_mm512_mul_ps(_mm512_load_ps(hx+j),k),_mm512_mul_ps(_mm512_load_ps(hy+j),k),pl.data(),on,false));e=1-_mm512_reduce_add_ps(u)/(NS/2);}else e/=8;t[i]=e;}}T=_mm512_fmadd_ps(_mm512_load_ps(t),P.w,T);}
  V16 dw=zero,dO=zero;if(prm[9]>0){auto e=[&](const P3&P,float k,M16 m){V16 d=_mm512_sub_ps(_mm512_fmadd_ps(P.y,S(prm[19]),_mm512_fmadd_ps(P.z,S(prm[20]),P.x)),S(prm[8]));return _mm512_maskz_mov_ps(m,cl(_mm512_fmadd_ps(d,S(1/(prm[9]*k)),S(.5f)),0,1));};dw=e(A,1,ma);dw=_mm512_mul_ps(_mm512_mul_ps(dw,dw),_mm512_fnmadd_ps(S(2),dw,S(3)));dO=e(B,3,mb);}
  const C3 ks=get3(KS+p*3,n),ko=get3(KO+p*3,n),f=get3(&F[p*3],n);V16 tn[3]={one,one,one};const M16 in=TN?ma&lt(v0,S(.998f)):0;const V16 xx=_mm512_mul_ps(_mm512_add_ps(_mm512_cvtepi32_ps(_mm512_add_epi32(I(x),up)),S(-1.5f)),S(.25f));const float yb=(y-1.5f)/4;
  if(in){const V16 k=grid(core,y,cl(xx,0,w4-1.001f),cl(yb,0,h4-1.001f)),lm=_mm512_fmadd_ps(ks.c[0],S(.5f),_mm512_fmadd_ps(ks.c[1],S(.4f),_mm512_mul_ps(ks.c[2],S(.1f)))),mm=grid(lo,y,xx,yb),rel=_mm512_maskz_mov_ps(lt(S(.01f),mm),cl(_mm512_sub_ps(_mm512_div_ps(lm,mm),one),-.35f,.35f));const M16 wl=lt(A.z,S(lp[4]+.03f));const V16 yy=_mm512_max_ps(A.y,zero),sh=_mm512_sub_ps(one,v0);V16 m=_mm512_fmadd_ps(S(EX[8]),_mm512_sub_ps(S(.62f),k),one);
   const V16 dd=sel(wl,_mm512_mul_ps(yy,S(-1/.10f)),_mm512_mul_ps(_mm512_max_ps(_mm512_sub_ps(A.z,S(lp[4])),zero),S(-1/.12f)));m=_mm512_mask_mul_ps(m,wl,m,_mm512_fnmadd_ps(S(EX[9]),rel,one));m=_mm512_mul_ps(m,_mm512_fnmadd_ps(sel(wl,S(EX[11]),S(EX[11]*.7f)),_ZGVeN16v_expf(dd),one));const V16 u=_mm512_maskz_mul_ps(wl,S(EX[10]),_ZGVeN16v_expf(_mm512_mul_ps(yy,S(-1/1.25f))));const float wc[3]={1.f,.55f,.40f};
   for(int q=0;q<3;q++)tn[q]=_mm512_mask_fmadd_ps(sh,in,_mm512_fmsub_ps(m,_mm512_fmadd_ps(u,S(wc[q]),one),one),one),tn[q]=_mm512_mask_mov_ps(one,in,tn[q]);}
  V16 c[3];const V16 iv=_mm512_sub_ps(one,v0);for(int i=0;i<3;i++){V16 g=_mm512_mul_ps(_mm512_mul_ps(f.c[i],S(prm[5])),tn[i]);g=_mm512_mul_ps(g,_mm512_mul_ps(_mm512_fmadd_ps(dw,S(prm[29+i]-1),one),_mm512_fmadd_ps(S(prm[15+i]-1),iv,one)));if(over)g=_mm512_mul_ps(g,_mm512_fmadd_ps(S(prm[15+i]*.60f-1),_mm512_sub_ps(one,v1),one));V16 k=_mm512_fmadd_ps(_mm512_mul_ps(ko.c[i],v1),_mm512_fmadd_ps(dO,S(prm[26+i]-1),one),_mm512_mul_ps(ks.c[i],v0));c[i]=_mm512_fmadd_ps(k,S(prm[4]),g);
   if(prm[9]>0)c[i]=_mm512_fmadd_ps(_mm512_mul_ps(_mm512_mul_ps(ks.c[i],S(prm[4])),dw),_mm512_fmsub_ps(S(prm[10+i]),_mm512_fmadd_ps(S(.90f),v0,S(.10f)),v0),c[i]);c[i]=_mm512_max_ps(zero,_mm512_fmsub_ps(c[i],S(prm[6]),S(prm[18])));}
  if(EX[2]>0){const M16 m=ma&lt(S(.002f),v0)&lt(v0,S(.998f));if(m){const V16 e=_mm512_mul_ps(_mm512_mul_ps(_mm512_mul_ps(S(4*EX[2]),v0),iv),A.w);c[0]=_mm512_mask_mul_ps(c[0],m,c[0],_mm512_fmadd_ps(e,S(.16f),one));c[1]=_mm512_mask_mul_ps(c[1],m,c[1],_mm512_fmadd_ps(e,S(-.10f),one));c[2]=_mm512_mask_mul_ps(c[2],m,c[2],_mm512_fmadd_ps(e,S(-.16f),one));}}
  if(const M16 m=all&lt(zero,T)){V16 g=one;if(prm[25]>0){const C3 a=get3(AL+p*3,n);g=cl(_mm512_mul_ps(_mm512_add_ps(a.c[0],_mm512_add_ps(a.c[1],a.c[2])),S(1/prm[25])),.8f,1.15f);}for(int i=0;i<3;i++)c[i]=_mm512_mask_fmadd_ps(c[i],m,_mm512_sub_ps(one,T),_mm512_mul_ps(_mm512_mul_ps(T,S(prm[22+i])),g));}
  if(st){const M16 m=ma&lt(S(.03f),v0);if(m){Quick q=quick(A,m,lx,ly,lz,S(lr*.7f),ps.data(),1,false,S(1e9f));const M16 any=q.dark|q.edge;if(any){alignas(64) float t[16]={0},a[3][16];_mm512_store_ps(a[0],A.x);_mm512_store_ps(a[1],A.y);_mm512_store_ps(a[2],A.z);for(uint32_t b=any;b;b&=b-1){const int i=__builtin_ctz(b);t[i]=8-_mm512_mask_reduce_add_ps(E8,see(a[0][i],a[1][i],a[2][i],lx,ly,lz,_mm512_mul_ps(TX,S(.7f)),_mm512_mul_ps(TY,S(.7f)),ps.data(),1,false));}
    const V16 s=_mm512_mul_ps(_mm512_mul_ps(_mm512_load_ps(t),S(EX[12]*.125f)),A.w);c[0]=_mm512_mask_mul_ps(c[0],any,c[0],_mm512_fmadd_ps(s,S(.10f),one));c[1]=_mm512_mask_mul_ps(c[1],any,c[1],_mm512_fmadd_ps(s,S(1.15f),one));c[2]=_mm512_mask_mul_ps(c[2],any,c[2],_mm512_fmadd_ps(s,S(-.10f),one));}}}
  const V16 L=_mm512_fmadd_ps(c[0],S(.2126f),_mm512_fmadd_ps(c[1],S(.7152f),_mm512_mul_ps(c[2],S(.0722f))));alignas(64) uint32_t g[16];for(int i=0;i<n;i++){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;g[i]=rs;}const I16 G=_mm512_load_si512(g);const V16 no=_mm512_sub_ps(_mm512_mul_ps(_mm512_add_ps(_mm512_cvtepi32_ps(_mm512_and_si512(G,I(0xffff))),_mm512_cvtepi32_ps(_mm512_srli_epi32(G,16))),S(1/65536.f)),one);
  uint8_t t[3][16];for(int i=0;i<3;i++){V16 v=_mm512_max_ps(_mm512_fmadd_ps(_mm512_sub_ps(c[i],L),S(prm[7]),L),zero);v=sel(lt(v,S(.6f)),v,_mm512_fmadd_ps(S(.4f),_mm512_sub_ps(one,_ZGVeN16v_expf(_mm512_mul_ps(_mm512_sub_ps(S(.6f),v),S(2.5f)))),S(.6f)));v=sel(lt(S(.0031308f),v),_mm512_fmsub_ps(S(1.055f),_ZGVeN16vv_powf(_mm512_max_ps(v,S(1e-6f)),S(1/2.4f)),S(.055f)),_mm512_mul_ps(v,S(12.92f)));
   v=_mm512_fmadd_ps(_mm512_mul_ps(no,S(prm[13])),_mm512_fmadd_ps(S(.65f),_mm512_sub_ps(one,_mm512_abs_ps(_mm512_fmsub_ps(S(2),v,one))),S(.35f)),v);_mm_storeu_si128((__m128i*)t[i],_mm512_cvtepi32_epi8(_mm512_cvttps_epi32(cl(_mm512_fmadd_ps(v,S(255),S(.5f)),0,255))));}
  uint8_t*o=out+p*3;for(int i=0;i<n;i++){o[i*3]=t[2][i];o[i*3+1]=t[1][i];o[i*3+2]=t[0][i];}}});}
}

// where each pixel comes from when the camera moves for real. D: distance of every pixel of the still picture, below 0 where it can't be trusted.
// Near things win over far things. N gets the distance of every pixel of the new picture, -1 where something hidden came into view.
extern "C" void travelmap(const float*D,int w,int h,float f,float dolly,float truck,float rise,float*qx,float*qy,float*N,uint8_t*hole){
 const float cx=(w-1)*.5f,cy=(h-1)*.5f,FAR_=1e9f;for(size_t i=0;i<(size_t)w*h;i++)N[i]=FAR_;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){float d=D[(size_t)y*w+x];if(d<=0)continue;float k=(d-dolly)/d;float X=cx+(x-cx-f*truck/d)/k,Y=cy+(y-cy+f*rise/d)/k;int i=(int)floorf(X),j=(int)floorf(Y);
  for(int b=0;b<2;b++)for(int a=0;a<2;a++){int I=i+a,J=j+b;if(I<0||J<0||I>=w||J>=h)continue;float&n=N[(size_t)J*w+I];if(d<n)n=d;}}
 const __m512 X0=_mm512_setr_ps(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15),far=_mm512_set1_ps(FAR_),mone=_mm512_set1_ps(-1);
 for(int y=0;y<h;y++){const __m512 yy=_mm512_set1_ps(y),y0=_mm512_set1_ps(y-cy);for(int x=0;x<w;x+=16){size_t p=(size_t)y*w+x;__mmask16 m=w-x>=16?0xffff:(1<<(w-x))-1;__m512 d=_mm512_maskz_loadu_ps(m,N+p);__mmask16 ho=_mm512_mask_cmp_ps_mask(m,d,far,_CMP_GE_OQ);_mm_mask_storeu_epi8(hole+p,m,_mm_maskz_set1_epi8(ho,1));__m512 xx=_mm512_add_ps(_mm512_set1_ps(x),X0),iv=_mm512_div_ps(_mm512_set1_ps(1),d),k=_mm512_mul_ps(_mm512_sub_ps(d,_mm512_set1_ps(dolly)),iv);
  __m512 a=_mm512_fmadd_ps(_mm512_set1_ps(f*truck),iv,_mm512_fmadd_ps(_mm512_sub_ps(xx,_mm512_set1_ps(cx)),k,_mm512_set1_ps(cx))),b=_mm512_fnmadd_ps(_mm512_set1_ps(f*rise),iv,_mm512_fmadd_ps(y0,k,_mm512_set1_ps(cy)));_mm512_mask_storeu_ps(qx+p,m,_mm512_mask_blend_ps(ho,a,xx));_mm512_mask_storeu_ps(qy+p,m,_mm512_mask_blend_ps(ho,b,yy));_mm512_mask_storeu_ps(N+p,ho,mone);}}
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
