"""Episode 6: the paper fairies. Scene 1 so far. python3 ep6.py plates 540 9 | python3 ep6.py film 540"""
from eng6 import *
CX,K,FX,FU,WD=.33,3.45,.42,.0039,1.08;YT=.612*K
Q1=[('This fairy fooled',.33,1.7,.345),('the man behind',.33,1.335,.345),('Sherlock Holmes.',.33,0.97,.345)]
Q2=[('She was',.33,1.7,.345),('a drawing',.33,1.335,.345),('on a hatpin.',.33,0.97,.345)]
T1=dict(sw=2.95,w1=(0,2.80),w2=3.42,end=6.0);EDGE=4.90
def lx1(t):return lamp(t,T1['sw'],-1.2,1.2)
def turn1(t):
    """she spins on her pin as the light passes, shows her blank back, and stops side on"""
    x=t-T1['sw'];return -.10*ss(-.20,-.03,x)*(1-ss(0,.10,x))+EDGE*(1-(1-np.clip(x/.70,0,1))**2.3)+shiver(x-.62,.30,2.7,4.6)
def sway1(t):x=t-T1['sw']-.06;return shiver(x,.70,1.9,2.6)
def facing(t):return math.cos(.08+turn1(t)-math.atan2(lx1(t)+1.55,9.5))         # how wide she looks from the lamp
MOVE=[k/12 for k in range(int((T1['sw']-.21)*12),int((T1['sw']+1.42)*12)+1)]     # every drawing in which something real moves
def plate1(t):t=on2(t);return 'a' if t<MOVE[0]-1e-6 else 'z' if t>MOVE[-1]+1e-6 else 'm%02d'%int(round((t-MOVE[0])*12))
def shadow1(t):
    s=Sh();plants(s,CX,K,sway1(t),WD);pot(s,CX,K,-1.55,.47,wide=WD);k=facing(t)
    fairy6(s,FX,YT,FU,k) if abs(k)>.075 else edgeon(s,FX,YT,FU,bead=1)
    if abs(k)<=.45:pin(s,FX+.135*math.copysign(1,1),YT,FU)
    return s.card()
def plates(w,spp,only=None,jobs=4,full=None):
    save_cards('fpot',[shadow1(0)]);J=[('a',0)]+[('m%02d'%i,t) for i,t in enumerate(MOVE)]+[('z',MOVE[-1]+1)];J=[j for j in J if not only or j[0] in only or(only==['m'] and j[0][0]=='m')];R_=[];env=dict(os.environ,THREADS=str(max(1,(os.cpu_count() or 4)//jobs)));t0=time.time()
    while J or R_:
        R_=[p for p in R_ if p.poll() is None]
        while J and len(R_)<jobs:n,t=J.pop(0);R_.append(subprocess.Popen(['./rt','fpot',str(w),str(w*16//9),str(spp),f'buf/s1_{w}_{n}.buf','.05',f'{lx1(t):.4f}',str(int(n[0]=='m')),f'{turn1(t):.4f},{sway1(t):.4f}'],env=env,stderr=subprocess.DEVNULL))
        time.sleep(.05)
    print('plates',round(time.time()-t0,1),flush=True)
class One:
    def __init__(s,w):s.w=w;s.P=Plates();s.key=None;extras()
    def frame(s,n):
        t=n/FPS;t2=on2(t);pl=plate1(t2);B=f'buf/s1_{s.w}_';s.P.use(B+pl+'.buf',mix=(B+'a.buf',B+'z.buf',float(np.clip((lx1(t2)+1.2)/2.4,0,1))) if pl[0]=='m' else None);w,h=s.P.wh;wd=np.maximum(say(Q1,t,T1['w1'][0]-1,T1['w1'][1]),say(Q2,t,T1['w2']))
        key=(pl,round(t2,3) if pl[0]=='m' else 0,int(wd.astype(np.int64).sum()),n//2)
        if key!=s.key:
            if not s.key or s.key[:2]!=key[:2]:s.sh=shadow1(t2)
            v=abs(lx1(t2+1/FPS)-lx1(t2-1/FPS)) if pl[0]=='m' else 0;m=5 if v>.30 else 3 if v>.10 else 1;acc=0;keep=s.sh
            for j in range(m):                                                   # the lamp keeps moving while the shutter is open
                u=t2+(j/(m-1)-.5)*1.1/FPS if m>1 else t2
                if m>1 and j not in(m//2,):cd=shadow1(u) if abs(facing(u)-facing(t2))>.10 else keep
                else:cd=keep
                acc=acc+shade(([cd],[(Z,X0,X1,0,TOP,wd)]),prm(lx1(u),seed=n//2+1),w,h).astype(np.float32)
            s.img=(acc/m+.5).clip(0,255).astype(np.uint8);s.key=key
        q=ss(0,1,t/T1['end'])*.35+.65*t/T1['end'];return travel(s.img,s.P.D,.62+.50*q,.02-.15*q,.13+.03*q)
def part(w,a,b,fn):
    o=One(w);f=None
    for n in range(a,b):
        im=o.frame(n);f=f or Film(fn,im.shape[1],im.shape[0]);f.add(im)
    f.close()
if __name__=='__main__':
    c=sys.argv[1];w=int(sys.argv[2])
    if c=='plates':plates(w,int(sys.argv[3]),sys.argv[4].split(',') if len(sys.argv)>4 else None)
    if c=='part':part(w,int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
    if c=='film':
        N=int(T1['end']*FPS);k=4;e=[N*i//k//2*2 for i in range(k)]+[N];t0=time.time();env=dict(os.environ,THREADS='1',OMP_NUM_THREADS='1')
        ps=[subprocess.Popen([sys.executable,'ep6.py','part',str(w),str(e[i]),str(e[i+1]),f'out/_s1_{i}.mp4'],env=env) for i in range(k)];assert not any(p.wait() for p in ps)
        open('out/_s1.txt','w').write(''.join(f"file '_s1_{i}.mp4'\n" for i in range(k)));subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i','out/_s1.txt','-c','copy',f'out/_s1_{w}.mp4'],check=True);print('film',round(time.time()-t0,1))
