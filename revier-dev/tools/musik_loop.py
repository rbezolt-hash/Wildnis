# Bereitet ein Musikstück vor: Stille abschneiden, Lautheit -18 LUFS, 96 kbit/s MP3.
# Aufruf: python3 musik_loop.py quelle.mp3 ../../revier/music/k_wald.mp3 loop   (nahtlose Schleife, 3 s Überblendung)
#         python3 musik_loop.py quelle.mp3 ../../revier/music/sieg.mp3 once   (einmalig, 1,5 s Ausblenden – für sieg/niederlage)
# Braucht ffmpeg und numpy.
import sys,subprocess,numpy as np
src,dst,mode=sys.argv[1],sys.argv[2],sys.argv[3]
sr=44100
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
m=np.abs(a).max(1);w=sr//10
env=np.array([m[i:i+w].max() for i in range(0,len(m)-w,w)]);thr=env.max()*10**(-40/20)
idx=np.nonzero(env>thr)[0];s=idx[0]*w;e=(idx[-1]+1)*w
a=a[s:e]
if mode=='loop':
    X=int(3.0*sr);t=np.linspace(0,np.pi/2,X)[:,None]
    head=a[:X];tail=a[-X:]
    mix=tail*np.cos(t)+head*np.sin(t)
    a=np.concatenate([a[X:-X],mix])
else:
    F=int(1.5*sr);a[-F:]*=np.linspace(1,0,F)[:,None]
p=subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af','loudnorm=I=-18:TP=-1.5:LRA=11','-ar','44100','-b:a','96k',dst],input=a.astype(np.float32).tobytes())
print(dst,round(len(a)/sr,1),p.returncode)
