"""All sounds are made from scratch here: no samples, nothing to license."""
import numpy as np
from scipy.signal import butter,sosfilt
import wave
SR=48000;rg=np.random.RandomState(7)
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,fs=SR,output='sos'),x)
def env(n,a,d):t=np.arange(n)/SR;return np.minimum(t/a,1)*np.exp(-t/d)
def N(s):return rg.randn(int(s*SR))
def modes(s,fs,ds,am):
    t=np.arange(int(s*SR))/SR;return sum(a*np.sin(2*np.pi*f*t+rg.rand()*6)*np.exp(-t/d) for f,d,a in zip(fs,ds,am))
def latch(v=1.):
    """an old lock: a small click, the bolt sliding, then the heavy clack"""
    out=np.zeros(int(.55*SR))
    def put(x,t,g):i=int(t*SR);out[i:i+len(x)]+=g*x[:len(out)-i]
    put(bp(N(.03),2500,7000)*env(int(.03*SR),.0004,.004),.0,.5)
    put(bp(N(.07),900,3200)*env(int(.07*SR),.02,.03),.02,.10)
    k=bp(N(.05),500,5200)*env(int(.05*SR),.0003,.007);put(k,.085,.95)
    put(modes(.4,[188,412,935,1640,2710],[.06,.045,.03,.018,.012],[1,.6,.42,.3,.2]),.085,.42*v)
    put(bp(N(.03),1500,5000)*env(int(.03*SR),.0003,.005),.128,.35);return out*v
def clink(v=1.,p=1.):
    """a brass key landing on a table: ring, then two smaller bounces"""
    out=np.zeros(int(1.1*SR))
    for t,g,q in((0,1,1),(.105,.42,1.013),(.168,.2,1.02)):
        x=modes(.7,np.array([2130,3480,5210,6870,8950])*p*q,[.10,.13,.09,.06,.04],[.5,1,.7,.45,.25])*.30
        x[:int(.02*SR)]+=bp(N(.02),1200,8000)*env(int(.02*SR),.0002,.003)*.9;x[:int(.09*SR)]+=modes(.09,[176,298],[.03,.02],[1,.5])*.55
        i=int(t*SR);out[i:i+len(x)]+=g*x[:len(out)-i]
    return out*v*.6
def swing(s=1.0):
    """the lamp: hinge creak plus moving air"""
    n=int(s*SR);t=np.arange(n)/SR;w=np.sin(np.pi*np.clip(t/s,0,1))**1.6;a=bp(N(s),180,900)*w*.30
    f=300+120*np.sin(np.pi*t/s)+18*lp(rg.randn(n),12)*30;ph=np.cumsum(f)/SR;gr=(np.mod(ph,1)<.07).astype(float);c=bp(gr,700,3600)*w*(.5+.5*np.sin(2*np.pi*5.5*t)**2)*.55
    return a+c
def whoosh(s=.8):
    n=int(s*SR);t=np.arange(n)/n;return lp(N(s),420)*np.sin(np.pi*t)**2*1.3
def step(v=1.):
    n=int(.7*SR);t=np.arange(n)/SR;x=np.sin(2*np.pi*(38*t+16*.05*(1-np.exp(-t/.05))))*np.exp(-t/.16)*1.3;x+=lp(N(.7),260)*env(n,.003,.09)*1.6;x+=bp(N(.7),900,4500)*env(n,.012,.075)*.30;return x*v
def creak(s=.6,f0=95,v=1.):
    n=int(s*SR);t=np.arange(n)/SR;f=f0*(1+.35*np.sin(np.pi*t/s))+6*lp(rg.randn(n),9)*40;g=(np.mod(np.cumsum(f)/SR,1)<.10).astype(float);return bp(g,280,2400)*np.sin(np.pi*t/s)**1.2*v
def crack(v=1.):
    out=np.zeros(int(1.6*SR))
    for i in range(46):
        t=.9*rg.rand()**1.7;x=bp(N(.05),350,6500)*env(int(.05*SR),.0003,.004+.010*rg.rand());k=int(t*SR);out[k:k+len(x)]+=x*(.25+.75*rg.rand())*(1-t*.6)
    n=len(out);t=np.arange(n)/SR;out+=np.sin(2*np.pi*46*t)*np.exp(-t/.30)*1.0+lp(rg.randn(n),190)*env(n,.004,.32)*1.4;return out*v
def room(s,v=.010):return bp(N(s),70,600)*v+bp(N(s),2000,7000)*v*.12
def sea(s,v=.10):
    n=int(s*SR);t=np.arange(n)/SR;w=.35+.65*np.clip(np.sin(2*np.pi*t/4.6-1.2),0,1)**1.5;return lp(bp(rg.randn(n),160,1500)*w,1200)*v
def hall(x,mix=.16,t60=.55):
    from scipy.signal import fftconvolve
    n=int(t60*1.3*SR);t=np.arange(n)/SR;l=[fftconvolve(x,lp(rg.randn(n),4200)*np.exp(-6.9*t/t60)*(t>.006))[:len(x)] for _ in(0,1)]
    k=np.sqrt(np.mean(x**2)+1e-12);return np.stack([x+mix*k*y/np.sqrt(np.mean(y**2)+1e-12) for y in l],1)
def mix(length,items,bed):
    x=np.zeros(int((length+2)*SR))
    for t,s,g in items:i=int(t*SR);x[i:i+len(s)]+=g*s[:len(x)-i]
    y=hall(x)[:int(length*SR)]+bed[:int(length*SR),None];p=np.abs(y).max();y=np.tanh(y/p*1.25)*.80
    f=int(.12*SR);y[-f:]*=np.linspace(1,0,f)[:,None];return y
def save(fn,y):
    w=wave.open(fn,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
