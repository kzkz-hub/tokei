import os
s=open('/tmp/voices.py').read() if os.path.exists('/tmp/voices.py') else open('voices.py').read();exec(s[:s.index("V={")])
# 長さ12.8秒：0〜3.3 時報／エンジンが近づく、4.4〜9.4 作業、9.4〜 走り去る
LEN=12.8;N=int(LEN*sr);t=np.arange(N)/sr;ip=lambda x,y:np.interp(t,x,y)
def lowp(x,f):return sosfilt(butter(2,f,'lp',fs=sr,output='sos'),x)
def nm(v):return v/np.abs(v).max()
def diesel(rpm,size=1.):
    """rpm：時間ごとの回転数（点火のリズム）"""
    f=rpm/60*2;ph=np.cumsum(f)/sr;p=ph%1;cyl=np.floor(ph)%4;amp=np.array([1,.82,.94,.76])[cyl.astype(int)]
    th=np.exp(-p*7)*np.sin(2*np.pi*(95/size)*p/np.maximum(f,1)*1.0*1)*amp;cl=np.exp(-p*26)*nz(N)*amp*.5
    hum=.25*np.sin(2*np.pi*np.cumsum(f*2)/sr)+.16*np.sin(2*np.pi*np.cumsum(f*4)/sr)
    return nm(band(th*2+hum,70,1500)+.5*band(cl,500,3200)+.10*lowp(nz(N),400))
GO=ip([0,.3,1.2,3.2,4.2,4.6,9.3,10.2,12.8],[900,1250,1700,1500,800,760,780,1700,2000]);VOL=ip([0,.3,3.4,4.4,9.3,10,11.4,12.7,12.8],[0,.10,.62,.5,.5,.75,.55,.0,0])
def work(a,b,v,fade=.12):
    o=np.zeros(N);i=int(a*sr);v=v[:N-i];n=len(v);e=np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/(fade*sr));o[i:i+n]=v*e;return o
def hyd(a,d,f0,f1):x=T(d);f=np.interp(x,[0,.15,d-.15,d],[f0*.7,f1,f1*.95,f0*.6]);return work(a,a+d,nm(band(glot(f,1.)+.35*nz(len(x)),350,2600)))
def beep(a,n,f=1250,on=.42,off=.42):
    o=np.zeros(N)
    for i in range(n):x=T(on);o+=work(a+i*(on+off),0,np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x),.012)
    return o
def thud(f,d,br=.4):x=T(d);return nm(np.sin(2*np.pi*f*np.exp(-x*5)*x)*np.exp(-x*9)+br*nz(len(x))*np.exp(-x*30))
def metal(d,fs):x=T(d);return nm(sum(np.sin(2*np.pi*f*x)*np.exp(-x*(5+i*3)) for i,f in enumerate(fs))+.5*nz(len(x))*np.exp(-x*60))
def grav(a,d,lo=500,hi=5200,gr=260):
    n=int(d*sr);o=np.zeros(n);
    for _ in range(int(gr*d)):
        i=rng.integers(0,n-900);k=rng.integers(180,800);o[i:i+k]+=nz(k)*np.exp(-np.arange(k)/k*6)*rng.random()
    return work(a,0,nm(band(o+.25*nz(n),lo,hi)))
