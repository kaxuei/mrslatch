import sys,glob,os,numpy as np
from take import *
def go(name,src):
    if src:pull(src,name)
    x,sr=read(name+'.wav');p=f0(x,sr);print(name,'len',round(len(x)/sr,1),'median pitch',round(float(np.median(p))))
    for a,b in segs(x,sr,gap=.26):
        q=f0(x[int(a*sr):int(b*sr)],sr);y=x[int(a*sr):int(b*sr)];print(f'   {a:6.2f} {b:6.2f} dur {b-a:5.2f} pitch',(round(float(np.median(q))),np.round(np.percentile(q,[10,90])).astype(int).tolist()) if len(q)>3 else None,'lvl',round(20*np.log10(np.sqrt((y**2).mean())+1e-9),1))
if __name__=='__main__':go(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
