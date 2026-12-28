import sys,numpy as np
from PIL import Image
def grade(im,sat=1.42,gain=1.13,gam=.93):
    a=np.asarray(im.convert('RGB')).astype(np.float32)/255
    l=(a@np.array([.3,.59,.11],np.float32))[...,None];a=l+(a-l)*sat;a=np.clip(a,0,None)**gam*gain
    k=.86;a=np.where(a>k,k+(1-k)*np.tanh((a-k)/(1-k)),a)   # soft shoulder, no burnt whites
    return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    for s,d in zip(sys.argv[1::2],sys.argv[2::2]):grade(Image.open(s)).save(d,quality=92)