def electric():f=ip([0,.5,3.2,4.3,9.4,10.4,12.8],[90,260,300,60,60,300,380]);return nm(band(glot(f*2,1.)+.5*np.sin(2*np.pi*np.cumsum(f*5)/sr)+.15*nz(N),250,3000))
E=diesel(GO);E2=diesel(GO*.72,1.35);rev=diesel(ip([0,4.4,5,8.8,9.3,12.8],[900,900,1900,1900,900,900]))
W=lambda a,b:ip([0,a,a+.3,b-.3,b,LEN],[0,0,1,1,0,0])
V={}
V['dig']=E*VOL+.34*rev*W(4.5,9.2)+.30*hyd(4.7,1.1,420,620)+.30*hyd(6.0,1.2,520,760)+.30*hyd(7.5,1.5,380,560)+.45*grav(6.3,1.3)+.5*work(8.9,0,thud(70,.4))
V['break']=E*VOL+.25*rev*W(4.5,9.2)+.3*hyd(4.5,.8,420,620)+.85*sum(work(5.35+i*.105,0,metal(.1,[820,1730,2960])*.55+thud(95,.1)*.6,.004) for i in range(34))
V['crush']=E*VOL+.34*rev*W(4.5,9.2)+.35*hyd(4.6,1.6,420,640)+.35*hyd(6.6,1.0,600,820)+.75*grav(7.0,1.9,300,4200,420)+.7*sum(work(a,0,thud(75,.35),.004) for a in(7.1,7.75,8.5))
V['mag']=E*VOL+.3*hyd(4.6,1.1,420,620)+.35*work(5.7,0,nm(band(glot(np.full(int(3.2*sr),100.),1.),90,1400)))+.8*sum(work(6.1+i*.09+rng.random()*.05,0,metal(.35,[900+rng.random()*900,2100,3700]),.003)*(.4+.6*rng.random()) for i in range(9))+.3*hyd(7.6,1.3,380,560)
V['dump']=E2*VOL*1.1+.35*beep(4.5,3)+.34*hyd(4.9,2.2,320,520)+.8*grav(6.4,2.6,220,3800,520)+.6*sum(work(a,0,thud(62,.45),.004) for a in(6.6,7.3,8.2))
V['motor']=electric()*VOL*.8+.5*work(4.6,0,nm(band(glot(np.interp(T(4.4),[0,.4,4,4.4],[120,310,330,120]),1.),300,2800)))+.22*beep(4.7,5,1900,.16,.7)
V['crane']=E*VOL+.28*rev*W(4.5,9.2)+.3*hyd(4.6,2.0,300,480)+.3*hyd(6.9,2.1,420,640)+.3*beep(4.6,6,1050,.2,.55)
V['roll']=E*VOL+.3*rev*W(4.4,9.3)+.75*nm(lowp(np.abs(np.sin(np.pi*34*t))**3-.3,420)+.22*band(nz(N),90,900)*np.abs(np.sin(np.pi*34*t)))*W(4.6,9.2)
V['grind']=E2*VOL+.4*rev*W(4.4,9.3)+.6*nm(band(nz(N),300,4200)*(.55+.45*np.sin(2*np.pi*23*t))+.5*band(glot(ip([0,4.6,5.4,8.8,9.4,12.8],[40,40,130,118,40,40]),1.),100,2500))*W(4.7,9.2)
V['pile']=E*VOL+.3*hyd(4.5,.8,380,520)+.95*sum(work(a,0,thud(58,.75,.5)*.8+metal(.75,[410,980,1870,3120])*.6,.003) for a in(5.5,6.7,7.9,9.0))
V['water']=E*VOL+.5*nm(band(nz(N),1600,9000))*W(4.6,9.3)*ip([0,4.6,5.2,12.8],[0,.4,1,1])+.18*hyd(4.5,1,300,420)
V['sweep']=E*VOL+.45*nm(band(nz(N),900,6500)*(.5+.5*np.sin(2*np.pi*5.5*t))**2+.3*band(glot(np.full(N,210.),1.),300,2500))*W(4.5,9.3)
V['sign']=E*VOL+.3*hyd(4.6,2.6,280,420)+.28*beep(7.3,4,1500,.22,.28)+.16*beep(4.6,3,1000,.3,.5)
V['paver']=E*VOL+.35*rev*W(4.4,9.3)+.35*nm(lowp(np.abs(np.sin(np.pi*26*t))**2-.5,500))*W(4.7,9.2)+.3*grav(4.8,4.2,250,2400,300)
V['mix']=E2*VOL+.38*rev*W(4.4,9.3)+.6*nm(band(nz(N),160,1500)*(.45+.55*np.sin(2*np.pi*.9*t)**2))*W(4.5,9.3)+.4*grav(4.8,4.2,350,2600,130)
# ---- 数字が砕ける音。時刻は wreck.js と合わせてある ----
import math
def crash(a,g=1.,lo=260,hi=6000):
    o=work(a,0,thud(54,.7,.5),.003)*.9+work(a,0,nm(sum(np.pad(np.exp(-np.arange(int(.5*sr)-q)/sr*(7+q%5))*band(nz(int(.5*sr)-q),lo+q%700,hi),(q,0)) for q in(0,900,2300,4100,6800))),.003)*.75
    for k in range(7):o+=work(a+.12+rng.random()*.75,0,thud(120+rng.random()*260,.14,.9),.002)*(.34-.03*k)
    return o*g
