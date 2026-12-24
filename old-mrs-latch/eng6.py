"""Movement for episode 6: a lamp with weight, a camera that really travels, blur on the fast drawings. Works at any picture size."""
import sys,os,time,subprocess
from sh6 import *
FPS=24;CAM=np.array([0,4.9,17.]);TGT=np.array([0,2.03,-1.]);FOV=29.5
FW=(TGT-CAM)/np.linalg.norm(TGT-CAM);RT=np.cross(FW,[0,1,0]);RT/=np.linalg.norm(RT);UP=np.cross(RT,FW)
def ss(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def on2(t):return int(t*FPS+1e-6)//2*2/FPS                                      # shadows are drawn on every second frame
def spring(x,f=1.25,z=.55):
    """0 to 1 with one soft overshoot, x in seconds"""
    if x<=0:return 0.
    w=2*math.pi*f;d=w*math.sqrt(1-z*z);return 1-math.exp(-z*w*x)*(math.cos(d*x)+z*w/d*math.sin(d*x))
def lamp(t,t0,a,b):
    """somebody leans the lamp back a little, lets go, and it settles"""
    back=-.085*(b-a)*ss(t0-.21,t0-.04,t)*(1-ss(t0-.02,t0+.12,t));return a+back+(b-a)*spring(t-t0)
def shiver(x,amp,f=3.1,k=4.2):return amp*math.exp(-k*x)*math.sin(2*math.pi*f*x) if x>0 else 0.
def shut(t,a,b=99):
    if t<a-1e-6 or t>=b-1e-6:return 0.
    k=int((t-a)*FPS+1e-6);j=int((b-t)*FPS+1e-6);return min([.22,.70,1.][min(k,2)],[.22,.70,1.][min(j,2)])
def say(lines_,t,a,b=99,lag=2):
    """each line opens two frames after the one above it, and they all shut together"""
    o=np.zeros((H,W),np.uint8)
    for i,l in enumerate(lines_):
        k=shut(t,a+i*lag/FPS,b)
        if k>0:o=np.maximum(o,words([l],k))
    return o
def lend(E,O,m,o,k=8):
    """where picture E shows something else (m near 0), take the light of picture O, and carry on the difference between the two from the places that show the same in both. No edge is left where a thing is missing"""
    if m.min()>.98:return E
    h,w=m.shape;s=(w//k,h//k);v=m*o;sm=lambda a:cv2.resize(a,s,interpolation=cv2.INTER_AREA);lr=np.log((E+.01)/(O+.01)).astype(np.float32)*v[...,None];N,D=sm(lr),sm(v.astype(np.float32));R=np.zeros_like(N);W=np.zeros_like(D)
    for sg,g in((1.5,1.),(4,.06),(12,.004),(40,.0003)):R+=g*cv2.GaussianBlur(N,(0,0),sg);W+=g*cv2.GaussianBlur(D,(0,0),sg)            # near places count most, far ones only fill the middle of big gaps
    r=cv2.resize(R/(W+1e-7)[...,None],(w,h),interpolation=cv2.INTER_LINEAR);return E*m[...,None]+((O+.01)*np.exp(r)-.01).clip(0)*(1-m)[...,None]
def nearby(E,s,k=8):
    """a place that neither finished picture shows, because something has just moved there or away: take the light from the sure places round it"""
    h,w=s.shape;z=max(1.,w/432);u=cv2.GaussianBlur((s<.35).astype(np.float32),(0,0),1.8*z);u=np.clip((u-.45)/.35,0,1)
    if u.max()<=0:return E
    c=s*(1-u)*(s>.6);d=(w//k,h//k);sm=lambda a:cv2.resize(a,d,interpolation=cv2.INTER_AREA);N,D=sm((E*c[...,None]).astype(np.float32)),sm(c.astype(np.float32));R=np.zeros_like(N);W=np.zeros_like(D)
    for sg,g in((1.5*z,1.),(4*z,.06),(12*z,.004),(40*z,.0003)):R+=g*cv2.GaussianBlur(N,(0,0),sg);W+=g*cv2.GaussianBlur(D,(0,0),sg)
    u=cv2.GaussianBlur(u,(0,0),1.2*z)[...,None];return E*(1-u)+cv2.resize(R/(W+1e-7)[...,None],(w,h),interpolation=cv2.INTER_LINEAR)*u
class Plates:
    def __init__(s,keep=6):s.c={};s.keep=keep
    def room(s,fn,clean):
        if fn not in s.c:w,h=load(fn,clean);n=w*h;AL=np.ctypeslib.as_array(L.ptr(5),shape=(n*3,));s.c[fn]=(np.ctypeslib.as_array(L.ptr(0),shape=(n*3,))/(AL+.02),AL.copy())
        return s.c[fn]
    def use(s,fn,clean=4,mix=None):
        """light buffers back into the finisher, with the bounce light already cleaned once"""
        if s.c.get('cur')==fn:return s.wh
        s.wh=load(fn,0 if mix else clean);s.c['cur']=fn;w,h=s.wh;n=w*h
        if mix:                                                                # a quick drawing has lamp light only; the light in the room comes from the two finished ones
            a,b,q=mix;(Ea,Aa),(Eb,Ab)=s.room(a,clean),s.room(b,clean);load(fn,0);AL=np.ctypeslib.as_array(L.ptr(5),shape=(n*3,))
            I=lambda A:np.exp(-14*np.abs(A-AL).reshape(-1,3).sum(1)).reshape(h,w);ma,mb=I(Aa),I(Ab);Ea,Eb=Ea.reshape(h,w,3),Eb.reshape(h,w,3)                                       # how sure we are that each finished picture shows the same thing here
            Ea,Eb=lend(Ea,Eb,ma,mb),lend(Eb,Ea,mb,ma);wa,wb=(1-q)*np.maximum(ma,mb)+1e-5,q*np.maximum(ma,mb)+1e-5
            np.ctypeslib.as_array(L.ptr(0),shape=(n*3,))[:]=nearby((Ea*wa[...,None]+Eb*wb[...,None])/(wa+wb)[...,None],np.maximum(ma,mb)).ravel()*(AL+.02)
        PS=np.ctypeslib.as_array(L.ptr(3),shape=(n*4,)).reshape(h,w,4);PO=np.ctypeslib.as_array(L.ptr(4),shape=(n*4,)).reshape(h,w,4)
        ws,wo=PS[...,3:],PO[...,3:];P=np.where(wo>.04,PO[...,:3],PS[...,:3]);s.D=((P-CAM.astype(np.float32))@FW.astype(np.float32)).astype(np.float32);return s.wh
def travel(img,D,dolly,truck,rise=0.):
    """move the camera for real: near things slide past far things, and nothing bends beside them"""
    h,w=D.shape;f=h/2/math.tan(math.radians(FOV/2));k=h/1920;r=3 if h>1000 else 2 if h>700 else 1;K=lambda a,b:np.ones((a,b),np.uint8);F=ctypes.POINTER(ctypes.c_float);g=ctypes.c_float
    D=np.ascontiguousarray(np.where(cv2.erode(D,K(2*r+1,2*r+1))<D-.45,-1,D).astype(np.float32));qx,qy,N=[np.empty((h,w),np.float32) for _ in range(3)];H=np.zeros((h,w),np.uint8)       # the rim of the room right beside a thing holds a little of its color: leave it out
    L.travelmap(D.ctypes.data_as(F),w,h,g(f),g(dolly),g(truck),g(rise),qx.ctypes.data_as(F),qy.ctypes.data_as(F),N.ctypes.data_as(F),H.ctypes.data_as(ctypes.POINTER(ctypes.c_uint8)))
    I=cv2.remap(img,qx,qy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if not H.any():return I
    u,v=np.meshgrid((np.arange(w,dtype=np.float32)-(w-1)/2)/f,((h-1)/2-np.arange(h,dtype=np.float32))/f);d=[FW[i]+u*RT[i]+v*UP[i] for i in(1,2)];C=CAM+FW*dolly+RT*truck+UP*rise;R=np.ascontiguousarray(np.minimum(np.where(d[0]<-1e-4,-C[1]/np.minimum(d[0],-1e-4),1e6),(-2.6-C[2])/d[1])+dolly,np.float32)       # how far the bare table or wall is
    I=np.ascontiguousarray(I);O=np.empty_like(I);U=ctypes.POINTER(ctypes.c_uint8);L.fillholes(I.ctypes.data_as(U),O.ctypes.data_as(U),w,h,N.ctypes.data_as(F),H.ctypes.data_as(U),R.ctypes.data_as(F),int(170*k))
    e=(cv2.dilate(H,K(3,3))>0)[...,None];return np.where(e,cv2.GaussianBlur(O,(0,0),max(.75*k,.45)),O)       # and a soft edge where they meet
class Film:
    def __init__(s,fn,w,h,crf=11):s.p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf',str(crf),'-preset','superfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',fn],stdin=subprocess.PIPE)
    def add(s,f):s.p.stdin.write(np.ascontiguousarray(f).tobytes())
    def close(s):s.p.stdin.close();s.p.wait()
