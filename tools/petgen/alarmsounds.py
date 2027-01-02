# アラームの音 3種（自作）。60秒：最初の30秒でだんだん大きく、後半30秒はくり返し用
import numpy as np,subprocess,os
sr=44100;N=60*sr;out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../alarm/')
def add(x,t,s):
    i=int(t*sr);s=s[:max(0,N-i)];x[i:i+len(s)]+=s
T=lambda d:np.arange(int(d*sr))/sr
def beep():
    x=np.zeros(N);t=T(.085);s=(np.sin(2*np.pi*1976*t)+.35*np.sin(2*np.pi*1976*3*t))*np.minimum(1,np.minimum(t,.085-t)/.004)
    for k in range(60):
        for j in range(4 if k%1==0 else 0):add(x,k+.3+j*.14,s)
    return x
def bell():
    x=np.zeros(N);r=np.random.default_rng(3)
    t=T(.35);S=[sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*d) for q,a,d in((1,1,14),(2.01,.6,18),(2.76,.7,22),(4.1,.5,30),(5.4,.35,40)))for f in(1180,1420)]
    for k in range(20):
        for j in range(44):add(x,k*3+.3+j*.045+r.random()*.003,S[j%2]*(.9+.2*r.random()))
    return x
def gentle():
    x=np.zeros(N)
    def m(f,a=1):
        t=T(1.9);return a*(np.sin(2*np.pi*f*t)*np.exp(-t*3)+.28*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*14)+.12*np.sin(2*np.pi*f*2*t)*np.exp(-t*4))*np.minimum(1,t/.004)
    hz=lambda n:440*2**((n-69)/12)
    A=[(0,67),(.5,72),(1,76),(1.5,79),(2.25,76),(2.75,77),(3.25,74),(3.75,71),(4.5,72)]
    for k in range(10):
        for o,n in A:add(x,k*6+.3+o,m(hz(n)))
        for o,n in((0,48),(1.5,55),(3.25,55),(4.5,48)):add(x,k*6+.3+o,m(hz(n+12),.5))
    return x
ramp=10**((-22+22*np.minimum(1,np.arange(N)/sr/30))/20)
for n,f,g in(('beep',beep,.62),('bell',bell,.8),('gentle',gentle,.85)):
    x=f();x=np.tanh(x/np.abs(x).max()*1.3);x=x/np.abs(x).max()*g*ramp
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','-b:a','80k',out+n+'.mp3'],stdin=subprocess.PIPE);p.communicate((x*32767).astype('<i2').tobytes());print(n,np.sqrt((x[30*sr:]**2).mean()).round(3))
