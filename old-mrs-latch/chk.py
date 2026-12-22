"""python3 chk.py file epN step -> black frames, jumps, freezes, key landings and a sheet to look at"""
import sys,subprocess,importlib,numpy as np,cv2
from scipy.signal import butter,sosfilt
F,ep=sys.argv[1:3];n=int(sys.argv[3]) if len(sys.argv)>3 else 40;fps=24;m=importlib.import_module(ep)
r=subprocess.run(['ffmpeg','-v','error','-i',F,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout;x=np.frombuffer(r,'<f4')
hx=np.abs(sosfilt(butter(4,2500,'high',fs=48000,output='sos'),x));e=np.convolve(hx,np.ones(240)/240,'same')
cap=cv2.VideoCapture(F);tot=int(cap.get(7));pick=set(int(round(v)) for v in np.linspace(6,tot-3,n));prev=None;d=[];br=[];T=[];i=0
while True:
    ok,f=cap.read()
    if not ok:break
    s=cv2.cvtColor(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32);br.append(s.mean());d.append((np.abs(s-prev)[355:].max(),np.abs(s-prev).mean()) if prev is not None else (0,0));prev=s
    if i in pick:T.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA))
    i+=1
d=np.array(d);br=np.array(br);K=[]
for nm in('K8','K2','KK'):K+=[(nm,k) for k in getattr(m,nm,[])]
if hasattr(m,'KEYV'):K.append(('you',m.KEYV))
for nm,k in K:
    a=int((k-.2)*fps);b=int((k+.5)*fps);land=k+.07;w=e[int((land-.05)*48000):int((land+.12)*48000)];on=land-.05+np.argmax(w>w.max()*.35)/48000;print(f'{nm}: lands {land:.2f}, sound {on:.2f}, first moves {(a+np.argmax(d[a:b,0]>14))/fps:.2f}')
print('frames',i,'seconds',round(i/fps,2),'sound seconds',round(len(x)/48000,2),'brightness',br.min().round(1),br.max().round(1),'black',int((br<12).sum()))
print('big changes at',[round(float(t),2) for t in np.where(d[:,1]>5)[0]/fps][:60])
c=10;rows=[np.hstack(T[j:j+c]+[np.zeros_like(T[0])]*(c-len(T[j:j+c]))) for j in range(0,len(T),c)];cv2.imwrite('out/_sheet.png',np.vstack(rows))
