"""join parts, lay in the sound, export at posting quality, then check. python3 fin.py ep2 'Episode 2 - The butter' _a _b"""
import sys,subprocess,os,numpy as np
from mux import lufs,curve
ep,name,*tags=sys.argv[1:];os.makedirs('out',exist_ok=True)
if tags:
    open(f'out/{ep}.txt','w').write(''.join(f"file '{ep}{t}.mp4'\n" for t in tags));v=f'out/{ep}_all.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'out/{ep}.txt','-c','copy',v],check=True)
else:v=f'out/{ep}.mp4'
i,p=lufs(f'out/{ep}.wav');g=-15.6-i;o=f'out/{name}.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-i',v,'-i',f'out/{ep}.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','17','-preset','medium','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-af',f'volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=disabled','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True)
print(o,round(os.path.getsize(o)/1e6,1),'MB','loudness',lufs(o))
print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,nb_frames,duration','-of','csv=p=0',o],capture_output=True,text=True).stdout)