def bx(t,off):
    K=[(4.7,-off),(6.5,.56),(7.7,.02),(9.4,1+off)]
    for (a,x0),(b,x1) in zip(K,K[1:]):
        if t<b:p=(1-math.cos(math.pi*(t-a)/(b-a)))/2;return x0+(x1-x0)*p
    return 1+off
HX=[.155,.385,.615,.845];vis=.30;rb=vis*.40;off=rb+.03;BT=[]
for i,x in enumerate(HX):
    t=4.7 if i<2 else 7.7
    while t<9.4 and bx(t,off)+rb*.75<x-vis*.12:t+=.01
    BT.append(t)
print('ball hits',['%.2f'%q for q in BT])
SM=[5.6,6.5,7.4,8.3]
for q in('dig','break','crush','mag','grind'):V[q]=V[q]*.8+sum(crash(a) for a in SM)
V['pile']=V['pile']+.8*sum(crash(a) for a in(5.5,6.7,7.9,9.0))
TP=[6.97,7.22,7.47,7.72]
for q in('dump','mix','paver'):V[q]=V[q]*.85+sum(crash(a,.9) for a in TP)
wh=lambda a,b:work(a,0,nm(band(nz(int((b-a)*sr)),200,900)*np.sin(np.linspace(0,np.pi,int((b-a)*sr)))**2),.05)
V['ball']=V.pop('crane')*.8+.35*wh(4.9,6.3)+.45*wh(7.7,9.3)+sum(crash(a,1.25) for a in BT)+.5*sum(work(a,0,metal(.9,[310,742,1290,2230]),.003) for a in BT)
V['roll']=V['roll']+.8*sum(crash(a,.6,150,1800) for a in(.55,1.4,2.55,10.3))+.5*sum(work(11.25+i*.16,0,np.sin(2*np.pi*np.cumsum(np.interp(T(.28),[0,.28],[260+40*i,620+60*i]))/sr)*np.exp(-T(.28)*9),.01) for i in range(4))
for q in V:
    if q!='roll':V[q]=V[q]+.55*sum(work(11.32+i*.18,0,thud(66,.4,.35),.004) for i in range(4))
raw=np.frombuffer(subprocess.run('ffmpeg -v error -i /home/claude/tokei/jihou-low.mp3 -f s16le -ac 1 -ar 44100 -',shell=True,capture_output=True).stdout,'<i2')/32768
c=np.zeros(N);k=int(3.3*sr);c[:k]=raw[:k]
def loud(v):w=sosfilt(butter(1,300,'hp',fs=sr,output='sos'),v);n=int(.1*sr);return np.sqrt(np.percentile(np.convolve(w*w,np.ones(n)/n,'same'),90))
for q,v in V.items():
    v=sosfilt(butter(2,75,'hp',fs=sr,output='sos'),v);v=np.tanh(1.5*v/np.percentile(np.abs(v),99.8));g=min(.8/np.abs(v).max(),.13/loud(v));y=np.clip(c*.92+v*g*ip([0,3.0,3.5,12.8],[.42,.5,1,1]),-.98,.98)
    subprocess.run(['ffmpeg','-v','error','-y','-f','s16le','-ar','44100','-ac','1','-i','-','-b:a','80k','/home/claude/tokei/machines/snd/%s.mp3'%q],input=(y*32767).astype('<i2').tobytes());print(q,'%.2f'%g,'peak %.2f'%np.abs(y).max(),end=' | ')
