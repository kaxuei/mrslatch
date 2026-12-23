R='/home/user/mrslatch/old-mrs-latch/rt.cpp';s=open(R).read()
shapes=r'''
// ---- previews of new ideas
static float stumpD(const Obj&o,V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z),an=atan2f(p.z,p.x),cx=r>1e-4f?p.x/r:1,cz=r>1e-4f?p.z/r:0;float H=.60f+.05f*p.x+.010f*noise(V{p.x*5.f,1,p.z*5.f});float y=max(p.y,0.f);
 float root=.20f*expf(-y*6.5f)*(.35f+.65f*sstep(-.2f,1.f,sinf(an*5.f+.9f+.8f*sinf(an*2.f))));float q=an*17.f+3.4f*noise(V{cx*2.6f+5,y*2.2f,cz*2.6f+5});float bark=.046f*powf(fabsf(sinf(q)),.7f)*(.6f+.6f*noise(V{cx*7.f+9,y*5.f,cz*7.f+9}))+.020f*fbm(V{cx*12.f+9,y*12.f,cz*12.f+9},3);
 float d=smax((r-(.545f+root+bark-.03f*y))*.62f,p.y-H,.012f);return max(d,-p.y);}
static float axeD(V p,int&part){part=1;float x=p.x;float cy=.045f*sinf(x*3.2f)-.05f*x*x;float w=mixf(.052f,.042f,sstep(.0f,.9f,x))+.030f*sstep(1.30f,1.50f,x);V h{x-clampf(x,-.12f,1.50f),(p.y-.30f-cy)/1.f,p.z*1.55f};float d=(len(h)-w)*.62f;
 float y=p.y-.30f;float u=clampf((.12f-y)/.44f,0,1);float hw=mixf(.082f,.185f,u*u)-.0f;float ed=-.32f+.55f*x*x*1.6f;float th=mixf(.064f,.004f,sstep(.18f,1.f,u));float e=max(max(fabsf(x)-hw,fabsf(p.z)-th),max(y-.125f,ed-y));e*=.7f;if(e<d){d=e;part=2;}return d;}
static float colD(V p,int&part){part=1;float r=sqrtf(p.x*p.x+p.z*p.z),R=.70f,l=len(p);float d=fabsf(l-R)-.013f;d=max(d,p.y+.004f);
 float pol=atan2f(r,-p.y),dp=.168f;int k=(int)floorf(pol/dp+.5f);if(k>=0&&k<=7){float pk=k*dp,sp=sinf(pk),cp=-cosf(pk);int n=k==0?1:(int)floorf(6.2831853f*sp/.185f+.5f);float an=atan2f(p.z,p.x),st=6.2831853f/n,of=(k&1)*.5f;float j=floorf(an/st-of+.5f)+of;float a=j*st;V c{sp*cosf(a),cp,sp*sinf(a)};float hd=len(p*(1/max(l,1e-4f))-c)*R;d=max(d,(.030f-hd)*.9f);}
 float rm=sqrtf((r-R-.008f)*(r-R-.008f)+p.y*p.y)-.026f;if(rm<d){d=rm;part=2;}float f=max(fabsf(r-.30f-.04f*(-p.y-.62f))-.014f,max(-p.y-.755f,p.y+.62f));if(f<d){d=f;part=2;}
 float hx=fabsf(p.x)-R-.030f,hz=p.z;float t=sqrtf(hx*hx*1.9f+hz*hz);float h=sqrtf((t-.17f)*(t-.17f)+(p.y+.02f)*(p.y+.02f))-.024f;h=max(h,-hx-.02f);if(h<d){d=h;part=2;}return d*.85f;}
static float sealD(const Obj&o,V p,int&part){part=2;p.y-=.88f;float r=sqrtf(p.x*p.x+p.y*p.y);float h=r<.90f?o.tex.s(.5f+p.x/1.76f,.5f-p.y/1.76f,0):0;float fr=.030f+.105f*h;float d=smax(r-.86f,max(p.z-fr,-p.z-.060f),.012f)*.55f;return d;}
static float houseD(const Obj&o,V p,int&part){part=2;float h=o.tex.s(.5f+p.x/1.36f,1-p.y/1.96f,0);float z=p.z-(.02f+.26f*h);float d=max(max(fabsf(p.x)-.68f,p.y-1.955f),max(z,-p.z-.05f));return max(d,-p.y)*.26f;}
'''
s=s.replace('static float sdf(const Obj&o,V p,int&part){part=1;switch(o.type){',shapes+'static float sdf(const Obj&o,V p,int&part){part=1;switch(o.type){case 45:return stumpD(o,p,part);case 46:return axeD(p,part);case 47:return colD(p,part);case 48:return sealD(o,p,part);case 49:return houseD(o,p,part);',1)
mats=r'''
 if(o.type==45){float r=sqrtf(lp.x*lp.x+lp.z*lp.z),an=atan2f(lp.z,lp.x);float n=fbm(lp*6.f,4),n2=noise(lp*55.f);bool top=ln.y>.72f&&lp.y>.50f;if(top){float rr=r+.05f*noise(V{lp.x*3.f,2,lp.z*3.f});float g=.5f+.5f*sinf(rr*92.f+2.f*n);float cr=sstep(.022f,.004f,fabsf(sinf(an*2.5f+.6f)*r*.35f))*sstep(.05f,.2f,r);m.alb=mixv(V{.52f,.355f,.19f},V{.30f,.175f,.080f},g*.75f)*(.80f+.35f*n2);m.alb=m.alb*(1-.75f*cr)*(1-.55f*sstep(.50f,.60f,r));m.rough=.85f;m.spec=.02f;return;}
  float cav=sstep(.30f,.62f,noise(lp*V{16.f,4.f,16.f}));m.alb=mixv(V{.075f,.052f,.036f},V{.245f,.180f,.125f},cav*.8f+.2f*n)*(.7f+.6f*n2);float ms=sstep(.50f,.62f,fbm(lp*4.f+V{3,0,1},4)+.16f*sstep(.40f,.05f,lp.y)-.03f);m.alb=mixv(m.alb,V{.105f,.165f,.045f}*(.6f+.8f*n2),ms*.85f);m.rough=.95f;m.spec=.01f;return;}
 if(o.type==46){float n=fbm(lp*9.f,4),n2=noise(lp*60.f);if(part==1){float g=noise(V{lp.x*5.f,lp.y*70.f,lp.z*70.f});m.alb=mixv(V{.60f,.41f,.215f},V{.36f,.215f,.100f},g*.8f)*(.82f+.3f*n2);float gr=sstep(1.0f,1.3f,lp.x)+sstep(.35f,.12f,lp.x)*.6f;m.alb=m.alb*(1-.38f*gr*(.5f+n));m.spec=.05f;m.rough=.42f;return;}
  float y=lp.y-.30f;float ed=sstep(-.16f,-.21f,y);float ru=sstep(.46f,.62f,n+.05f)*(1-ed);m.metal=1;m.spec=1;m.alb=mixv(V{.30f,.29f,.29f},V{.80f,.79f,.78f},ed)*(.75f+.35f*n2);m.rough=mixf(.42f,.20f,ed);if(ru>.4f){m.metal=0;m.spec=.02f;m.rough=.9f;m.alb=V{.26f,.105f,.045f}*(.6f+.7f*n2);}return;}
 if(o.type==47){float n=fbm(lp*7.f,4),n2=noise(lp*34.f);float chip=sstep(.60f,.63f,fbm(lp*9.f+V{2,5,1},4)*.90f+(part==2?.12f:0.f));V c=part==2?V{.045f,.085f,.23f}:V{.86f,.81f,.70f}*(.93f+.10f*n);if(part!=2){float st=sstep(.50f,.78f,fbm(lp*4.f,4));c=c*V{1-.10f*st,1-.18f*st,1-.24f*st};}m.alb=mixv(c,V{.045f,.032f,.030f}*(.7f+.9f*n2),chip);m.spec=mixf(.055f,.03f,chip);m.rough=mixf(.15f+.10f*n,.65f,chip);return;}
 if(o.type==48){float u=.5f+lp.x/1.76f,v=.5f-(lp.y-.88f)/1.76f,e=.006f;float h=o.tex.s(u,v,0),a=.25f*(o.tex.s(u+e,v,0)+o.tex.s(u-e,v,0)+o.tex.s(u,v+e,0)+o.tex.s(u,v-e,0));float cav=clampf((a-h)*9.f,0,1),rid=clampf((h-a)*9.f,0,1);float g=noise(V{lp.x*30.f,lp.y*3.5f,lp.z*30.f}),n2=noise(lp*60.f),n=fbm(lp*5.f,4);V c=mixv(V{.27f,.118f,.040f},V{.125f,.048f,.017f},g*.7f+.3f*n)*(.82f+.3f*n2);c=mixv(c,V{.46f,.245f,.095f},rid*.55f);c=c*(1-.78f*cav);m.alb=c;m.spec=.026f;m.rough=.46f+.12f*n;return;}
 if(o.type==49){float u=.5f+lp.x/1.36f,v=1-lp.y/1.96f,n2=noise(lp*70.f);if(lp.z<.0f){m.alb=V{.30f,.19f,.10f}*(.7f+.5f*n2);m.rough=.9f;return;}m.alb=V{powf(o.tex2.s(u,v,0),2.2f),powf(o.tex2.s(u,v,1),2.2f),powf(o.tex2.s(u,v,2),2.2f)}*(.90f+.18f*n2);m.rough=.8f;m.spec=.025f;return;}
'''
k='static void objMat(const Obj&o,V lp,V ln,Hit&h,V&nl){int part;sdf(o,lp,part);Mat&m=h.m;m=Mat();nl=ln;'
assert k in s;s=s.replace(k,k+mats,1)
sc=r'''
 if(sc=="fhide"){blue();mid();float k=1.42f;put(45,{-.10f,0,.42f},.5f,0,k,{-.95f,-.02f,-.95f},{.95f,.72f,.95f},0,0,.7f,.55f);float a=.72f;put(46,{-.22f,.60f*k-.10f,.52f},.42f,a,1.42f,{-.24f,-.10f,-.10f},{1.62f,.52f,.10f},0,0,.8f,.7f);
  Rng q{88172645463325252ull};for(int i=0;i<11;i++){float an=q.f()*3.14f,rr=1.05f+q.f()*1.0f;put(31,{-.10f+cosf(an)*rr,.0f,.62f+sinf(an)*rr*.9f},q.f()*6,0,.34f+.2f*q.f(),{-.90f,-.01f,-.80f},{.90f,.09f,.80f},0,0,.15f,.85f);}
  put(30,{-1.75f,0,1.72f},.42f,0,1.0f,{-.10f,-.01f,-.42f},{1.16f,.26f,.42f},0,0,.35f,.8f);}
 if(sc=="fcol"){blue();mid();float k=1.32f;put(47,{-.04f,.70f*k,.46f},.10f,0,k,{-.98f,-.80f,-.80f},{.98f,.04f,.80f},0,0,.6f,.7f);objs.back().rx=-1.13f;objs.back().prep();
  put(10,{-1.30f,0,1.95f},.34f,0,1.36f,{-.24f,-.03f,-.18f},{1.26f,.16f,.18f},0,0,.5f,.8f);}
 if(sc=="fseal"){mid();Obj o=mk(48,{-.02f,.0f,.30f},.06f,1.06f,{-.90f,-.01f,-.08f},{.90f,1.78f,.17f});o.tex.load((string(getenv("PVT"))+"/seal.tex").c_str());o.liar=true;o.reach=.6f;o.step=.8f;o.rx=-.17f;o.prep();objs.push_back(std::move(o));}
 if(sc=="fhouse"){mid();string T=getenv("PVT");Obj o=mk(49,{-.24f,.0f,.34f},.13f,1.04f,{-.70f,-.01f,-.06f},{.70f,1.97f,.29f});o.tex.load((T+"/house.tex").c_str());o.tex2.load((T+"/housec.tex").c_str());o.liar=true;o.reach=.7f;o.step=.8f;o.rx=-.03f;o.prep();objs.push_back(std::move(o));flat({1.18f,.004f,1.62f},-.24f,1.02f,.625f,.5f,(T+"/ticket.tex").c_str());}
 if(sc=="fend"){}'''
assert ' if(sc=="fend"){}' in s;s=s.replace(' if(sc=="fend"){}',sc,1);open('rt2.cpp','w').write(s)
