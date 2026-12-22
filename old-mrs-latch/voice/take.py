import json,base64,sys,wave,io,numpy as np
from scipy.signal import butter,sosfiltfilt
def pull(src,name):
    d=json.load(open(src));p=d['body']['candidates'][0]['content']['parts'];b=b''.join(base64.b64decode(x['inlineData']['data']) for x in p if 'inlineData' in x)
    open(name+'.wav','wb').write(b);print(name,'cost',d['cost_usd'],p[0].get('inlineData',{}).get('mimeType'))
def read(fn):
    w=wave.open(fn);x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768;return x.reshape(-1,w.getnchannels())[:,0],w.getframerate()
def segs(x,sr,gap=.16,th=-42):
    h=int(.01*sr);n=len(x)//h;e=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-7);pk=np.percentile(e,97);on=e>pk+th+8;S=[];s=None;last=0
    for i,o in enumerate(on):
        if o:
            if s is None:s=i
            last=i
        elif s is not None and i-last>gap/.01:S.append((s*.01,(last+1)*.01));s=None
    if s is not None:S.append((s*.01,(last+1)*.01))
    return [(round(a,2),round(b,2)) for a,b in S if b-a>.08]
def f0(x,sr):
    s=butter(3,[60,900],'band',fs=sr,output='sos');y=sosfiltfilt(s,x);L=int(.04*sr);out=[]
    for i in range(0,len(y)-L,int(.02*sr)):
        f=y[i:i+L]*np.hanning(L)
        if np.sqrt((f**2).mean())<.01:continue
        r=np.correlate(f,f,'full')[L-1:];a,b=int(sr/380),int(sr/65);k=a+np.argmax(r[a:b])
        if r[k]>.45*r[0]:out.append(sr/k)
    return np.array(out)
def report(name):
    x,sr=read(name+'.wav');S=segs(x,sr);p=f0(x,sr);print(name,'len',round(len(x)/sr,2),'peak',round(float(abs(x).max()),2),'segs',S,'| pitch median',round(float(np.median(p))),'10-90%',np.round(np.percentile(p,[10,90])))
if __name__=='__main__':
    if len(sys.argv)>2:pull(sys.argv[2],sys.argv[1])
    report(sys.argv[1])
