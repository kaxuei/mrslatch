"""Real-sounding effects for a mix file. new_episode.py puts this file in the project. The sounds come from the skill's own box and from sfx/ in the project.
from realsfx import hit,home,bed_of
hit(12.4,'knock',.7)            the knock is loudest exactly at second 12.4
home(12.4,array,.7,'gears')     a home-made sound, for things nobody ever recorded
bed_of('wind',8.,.005)          8 seconds of a place. .003 is hardly there, .008 is weather"""
import json,os,subprocess,glob
import numpy as np
SR=48000;SKILL='@@SKILL@@'
def boxes():
    here=os.path.dirname(os.path.abspath(__file__));home=os.path.expanduser('~')
    F=[here+'/sfx',os.environ.get('OML_SOUNDS',''),here+'/../.claude/skills/old-mrs-latch/assets/sounds',SKILL+'/assets/sounds']+glob.glob(home+'/.claude/skills/**/old-mrs-latch/assets/sounds',recursive=True)
    return [f for f in F if f and os.path.exists(f+'/sounds.json')]
def book():
    B={}
    for f in reversed(boxes()):B.update({k:dict(v,file=os.path.join(f,v['file'])) for k,v in json.load(open(f+'/sounds.json')).items()})
    return B                                                    # a sound in the project wins over one in the box
_B=None;_C={}
def level(x):
    """the loudest tenth of a second"""
    k=int(.1*SR);x=np.pad(x,(0,max(0,k-len(x))));c=np.cumsum(np.pad(x.astype(float)**2,(1,0)));return np.sqrt(((c[k:]-c[:-k])/k).max()+1e-12)
def real(name):
    """the sound as an array at the usual loudness, and what is known about it"""
    global _B
    if _B is None:_B=book()
    if name not in _B:raise KeyError(f'no sound "{name}". There are: '+', '.join(sorted(_B)))
    if name not in _C:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',_B[name]['file'],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float);_C[name]=x*.11/level(x)
    return _C[name],_B[name]
def hit(t,name,v=.6,pitch=1.,cut=None,out=.05,start=False):
    """so that its loudest moment falls on second t. start=True: so that it begins there (for a row such as three knocks). pitch 1.06 is a little smaller and faster. cut: keep only this many seconds"""
    x,d=real(name);p=0. if start else d['peak']
    if cut:x=x[:int(cut*SR)].copy();n=min(len(x),int(out*SR));x[-n:]*=np.linspace(1,0,n)
    if pitch!=1.:x=np.interp(np.arange(0,len(x)-1,pitch),np.arange(len(x)),x);p/=pitch
    s=t-p
    if s<0:x=x[int(-s*SR):];s=0.
    return dict(at=s,x=x,v=v,name=name,hit=t,sharp=bool(d.get('sharp',True)) and not start)
def takes(times,names,v=.6,spread=.04):
    """one after another from several takes, each a little different in height and loudness, so nothing repeats like a machine"""
    R=np.random.RandomState(4);return [hit(t,names[i%len(names)],v*(1+.18*(R.rand()-.5)),1+spread*(R.rand()-.5)*2) for i,t in enumerate(times)]
def home(t,x,v=.6,name='home',sharp=False):return dict(at=max(0.,t),x=np.asarray(x,float),v=v,name=name,hit=t,sharp=sharp)
def bed_of(name,seconds,v=.005,a=.5,b=.5):
    """a place, as long as you need it. v is its real loudness here, not a factor"""
    x,_=real(name);n=int(seconds*SR);f=int(.5*SR);y=x.copy()
    while len(y)<n:q=np.linspace(0,1,f);y=np.concatenate([y[:-f],y[-f:]*np.sqrt(1-q)+x[:f]*np.sqrt(q),x[f:]])
    y=y[:n]*v/np.sqrt(np.mean(y[:n]**2)+1e-12);t=np.arange(n)/SR;return y*np.clip(t/a,0,1)*np.clip((seconds-t)/b,0,1)
