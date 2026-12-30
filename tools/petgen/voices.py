import numpy as np,subprocess,os
from scipy.signal import lfilter,butter,sosfilt
sr=44100;rng=np.random.default_rng(7)
def res(x,f,bw):
    f=np.broadcast_to(np.asarray(f,float),x.shape);y=np.zeros_like(x);r=np.exp(-np.pi*bw/sr);y1=y2=0.
    c=2*r*np.cos(2*np.pi*f/sr);g=(1-r)*np.sqrt(1-2*r*np.cos(4*np.pi*f/sr)+r*r)
    for i in range(len(x)):
        v=g[i]*x[i]+c[i]*y1-r*r*y2;y[i]=v;y2=y1;y1=v
    return y
def T(d):return np.arange(int(sr*d))/sr
def I(t,xs,ys):return np.interp(t/t[-1],xs,ys)
def glot(f,sharp=1.4):
    p=np.cumsum(f)/sr%1;s=2*p-1;return np.sign(s)*np.abs(s)**sharp
def nz(n):return rng.standard_normal(n)
def band(x,a,b):return sosfilt(butter(2,[a,b],'bp',fs=sr,output='sos'),x)
def seq(l,total):
    y=np.zeros(int(sr*total))
    for at,v in l:
        i=int(at*sr);v=v[:len(y)-i];y[i:i+len(v)]+=v
    return y
def bark(f,d,F1,F2,rough):
    t=T(d);f0=f*I(t,[0,.18,.5,1],[.75,1.25,1.05,.6]);s=glot(f0)*(1-rough*.5)+nz(len(t))*rough*.5
    v=res(s,F1*I(t,[0,.3,1],[.7,1.15,.7]),160)+.7*res(s,F2*I(t,[0,.3,1],[.85,1.1,.85]),260)+.25*res(s,F2*2.1,500)
    return np.tanh(2*v/np.abs(v).max())*I(t,[0,.06,.35,1],[0,1,.75,0])**1.3
def meow(f,d):
    t=T(d);vib=1+.012*np.sin(2*np.pi*6.5*t)
    f0=f*I(t,[0,.18,.45,.75,1],[.82,1.12,1.2,1.0,.72])*vib;s=glot(f0,1.2)+.05*nz(len(t))
    v=res(s,I(t,[0,.2,.5,.8,1],[420,700,1050,800,480]),130)+.75*res(s,I(t,[0,.2,.5,.8,1],[2300,2100,1650,1250,950]),200)+.25*res(s,3300,350)
    return v/np.abs(v).max()*I(t,[0,.1,.35,.7,1],[0,.7,1,.7,0])
def tone(f,d,h2=.18,env=None):
    t=T(d);f0=I(t,*f);p=2*np.pi*np.cumsum(f0)/sr;e=I(t,*(env or ([0,.12,.7,1],[0,1,.8,0])))
    return (np.sin(p)+h2*np.sin(2*p)+h2*.4*np.sin(3*p))*e
def oink(d,f):
    t=T(d);f0=f*I(t,[0,.3,1],[.9,1.3,.8]);pul=(np.cumsum(f0*.33)/sr%1)<.55
    s=glot(f0)*.7+nz(len(t))*.9*pul
    v=res(s,I(t,[0,.4,1],[500,800,450]),150)+.6*res(s,1500,260)+.3*res(s,2700,400)
    return np.tanh(1.8*v/np.abs(v).max())*I(t,[0,.12,.6,1],[0,1,.8,0])
def sniff(d,a,b):
    t=T(d);return band(nz(len(t)),a,b)*I(t,[0,.3,.6,1],[0,1,.8,0])*(1-.35*(.5+.5*np.sin(2*np.pi*34*t)))
V={
'shiba':seq([(0,bark(430,.17,780,1500,.35)),(.33,bark(450,.18,800,1550,.35))],.62),
'poodle':seq([(0,bark(680,.12,1050,2100,.28)),(.22,bark(720,.12,1080,2150,.28)),(.44,bark(700,.13,1050,2100,.28))],.66),
'dachs':seq([(0,bark(300,.2,640,1200,.4)),(.38,bark(320,.21,660,1250,.4))],.72),
'tabby':meow(520,.72),'hachi':meow(430,.85),'mike':meow(640,.6),
'pig':seq([(0,oink(.2,150)),(.27,oink(.3,165))],.62),
'budgie':seq([(.0,tone(([0,.5,1],[3200,4300,3500]),.07)),(.1,tone(([0,.5,1],[3500,4700,3300]),.07)),(.2,tone(([0,.4,1],[2900,3900,3000]),.09)),(.33,tone(([0,.5,1],[3400,4600,3600]),.07)),(.43,tone(([0,.3,1],[3000,4200,2700]),.12))],.62),
'cocka':seq([(0,tone(([0,.3,1],[1900,2500,2450]),.26)),(.32,tone(([0,.25,.6,1],[2300,3000,2700,2000]),.36))],.74),
'buncho':seq([(0,tone(([0,.3,1],[3600,3100,2300]),.09,.25)),(.17,tone(([0,.3,1],[3700,3200,2400]),.09,.25)),(.36,tone(([0,.3,1],[3800,3200,2300]),.12,.25))],.55),
'hamster':seq([(0,tone(([0,.4,1],[2300,2900,2500]),.08,.3)),(.13,tone(([0,.4,1],[2400,3100,2600]),.08,.3)),(.26,tone(([0,.4,1],[2300,3000,2300]),.11,.3))],.42),
'hedge':seq([(0,sniff(.13,700,2600)),(.18,sniff(.13,700,2600)),(.36,sniff(.13,700,2600)),(.54,sniff(.2,600,2400))],.78)}
raw=np.frombuffer(subprocess.run('ffmpeg -v error -i /home/claude/tokei/jihou-low.mp3 -f s16le -ac 1 -ar 44100 -',shell=True,capture_output=True).stdout,'<i2')/32768
def loud(v): # 中高音の聞こえやすさに合わせたRMS
    w=sosfilt(butter(1,400,'hp',fs=sr,output='sos'),v);n=int(.05*sr);e=np.convolve(w*w,np.ones(n)/n,'same');return np.sqrt(np.percentile(e,95))
i0=int(5.15*sr);boo=raw[i0:int(5.95*sr)];ref=loud(boo);print('chime peak %.2f boo peak %.2f loud %.3f'%(np.abs(raw[:int(3.3*sr)]).max(),np.abs(boo).max(),ref))
os.makedirs('/home/claude/tokei/voice',exist_ok=True)
for k,v in V.items():
    v=sosfilt(butter(2,130,'hp',fs=sr,output='sos'),v);v=v/np.abs(v).max();aim=ref*(.55 if k in('budgie','cocka','buncho','hamster') else .9);g=min(.9,aim/loud(v))
    y=np.zeros(int(6.6*sr));c=raw[:int(3.3*sr)].copy();y[:len(c)]=c;a=int(5.2*sr);y[a:a+len(v)]+=v*g
    f='/home/claude/tokei/voice/%s.mp3'%k
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','44100','-ac','1','-i','-','-b:a','96k',f],input=(np.clip(y,-1,1)*32767).astype('<i2').tobytes())
    S=np.abs(np.fft.rfft(v))**2;F=np.fft.rfftfreq(len(v),1/sr);print(k,'peak %.2f loud %.3f centroid %d len %.2f'%(g,loud(v*g),(S*F).sum()/S.sum(),len(v)/sr))
    v2=(v*.8*32767).astype('<i2')
    import wave;w=wave.open('/tmp/v_%s.wav'%k,'wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes(v2.tobytes());w.close()
