import subprocess,sys,re,numpy as np
def lufs(f):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1])
def mux(v,a,o,target,copy=False):
    i,p=lufs(a);g=target-i;af=f'volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=disabled'
    enc=['-c:v','copy'] if copy else ['-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
    subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-i',a,'-map','0:v','-map','1:a',*enc,'-af',af,'-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',o],check=True,stderr=subprocess.DEVNULL);print(o,'gain',round(g,1),'now',lufs(o))
def curve(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout;x=np.frombuffer(r,'<f4');n=1600;return np.round(20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1))+1e-6)).astype(int)
