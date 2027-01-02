import numpy as np,cv2,sys
from math import sin,cos,pi,radians as rad,sqrt
from PIL import Image,ImageDraw,ImageFilter
from pets15 import Sc,C,lp
# ---------- 羽（平らな絵を立体の向きに貼る） ----------
TS=5 # 絵の細かさ（1単位=5px）
def spline(p,n=14,closed=True):
    p=np.array(p,float);o=[];m=len(p)
    for i in range(m if closed else m-1):
        a,b,c,d=(p[(i-1)%m],p[i],p[(i+1)%m],p[(i+2)%m]) if closed else (p[max(i-1,0)],p[i],p[i+1],p[min(i+2,m-1)])
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return [tuple(q) for q in o]
class Tex:
    """x,y は羽の上の座標。box=(x0,y0,x1,y1)"""
    def __init__(s,box):
        s.b=box;s.im=Image.new('RGBA',(int((box[2]-box[0])*TS),int((box[3]-box[1])*TS)));s.d=ImageDraw.Draw(s.im)
    def q(s,p):return [((x-s.b[0])*TS,(y-s.b[1])*TS) for x,y in p]
    def shape(s,pts,fill,edge=None,w=1.):
        s.out=spline(pts);s.d.polygon(s.q(s.out),fill=fill)
        m=Image.new('L',s.im.size);ImageDraw.Draw(m).polygon(s.q(s.out),fill=255);s.mask=m;s.edge=(edge,w);return s
    def blob(s,x,y,rx,ry,f,rot=0):
        t=np.linspace(0,2*pi,40);c,n=cos(rad(rot)),sin(rad(rot));s.d.polygon(s.q([(x+rx*cos(a)*c-ry*sin(a)*n,y+rx*cos(a)*n+ry*sin(a)*c) for a in t]),fill=f);return s
    def line(s,pts,f,w=.8):s.d.line(s.q(spline(pts,10,False)+[pts[-1]]),fill=f,width=max(1,int(w*TS)),joint='curve');return s
    def poly(s,pts,f):s.d.polygon(s.q(spline(pts)),fill=f);return s
    def margin(s,f,w,soft=0):
        """ふちどり。w：内側への幅"""
        k=int(w*TS)|1;er=s.mask.filter(ImageFilter.MinFilter(3))
        a=np.array(s.mask);d=cv2.distanceTransform((a>127).astype('uint8'),cv2.DIST_L2,5);m=np.clip((w*TS-d)/(soft*TS+1)+.5,0,1)*(a>127);s.im.paste(Image.new('RGBA',s.im.size,f),(0,0),Image.fromarray((m*255).astype('uint8')));s.d=ImageDraw.Draw(s.im);return s
    def done(s):
        a=np.array(s.im).astype(float);m=np.array(s.mask).astype(float)/255;a[...,3]*=m;s.im=Image.fromarray(a.astype('uint8'));s.d=ImageDraw.Draw(s.im)
        if s.edge[0]:s.d.line(s.q(s.out+[s.out[0]]),fill=s.edge[0],width=int(s.edge[1]*TS),joint='curve')
        return s
class B(Sc):
    def __init__(s,yaw=24,pitch=27,cx=150):super().__init__(yaw,pitch,cx);s.w=[];s.glow=[];s.fit=(1,0,0)
    def wing(s,tex,o,U,V,near):s.w.append((tex,np.array(s.P(o)),s.V(U),s.V(V),near))
    def leg(s,a,b,c,d,r,col,g=5,gloss=.35,hair=0):
        s.cone(a,r*1.25,b,r,col,hair=hair,g=g,k=2,gloss=gloss);s.cone(b,r,c,r*.72,col,hair=hair,g=g,k=2,gloss=gloss);s.cone(c,r*.7,d,r*.5,col,hair=hair,g=g,k=2,gloss=gloss)
    def ant(s,pts,r,col,tip=None,g=6):
        p=spline(pts,5,False)+[pts[-1]];n=len(p)-1
        for i in range(n):s.cone(p[i],r*(1-.5*i/n),p[i+1],r*(1-.5*(i+1)/n),col,hair=0,g=g,k=1,gloss=.2)
        if tip:s.ball(pts[-1],tip,col,hair=0,g=g,k=2,gloss=.3)
    def render(s,glow=True):
        Z,DX,DY=s.fit;mv=lambda p:[p[0]*Z+DX,p[1]*Z+DY,p[2]*Z]
        if Z!=1:
            for q in s.p:
                q[1:4]=mv(q[1:4]);q[4]*=Z;q[13]*=Z;q[18]*=Z
                if q[0]==0:q[5:8]=mv(q[5:8]);q[8]*=Z
                if q[0]==1:q[5:8]=mv(q[5:8]);q[9:12]=mv(q[9:12])
            for q in s.t:q[0:3]=mv(q[0:3]);q[3:6]=mv(q[3:6]);q[6]*=Z;q[7]*=Z;q[12]*=Z
            for q in s.l:q[0:3]=mv(q[0:3]);q[3:6]=mv(q[3:6]);q[6:9]=mv(q[6:9]);q[12]*=Z**.6
            s.w=[(t,np.array(mv(o)),U*Z,V*Z,n) for t,o,U,V,n in s.w]
        im=super().render();A=np.zeros((400,544,4));A0=np.array(im).astype(float)/255;body=A0.copy();body[...,:3]*=body[...,3:]
        def over(dst,src):dst[:]=src+dst*(1-src[...,3:])
        L=np.array([-.38,-.78,.62]);L/=np.linalg.norm(L)
        def draw(near):
            for tex,o,U,V,n in s.w:
                if n!=near:continue
                h=np.cross(U,V);h=h/(np.linalg.norm(h)+1e-9);sh=.80+.28*abs(h@L);t=np.array(tex.im).astype(float)/255;t[...,:3]=np.clip(t[...,:3]*sh,0,1)*t[...,3:]
                x0,y0=tex.b[0],tex.b[1];K=2
                f=lambda u,v:((o[0]+U[0]*u+V[0]*v+10)*1.7*K,(o[1]+U[1]*u+V[1]*v+31)*1.7*K)
                # 縮小でざらつかないよう、先にぼかす
                sc=max(np.hypot(*(np.subtract(f(1,0),f(0,0)))),1)/TS;sv=max(np.hypot(*(np.subtract(f(0,1),f(0,0)))),.5)/TS
                t=cv2.GaussianBlur(t,(0,0),sigmaX=max(.01,.45/sc),sigmaY=max(.01,.45/sv))
                M=cv2.getAffineTransform(np.float32([[0,0],[TS*10,0],[0,TS*10]]),np.float32([f(x0,y0),f(x0+10,y0),f(x0,y0+10)]))
                w=cv2.warpAffine(t,M,(544*K,400*K),flags=cv2.INTER_LINEAR);w=cv2.resize(w,(544,400),interpolation=cv2.INTER_AREA)
                a=w[...,3].astype('float32');e=cv2.dilate((a>.12).astype('uint8'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype('float32');e=cv2.GaussianBlur(e,(0,0),.9);ed=np.zeros_like(w)
                hole=np.clip((a>.12).astype('float32'),0,1);ed[...,3]=np.clip(e-hole,0,1)*.9;over(A,ed);over(A,w)
        for x,y,z,r,c,al in (s.glow if glow else []):
            p=mv(s.P((x,y,z)));r=r*Z;yy,xx=np.mgrid[0:400,0:544];d=np.hypot(xx-(p[0]+10)*1.7,yy-(p[1]+31)*1.7)/(r*1.7);g=np.clip(1-d,0,1)**2*al;q=np.zeros_like(A);q[...,3]=g;q[...,:3]=np.array([int(c[i:i+2],16)/255 for i in(1,3,5)])*g[...,None];over(A,q)
        draw(False);over(A,body);draw(True)
        a=A[...,3:];A[...,:3]=np.where(a>0,A[...,:3]/np.maximum(a,1e-6),0);return Image.fromarray((np.clip(A,0,1)*255).astype('uint8'))
def gait(ph,g,a):
    if ph is None:return 0,0
    s=ph+g*pi;return sin(s)*a,-max(0,cos(s))*a*.55
def legs6(s,hx,y,z0,r,col,ph,sp=(26,34,30),dx=(16,0,-20),kn=10,g0=172,amp=8,air=False,gloss=.4,far=1.):
    """6本足。前・中・後の順。たがい違いに運ぶ"""
    for i in range(3):
        for z in(-1,1):
            ax,ay=gait(ph,(i+(z>0))%2,amp);o=(hx[i],y,z0*z)
            if air:s.leg(o,(hx[i]+dx[i]*.5-4,y+9,(z0+8)*z),(hx[i]+dx[i]*.3-12,y+17,(z0+8)*z),(hx[i]-20,y+22,(z0+6)*z),r,col,gloss=gloss);continue
            f=(hx[i]+dx[i]+ax,g0+ay,(z0+sp[i])*z);k=(hx[i]+dx[i]*.45+ax*.4,y-kn+ay*.5,(z0+sp[i]*.55)*z);m=(f[0]-dx[i]*.12,f[1]-3,(z0+sp[i]*.93)*z)
            s.leg(o,k,m,(f[0]+6,f[1]+2,f[2]+3*z),r,col,gloss=gloss)
CLEAR=(226,240,248,70)
def clearwing(L,Wd,vein=(60,50,40,235),tint=CLEAR,spot=None,wv=.7,n=5,base=None):
    t=Tex((-4,-Wd*.5-4,L+6,Wd*.8+4));t.shape([(0,0),(L*.3,-Wd*.22),(L*.75,-Wd*.3),(L,-Wd*.02),(L*.95,Wd*.3),(L*.65,Wd*.58),(L*.3,Wd*.5),(L*.06,Wd*.2)],tint,vein,1.1)
    if base:t.poly([(0,-Wd*.3),(L*.3,-Wd*.3),(L*.36,Wd*.1),(L*.25,Wd*.6),(0,Wd*.4)],base)
    for i in range(n):q=i/(n-1);t.line([(0,0),(L*.4,Wd*(-.16+.5*q)),(L*(.97-.25*q),Wd*(-.12+.62*q))],vein,wv)
    for i in range(1,n+2):x=L*i/(n+2);t.line([(x,-Wd*.24),(x+2,Wd*.1),(x-3,Wd*.5)],vein,wv*.55)
    if spot:t.blob(L*.84,-Wd*.2,L*.05,Wd*.07,spot)
    return t.done()
def flatwing(tex,s,o,z,th,near=None):
    """上から見た羽。x=前 y=外。th：上がり角度"""
    a=rad(th);s.wing(tex,o,(1,0,0),(0,-sin(a),cos(a)*z),z>0 if near is None else near)

D={};KIND={}
def reg(i,k,ja,en):
    def w(f):D[i]=f;KIND[i]=(k,ja,en);return f
    return w
# ---------- 甲虫 ----------
def beetle(k=0,nod=0,e=0,blink=False,ph=None,fl=None,o=None):
    s=B(o.get('yaw',26),o.get('pitch',30),o.get('cx',140));c=o['col'];gl=o.get('gl',.5);r=o.get('r',20);w=o.get('w',11);x0,x1=o.get('x',(84,136));air=fl is not None
    y=o.get('y',172-9-r)+(0 if ph is None else -abs(sin(ph))*1.2)-(4 if air else 0);yy=y;pc=o.get('pc',c);hc=o.get('hc',pc);lc=o.get('lc','#1d1411');n=[(-1,w),(1,w)]
    F=dict(hair=0,g=0,k=12,gloss=gl)
    def shell(off=None):
        for z in(-1,1):
            if off is None:s.cone((x0,y+r*.12,w*.75*z),r*o.get('back',.78),(x1,y,w*z),r,c,**F)
            else:
                a=rad(off);p0=(x1+4,y-r*.35,w*.7*z);L=x1-x0+r*.9;q=(p0[0]-L*cos(a)*.55,p0[1]-L*sin(a)*.62,p0[2]+L*.62*z);s.cone(p0,r*.42,tuple((u+v)/2 for u,v in zip(p0,q)),r*.72,c,hair=0,g=8 if z>0 else 9,k=4,gloss=gl,fz=1.3);s.cone(tuple((u+v)/2 for u,v in zip(p0,q)),r*.72,q,r*.46,c,hair=0,g=8 if z>0 else 9,k=4,gloss=gl,fz=1.3)
    if air:
        s.cone((x0+4,y+4,0),r*.62,(x1,y+3,0),r*.85,o.get('belly','#2a1d18'),hair=0,g=0,k=8,gloss=.3);shell(38+10*fl)
        t=clearwing(o.get('wl',78),30,(70,50,30,230),(235,214,170,110),n=4);a=rad(62-95*fl)
        for z in(-1,1):s.wing(t,(x1-4,y-r*.5,w*.6*z),(-.38,-sin(a)*.95,cos(a)*.95*z),(-.95,0,-.25*z),z>0)
    else:
        shell();s.line((x1+6,y-r*.98,0),((x0+x1)/2,y-r*1.03,0),(x0-r*.5,y-r*.45,0),o.get('seam','#000000'),1.0,.55)
        if o.get('ridge'):
            for z in(-1,1):
                for q in(.55,1.15):s.line((x1+4,y-r*.95,w*q*z),((x0+x1)/2,y-r*.97,w*q*z),(x0-r*.3,y-r*.5,w*q*.8*z),'#000000',.95,.28)
    px=x1+r*.9+o.get('pg',3);pr=o.get('pr',r*.82)
    for z in(-1,1):s.cone((px-3,y+1,w*.72*z),pr,(px+5,y+3,w*.55*z),pr*.82,pc,hair=o.get('ph',0),flow=(-1,.2,0),g=1,k=10,gloss=o.get('pgl',gl))
    hx=px+pr*.9+o.get('hg',3);hr=o.get('hr',pr*.5);hy=y+5+nod*1.2
    s.cone((hx-4,hy,-hr*.4),hr,(hx+3,hy+1,hr*.4),hr*.9,hc,hair=0,g=2,k=5,gloss=gl)
    for z in(-1,1):s.eye((hx+hr*.25,hy-hr*.25,(hr*.95+1)*z),o.get('er',hr*.36),(.5,-.2,.8*z),o.get('ec','#24150e'),.3,rim=.3)
    if o.get('head'):o['head'](s,hx,hy,hr,px,y,pr,e)
    hxs=o.get('hips',(px-2,x1-4,x1-24));legs6(s,hxs,y+r*.45,w+r*.35,o.get('lr',3.4),lc,ph,o.get('sp',(20,26,22)),o.get('dx',(20,2,-24)),o.get('kn',8),amp=o.get('amp',9),air=air)
    for q in o.get('spots',[]):
        # (x割合, 横割合, 半径, 色) 背中側の表面に
        t,z,R,cc=q;X=x0-r*.5+(x1-x0+r*1.1)*t;Z=z*(w+r);d=max(0,1-(max(0,abs(Z)-w)/r)**2);Y=y-r*sqrt(d)*(1 if .15<t<.9 else .8)
        for zz in((-1,1) if z else (1,)):s.paint((X,Y,Z*zz),(X+.1,Y,Z*zz),R,cc,1.2,o.get('sn',1.5),g=0)
    for f in o.get('extra',[]):f(s,x0,x1,y,r,w,px,pr,hx,hy)
    return s
def mk(**o):return lambda k=0,nod=0,e=0,blink=False,ph=None,fl=None:beetle(k,nod,e,blink,ph,fl,o)
def clubs(s,hx,hy,hr,e,col='#3a2018',L=18):
    for z in(-1,1):s.ant([(hx+2,hy-1,hr*.8*z),(hx+8+L*.3,hy-4,(hr+8+e*.2)*z),(hx+4+L*.8,hy-2,(hr+13+e*.3)*z)],1.5,col,2.8)
def horns(col,main,tho=None,pr2=None):
    def f(s,hx,hy,hr,px,y,pr,e):
        G=dict(hair=0,g=2,k=3,gloss=.55);b=(hx,hy-hr*.3,0)
        for seg in main:
            p=[(hx+a,hy+b2,c) for a,b2,c,_ in seg];R=[q[3] for q in seg]
            for i in range(len(p)-1):s.cone(p[i],R[i],p[i+1],R[i+1],col,**G)
        for seg in(tho or[]):
            p=[(px+a,y+b2,c) for a,b2,c,_ in seg];R=[q[3] for q in seg]
            for i in range(len(p)-1):s.cone(p[i],R[i],p[i+1],R[i+1],pr2 or col,hair=0,g=1,k=3,gloss=.55)
        clubs(s,hx,hy,hr,e)
    return f
KH=horns('#3a1812',[[(2,-4,0,5),(18,-16,0,4),(34,-36,0,3.8)],[(34,-36,0,3.6),(40,-46,9,2.6),(41,-54,15,1.5)],[(34,-36,0,3.6),(40,-46,-9,2.6),(41,-54,-15,1.5)],[(40,-46,9,2.4),(47,-46,11,1.4)],[(40,-46,-9,2.4),(47,-46,-11,1.4)]],[[(2,-12,0,5),(12,-26,0,3.6),(18,-32,4,1.6)],[(12,-26,0,3.2),(18,-32,-4,1.6)]])
reg('kabuto','walk','カブトムシ','Rhino beetle')(mk(col='#5a2417',pc='#4a1d13',hc='#3a1812',gl=.55,r=23,w=12,head=KH))
reg('hercules','walk','ヘラクレスオオカブト','Hercules beetle')(mk(col='#b9a63c',pc='#15110f',hc='#15110f',lc='#15110f',gl=.5,r=22,w=12,x=(64,112),cx=126,spots=[(.3,.35,3,'#2a2414'),(.55,.6,2.6,'#2a2414'),(.7,.25,2.2,'#2a2414'),(.42,.8,2.4,'#2a2414')],sn=3,
  head=horns('#15110f',[[(2,0,0,5),(26,-4,0,4),(50,-18,0,3),(62,-30,0,1.6)],[(28,-5,0,3),(30,-12,0,1.5)],[(44,-14,0,2.6),(44,-21,0,1.3)]],[[(0,-14,0,8),(26,-34,0,5.5),(56,-42,0,4),(82,-34,0,2)],[(44,-40,0,3.4),(46,-31,6,1.6)],[(44,-40,0,3.4),(46,-31,-6,1.6)]])))
reg('caucasus','walk','コーカサスオオカブト','Caucasus beetle')(mk(col='#2c2a22',pc='#1c1b18',hc='#1c1b18',lc='#15110f',gl=.75,r=23,w=12,x=(72,122),cx=132,
  head=horns('#1c1b18',[[(2,-2,0,5),(24,-12,0,4),(40,-34,0,1.8)],[(24,-12,0,3),(22,-20,0,1.4)]],[[(2,-10,13,6),(30,-28,22,4.4),(54,-26,16,1.8)],[(2,-10,-13,6),(30,-28,-22,4.4),(54,-26,-16,1.8)],[(8,-14,0,4),(18,-22,0,1.6)]])))
def jaws(col,pts,teeth=(),r=4.2):
    def f(s,hx,hy,hr,px,y,pr,e):
        for z in(-1,1):
            p=[(hx+a,hy+b,c*z) for a,b,c in pts];n=len(p)-1
            for i in range(n):s.cone(p[i],r*(1-.62*i/n),p[i+1],r*(1-.62*(i+1)/n),col,hair=0,g=2,k=3,gloss=.5)
            for a,b,c,d in teeth:s.cone((hx+a,hy+b,c*z),r*.5,(hx+a+2,hy+b,(c-d)*z),r*.2,col,hair=0,g=2,k=2,gloss=.5)
        clubs(s,hx,hy,hr,e,L=14)
    return f
reg('nokogiri','walk','ノコギリクワガタ','Saw stag beetle')(mk(col='#5c2417',pc='#4c1d13',gl=.45,r=18,w=13,x=(76,126),cx=134,pr=16,hr=12,er=3.6,head=jaws('#4c1d13',[(8,0,8),(22,2,20),(38,8,24),(52,10,17),(58,8,8)],[(26,4,20,7),(34,7,22,5),(41,9,22,5),(47,10,19,5)])))
reg('miyama','walk','ミヤマクワガタ','Miyama stag')(mk(col='#6b4a24',pc='#5f4220',hc='#4f3618',gl=.3,r=18,w=13,x=(76,126),cx=134,pr=15,hr=14,er=3.6,extra=[lambda s,x0,x1,y,r,w,px,pr,hx,hy:[s.cone((hx-9,hy-7,11*z),6,(hx-13,hy-10,19*z),4,'#4f3618',hair=0,g=2,k=5,gloss=.3) for z in(-1,1)]],head=jaws('#2e1d10',[(9,0,9),(24,2,18),(40,6,20),(56,8,16)],[(22,2,16,8),(36,6,19,5),(44,7,18,5),(53,8,16,7)])))
reg('ookuwa','walk','オオクワガタ','Giant stag beetle')(mk(col='#1d1a1a',gl=.6,r=18,w=15,x=(76,128),cx=132,pr=17,hr=13,er=3.4,lc='#151212',ridge=1,head=jaws('#171414',[(9,1,9),(22,3,22),(36,5,22),(46,6,11)],[(30,4,22,11)],5.2)))
reg('giraffe','walk','ギラファノコギリクワガタ','Giraffe stag')(mk(col='#3a211a',gl=.5,r=16,w=12,x=(58,102),cx=124,pr=14,hr=12,er=3.2,head=jaws('#2e1a15',[(8,1,8),(26,2,17),(50,6,17),(74,10,13),(92,11,9)],[(30,3,16,9),(56,7,15,5),(64,9,14,5),(72,10,12,5),(86,11,10,6)],4.4)))
reg('kanabun','fly','カナブン','Drone beetle')(mk(col='#8a7a2c',gl=1.2,r=23,w=12,x=(96,138),hr=10,lc='#4d4018',belly='#4d4018',head=lambda s,hx,hy,hr,px,y,pr,e:clubs(s,hx,hy,hr,e)))
reg('kogane','fly','コガネムシ','Scarab beetle')(mk(col='#1fa03c',pc='#27a840',gl=1.2,r=25,w=11,x=(100,138),hr=10,lc='#1d5a2a',belly='#1d5a2a',head=lambda s,hx,hy,hr,px,y,pr,e:clubs(s,hx,hy,hr,e)))
def tama(s,x0,x1,y,r,w,px,pr,hx,hy):
    for z in(-1,1):s.paint((px+8,y-pr*.72,(w*.9)*z),(x0-6,y-r*.5,(w*.85)*z),3.6,'#c2352a',1.5,1.5,g=-1)
reg('tamamushi','fly','タマムシ','Jewel beetle')(mk(col='#25b04a',pc='#2cb356',gl=1.2,r=16,w=11,back=.5,x=(62,132),cx=132,hr=10,er=5,lc='#1e7a48',belly='#9a5a20',extra=[tama],head=lambda s,hx,hy,hr,px,y,pr,e:[s.ant([(hx+3,hy-3,6*z),(hx+12,hy-9,(13+e*.2)*z),(hx+22,hy-10,(18+e*.3)*z)],1.4,'#1e5a48') for z in(-1,1)]))
def lady(c,sp,pw):
    def ex(s,x0,x1,y,r,w,px,pr,hx,hy):
        for z in(-1,1):s.paint((px+5,y-pr*.25,(pr*.95)*z),(px+8,y-pr*.2,pr*z),5,pw,1,1,g=1)
    return mk(col=c,pc='#1b1716' if pw!='#1b1716' else '#f4efd8',hc='#1b1716' if pw!='#1b1716' else '#efe6c0',gl=.85,r=33,w=6,back=1,x=(134,142),cx=142,pr=17,pg=-9,hg=-1,hr=10,er=3.6,lr=3,y=132,sp=(16,20,16),dx=(16,2,-18),hips=(160,142,124),kn=-6,spots=sp,sn=.6,extra=[ex],wl=84,belly='#231a18',
      head=lambda s,hx,hy,hr,px,y,pr,e:[s.ant([(hx+4,hy-3,5*z),(hx+11,hy-7,(10+e*.2)*z),(hx+16,hy-5,(13+e*.3)*z)],1.4,'#3a2a20',2.2) for z in(-1,1)])
reg('tentou','fly','ナナホシテントウ','Ladybug')(lady('#e0301e',[(.93,0,6.5,'#15100f'),(.62,.42,7,'#15100f'),(.30,.34,6.5,'#15100f'),(.48,.86,6.5,'#15100f')],'#f6f0e0'))
reg('kiiro','fly','キイロテントウ','Yellow ladybug')(lady('#f5cf1e',[],'#1b1716'))
def longh(s,hx,hy,hr,px,y,pr,e):
    for z in(-1,1):
        p=spline([(hx+4,hy-5,7*z),(hx+22,hy-34,(20+e*.3)*z),(hx-6,hy-62,(36+e*.5)*z),(hx-56,hy-64,(46+e*.5)*z)],4,False)
        for i in range(len(p)-1):s.cone(p[i],2.2,p[i+1],1.9,'#e9edf2' if i%2 else '#17181c',hair=0,g=6,k=.6,gloss=.3)
    for z in(-1,1):s.cone((hx+8,hy+5,4*z),3.4,(hx+15,hy+9,2*z),1.6,'#17181c',hair=0,g=2,k=2,gloss=.4)
reg('kamikiri','walk','ゴマダラカミキリ','Longhorn beetle')(mk(col='#1b1c22',gl=.7,r=17,w=11,back=.66,x=(70,128),cx=134,pr=13.5,hr=11,er=4.2,lc='#3a3f4a',spots=[(a,b,2.9,'#f4f4f0') for a,b in((.2,.3),(.3,.75),(.42,.3),(.5,.7),(.6,.2),(.68,.62),(.8,.35),(.86,.75),(.12,.7),(.36,.95),(.75,.95))],sn=1.5,head=longh,sp=(24,30,28)))
reg('hanmyou','walk','ハンミョウ','Tiger beetle')(mk(col='#1f4fb8',pc='#1f9a5a',hc='#1f8f8a',gl=1.15,r=17,w=10,x=(82,128),cx=134,pr=11.5,hr=11.5,er=6.4,ec='#6b4a22',lc='#2b6a6a',lr=2.5,sp=(30,36,34),dx=(24,4,-34),kn=22,y=132,amp=12,spots=[(.72,.55,8,'#c2352a'),(.72,.0,6,'#c2352a'),(.45,.62,3.6,'#f6f2e6'),(.2,.5,3.4,'#f6f2e6'),(.9,.8,3,'#f6f2e6')],head=lambda s,hx,hy,hr,px,y,pr,e:[s.ant([(hx+6,hy-2,6*z),(hx+20,hy-14,(16+e*.2)*z),(hx+38,hy-18,(26+e*.3)*z)],1.4,'#2b5a5a') for z in(-1,1)]+[s.cone((hx+9,hy+5,6*z),3,(hx+21,hy+8,1.5*z),1.1,'#f0ead2',hair=0,g=2,k=1,gloss=.5) for z in(-1,1)]))
def hotaru(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
    on=not blink
    def ex(s,x0,x1,y,r,w,px,pr,hx,hy):
        s.p+= [];c='#e9ff7a';X=x0-14
        s.cone((X+12,y+4,0),11,(X-2,y+6,0),8.5,c,hair=0,g=7,k=4,gloss=.1)
        if on:
            for q in s.p[-1:]:q[15]=.95;q[16]=1.5;q[17]=.30
            s.glow.append((X+2,y+5,0,58,'#d8ff5a',.75))
        s.line((px+12,y-pr*.95,0),(px+3,y-pr*1.05,0),(px-10,y-pr*.9,0),'#2a0f0c',3.2,.9)
    return beetle(k,nod,e,blink,ph,fl,dict(col='#25222a',pc='#e0604e',hc='#1b181c',gl=.3,r=14,w=10,back=.8,x=(86,134),cx=138,pr=12.5,hr=8.5,er=4.6,lr=2.4,belly='#2a2422',wl=70,y=146,extra=[ex],head=lambda s,hx,hy,hr,px,y,pr,e:[s.ant([(hx+4,hy-3,5*z),(hx+18,hy-12,(14+e*.2)*z),(hx+34,hy-12,(22+e*.3)*z)],1.5,'#1b181c') for z in(-1,1)]))
reg('hotaru','fly','ゲンジボタル','Firefly')(hotaru)
def snout(s,hx,hy,hr,px,y,pr,e):
    s.cone((hx+4,hy+1,0),6,(hx+20,hy+14,0),3.8,'#7a5f46',hair=0,g=2,k=5,gloss=.15);s.cone((hx+20,hy+14,0),3.8,(hx+26,hy+24,0),3.4,'#5a4534',hair=0,g=2,k=4,gloss=.15)
    for z in(-1,1):s.ant([(hx+15,hy+9,4*z),(hx+20,hy-2,(12+e*.2)*z),(hx+32,hy+4,(17+e*.3)*z)],1.5,'#4a382a',2.6)
reg('zou','walk','ゾウムシ','Weevil')(mk(col='#8c6f52',pc='#7d6148',gl=.1,r=25,w=9,x=(98,130),cx=134,pr=17,hr=11,er=4,lc='#5a4534',ridge=1,spots=[(.3,.3,5,'#c9b18f'),(.62,.6,6,'#4f3c2c'),(.5,.1,4,'#c9b18f'),(.8,.3,5,'#4f3c2c'),(.2,.7,5,'#4f3c2c')],sn=7,head=snout))
reg('gengoro','walk','ゲンゴロウ','Diving beetle')(mk(col='#1f3a2c',gl=.85,r=24,w=14,x=(92,138),cx=136,pr=21,pg=-6,hr=12,er=4.6,lc='#8a5a24',sp=(14,16,30),dx=(18,2,-40),kn=-4,extra=[lambda s,x0,x1,y,r,w,px,pr,hx,hy:[s.paint((x0-8,y+3,(w+r*.62)*z),(px+14,y+5,(w+pr*.62)*z),3.6,'#dca23c',1,1,g=-1) for z in(-1,1)]],head=lambda s,hx,hy,hr,px,y,pr,e:[s.ant([(hx+4,hy,7*z),(hx+14,hy-5,(16+e*.2)*z),(hx+26,hy-4,(22+e*.3)*z)],1.2,'#a8742c') for z in(-1,1)]))
reg('goliath','walk','ゴライアスハナムグリ','Goliath beetle')(mk(col='#5a2a1c',pc='#f0ece0',hc='#f4f1e8',gl=.25,r=28,w=12,x=(88,134),cx=134,pr=22,hr=11,er=4,lr=4.2,lc='#1a1514',ec='#1a1210',spots=[(.95,.0,9,'#efe9da'),(.92,.55,7,'#efe9da')],sn=5,extra=[lambda s,x0,x1,y,r,w,px,pr,hx,hy:[s.paint((px+14,y-pr*.72,a*z),(px-14,y-pr*.9,a*1.25*z),2.5,'#17120f',1,1.2,g=1) for a,z in((5,1),(5,-1),(14,1),(14,-1))]],head=lambda s,hx,hy,hr,px,y,pr,e:[s.cone((hx+6,hy+1,0),4,(hx+14,hy-3,6*z),2,'#f4f1e8',hair=0,g=2,k=3,gloss=.2) for z in(-1,1)]))
# ---------- チョウ・ガ ----------
FW=[(9,0),(24,26),(36,64),(33,76),(20,72),(2,58),(-7,32),(-7,0)];HW=[(3,0),(0,30),(-12,52),(-32,58),(-46,46),(-46,24),(-32,6),(-12,0)]
def bfly(o):
    fw,hw=o['tex']()
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=B(30,40,150);air=fl is not None;y=128 if air else 152;th=78-104*fl if air else 14+(3 if nod>0 else -3 if nod<0 else 0)+(5 if blink else 0);c=o.get('body','#231d1a');h=o.get('hair',3);r=o.get('br',5.4)
        for z in(-1,1):
            flatwing(hw,s,(142,y-3,2*z),z,th-5);flatwing(fw,s,(150,y-4,2*z),z,th)
        w=dict(hair=h,flow=(-1,.1,0),k=5,g=0)
        s.cone((96 if not o.get('fat') else 102,y+4,0),r*.55,(134,y+1,0),r,c,**w);s.cone((136,y-1,0),r*1.35,(156,y-2,0),r*1.25,c,**w);s.ball((167,y-3+nod,0),r*.95,c,**w)
        if o.get('bstripe'):
            for i in range(6):s.paint((100+i*6,y-4,0),(100+i*6,y+4,0),1.6,o['bstripe'],.8,1)
        for z in(-1,1):
            s.eye((169,y-4+nod,r*.8*z),r*.6,(.5,-.2,.8*z),'#3a2a1c',.3,rim=.3)
            if o.get('feather'):
                s.ant([(170,y-7,3*z),(182,y-16,(9+e*.2)*z),(194,y-20,(16+e*.3)*z)],1.3,o['feather'])
                for i in range(6):t=i/6;s.ant([(172+t*20,y-9-t*10,(5+t*10)*z),(174+t*20,y-15-t*9,(8+t*12)*z)],1.,o['feather']);s.ant([(172+t*20,y-9-t*10,(5+t*10)*z),(178+t*20,y-6-t*9,(8+t*8)*z)],1.,o['feather'])
            else:s.ant([(170,y-7,3*z),(188,y-18,(10+e*.2)*z),(206,y-24,(18+e*.3)*z)],1.1,o.get('ac','#1c1715'),2.3)
        if not air:legs6(s,(158,151,145),y+4,3,1.3,'#2a221e',None,(10,12,11),(10,0,-10),2)
        return s
    return f
def L_(*a):return a
def tx(box,pts,fill,edge,w=1.2):return Tex(box).shape(pts,fill,edge,w)
BF=(-20,-4,50,92);BH=(-76,-4,16,74)
def veins(t,o,pts,c,w=.7):
    for p in pts:t.line([o,((o[0]+p[0])/2+1,(o[1]+p[1])/2+1),p],c,w)
FV=[(34,68),(24,72),(10,64),(-2,48),(-6,30)];HV=[(-4,40),(-16,54),(-32,57),(-45,44),(-44,24),(-30,8)]
K=(26,22,20,255)
def T_ageha():
    Y=(246,232,160,255);f=tx(BF,[(9,0),(26,30),(40,72),(36,84),(20,74),(2,58),(-7,32),(-7,0)],Y,K);veins(f,(2,2),[(38,76),(28,78),(12,68),(0,54),(-6,34)],K,1.6);f.margin(K,9,1)
    for i in range(7):t=i/6;f.blob(32-36*t,72-34*t-4*sin(t*3),2.6,1.8,Y,45)
    for i in range(4):f.line([(6+i*1.5,8+i*8),(12+i*3,10+i*9)],K,2.6)
    h=tx(BH,[(3,0),(0,32),(-12,54),(-30,58),(-42,54),(-58,62),(-66,58),(-60,50),(-47,42),(-46,22),(-32,6),(-12,0)],Y,K);veins(h,(-4,4),HV,K,1.5);h.margin(K,11,1)
    for x,y in((-6,40),(-16,49),(-28,52),(-39,47),(-42,34)):h.blob(x,y,4,2.6,(70,130,220,255),40)
    for x,y in((-3,46),(-14,54),(-30,57)):h.blob(x,y,2.6,1.5,Y,40)
    h.blob(-38,13,5,4,(232,120,40,255));h.blob(-38,13,1.8,1.5,K);return f.done(),h.done()
def T_white():
    w=(250,250,244,255);f=tx(BF,FW,w,(120,120,115,255));veins(f,(2,2),FV,(205,205,195,255),.6);f.poly([(36,62),(34,80),(18,76),(24,64)],(70,68,70,255));f.blob(14,48,4.4,4.4,(60,58,60,255));f.blob(1,38,3.8,3.8,(60,58,60,255));f.blob(4,4,10,8,(190,190,185,120))
    h=tx(BH,HW,w,(120,120,115,255));veins(h,(-4,4),HV,(210,210,200,255),.6);h.blob(0,26,4,3.4,(70,68,70,255));return f.done(),h.done()
def T_yellow():
    w=(248,214,60,255);f=tx(BF,FW,w,(70,60,40,255));veins(f,(2,2),FV,(222,186,40,255),.6);f.margin((60,48,40,255),9,1)
    for x,y in((27,62),(18,61),(9,53)):f.blob(x,y,2.8,2,w,45)
    f.blob(15,36,2.8,2.8,(50,40,35,255));h=tx(BH,HW,w,(70,60,40,255));veins(h,(-4,4),HV,(222,186,40,255),.6);h.margin((90,70,45,255),4,1);h.blob(-18,28,4.4,4.4,(240,140,40,255));return f.done(),h.done()
def T_morpho():
    b=(30,110,240,255);f=tx(BF,[(9,0),(26,30),(42,70),(36,84),(18,76),(0,60),(-8,34),(-8,0)],b,K)
    f.poly([(6,4),(22,30),(30,60),(14,58),(2,36)],(70,170,255,255));veins(f,(2,2),FV,(14,60,150,255),.8);f.margin(K,8,2)
    for x,y in((36,72),(30,76),(22,74)):f.blob(x,y,1.6,1.6,(255,255,255,255))
    h=tx(BH,[(3,0),(0,34),(-12,58),(-34,64),(-50,50),(-50,24),(-34,6),(-12,0)],b,K);h.poly([(-4,8),(-8,36),(-24,44),(-38,30),(-24,10)],(70,170,255,255));veins(h,(-4,4),HV,(14,60,150,255),.8);h.margin(K,6,2);return f.done(),h.done()
def dots(t,pts,c=(255,255,255,255),r=1.5):
    for x,y in pts:t.blob(x,y,r,r,c)
def edge_dots(t,n,inset,c,r,a0=0,a1=1):
    o=np.array(t.out);cen=o.mean(0);m=len(o)
    for i in range(n):
        q=o[int((a0+(a1-a0)*i/n)*m)%m];v=cen-q;v=v/np.linalg.norm(v);t.blob(*(q+v*inset),r,r,c)
def T_monarch():
    w=(236,124,28,255);f=tx(BF,FW,w,K);veins(f,(2,2),FV,K,1.8);f.poly([(34,60),(38,80),(16,76),(18,62),(26,52)],K);f.margin(K,7);edge_dots(f,13,2.6,(255,255,255,255),1.2,.22,.72);dots(f,[(30,62),(26,68),(21,66)],(250,190,110,255),2.4)
    h=tx(BH,HW,w,K);veins(h,(-4,4),HV,K,1.8);h.margin(K,7);edge_dots(h,14,2.6,(255,255,255,255),1.2,.14,.72);return f.done(),h.done()
def T_omurasaki():
    w=(64,44,40,255);f=tx(BF,FW,w,K);f.poly([(6,2),(18,26),(14,46),(-2,40),(-7,10)],(90,70,200,255));dots(f,[(28,58),(20,60),(10,54),(24,46),(14,40),(2,44),(-2,30)],(250,250,240,255),2.4);edge_dots(f,9,4,(240,220,130,255),1.5,.25,.7)
    h=tx(BH,HW,w,K);h.poly([(0,4),(-4,34),(-22,42),(-34,24),(-18,6)],(90,70,200,255));dots(h,[(-10,38),(-22,44),(-34,40),(-20,28),(-10,24)],(250,250,240,255),2.2);edge_dots(h,9,4,(240,220,130,255),1.5,.16,.7);h.blob(-40,20,3.4,3,(226,70,80,255));return f.done(),h.done()
def T_aosuji():
    a=(90,214,220,255);f=tx(BF,[(9,0),(26,30),(42,74),(37,82),(22,68),(4,50),(-5,30),(-7,0)],K,K)
    for i in range(8):t=i/7;f.blob(30-30*t,64-54*t,5.4-1*(1-t),2.4+3.4*t,a,-40)
    h=tx(BH,[(3,0),(0,28),(-12,48),(-30,54),(-48,52),(-48,38),(-40,16),(-14,0)],K,K);h.poly([(0,6),(-4,24),(-24,20),(-34,10),(-16,4)],a)
    for x,y in((-8,40),(-18,45),(-30,46),(-40,42)):h.blob(x,y,2.6,1.4,a,50)
    return f.done(),h.done()
def T_shijimi():
    w=(120,160,236,255);f=tx(BF,[(8,0),(20,24),(28,54),(24,62),(12,60),(-2,48),(-8,28),(-7,0)],w,(60,60,80,255));veins(f,(2,2),[(26,56),(16,58),(4,50),(-4,36)],(92,126,206,255),.6);f.margin((60,62,84,255),4,2);f.margin((240,240,245,255),1)
    h=tx(BH,[(3,0),(0,26),(-10,44),(-26,48),(-38,38),(-38,20),(-26,4),(-12,0)],w,(60,60,80,255));veins(h,(-4,4),[(-6,38),(-20,46),(-34,38),(-36,20)],(92,126,206,255),.6);h.margin((60,62,84,255),3,1);h.margin((240,240,245,255),1);edge_dots(h,7,5,(40,42,60,255),1.4,.22,.7);return f.done(),h.done()
def eyespot(t,x,y,r,cols):
    for i,c in enumerate(cols):t.blob(x+i*.3,y,r*(1-i/len(cols)),r*(1-i/len(cols)),c)
def T_kujaku():
    w=(190,54,34,255);f=tx(BF,[(9,0),(24,26),(38,60),(30,74),(22,66),(4,60),(-7,34),(-7,0)],w,(70,40,30,255));f.margin((96,66,50,255),4,1);eyespot(f,26,58,10,[(240,200,120,255),(50,30,40,255),(90,120,210,255),(200,70,60,255)]);f.poly([(12,16),(20,30),(10,32),(6,20)],K);f.blob(18,42,5,3.4,K,40);f.blob(4,42,3,2.4,K)
    h=tx(BH,HW,w,(70,40,30,255));h.margin((110,84,64,255),8,2);eyespot(h,-16,40,11,[(210,200,180,255),(40,30,40,255),(70,110,220,255),(40,30,50,255)]);return f.done(),h.done()
def T_luna():
    w=(206,236,206,255);f=tx(BF,[(12,0),(28,24),(44,62),(38,76),(22,66),(2,56),(-8,34),(-7,0)],w,(150,80,110,255),1.1);f.line([(12,2),(28,26),(43,62)],(160,70,110,255),2.2);eyespot(f,20,38,3.6,[(150,70,90,255),(244,232,150,255),(60,50,60,255)]);f.line([(28,64),(14,46),(-2,36)],(176,212,170,255),1)
    h=tx((-96,-4,16,74),[(3,0),(0,28),(-12,46),(-34,50),(-56,46),(-76,54),(-88,50),(-78,42),(-58,32),(-40,12),(-14,0)],w,(150,170,140,255),1.);eyespot(h,-20,26,3.6,[(150,70,90,255),(244,232,150,255),(60,50,60,255)]);return f.done(),h.done()
def T_sukashiba():
    f=clear2([(8,0),(18,26),(26,60),(18,64),(4,40),(-5,20),(-6,0)],BF);h=clear2([(3,0),(0,20),(-8,36),(-20,34),(-22,16),(-10,0)],BH);return f,h
def clear2(p,b,c=(60,40,34,255)):
    t=tx(b,p,(230,240,246,90),c,1.3);o=p[0];veins(t,(0,2),[p[2],p[3],p[4]],c,.9);return t.done()
for i,ja,en,t,o in(('ageha','ナミアゲハ','Swallowtail',T_ageha,dict(body='#2a2622',bstripe='#f0e2a0')),('monshiro','モンシロチョウ','Cabbage white',T_white,dict(body='#6a6a68',hair=4)),('monki','モンキチョウ','Clouded yellow',T_yellow,dict(body='#a08a3c',hair=4,ac='#a04a5a')),('morpho','モルフォチョウ','Blue morpho',T_morpho,{}),('monarch','オオカバマダラ','Monarch',T_monarch,{}),('omurasaki','オオムラサキ','Purple emperor',T_omurasaki,dict(br=6.4)),('aosuji','アオスジアゲハ','Bluebottle',T_aosuji,{}),('shijimi','ヤマトシジミ','Blue',T_shijimi,dict(body='#5a6480',hair=4)),('kujaku','クジャクチョウ','Peacock butterfly',T_kujaku,dict(body='#4a3026',hair=4)),('luna','オオミズアオ','Luna moth',T_luna,dict(body='#f4f2ea',hair=6,br=7.5,feather='#b08a4a',fat=1)),('sukashiba','オオスカシバ','Hawk moth',T_sukashiba,dict(body='#8aa03a',hair=5,br=10,fat=1,bstripe='#8a2c22',ac='#2a2420'))):
    reg(i,'fly',ja,en)(bfly(dict(tex=t,**o)))
# ---------- トンボ ----------
def dragon(o):
    vc=(60,44,34,255);ti=o.get('tint',(230,240,248,60));L=o.get('wl',80);W=o.get('ww',17);n=o.get('n',5)
    fw=clearwing(L,W,vc,ti,o.get('stig',(110,50,30,255)),.55,n,o.get('base'));hw=clearwing(L*.94,W*1.25,vc,ti,o.get('stig',(110,50,30,255)),.55,n,o.get('base'))
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=B(28,40,138);air=fl is not None;y=122 if air else 146;c=o['ab'];t=o['th'];r=o.get('r',5);d=o.get('dam')
        for z in(-1,1):
            for j,(tex,x) in enumerate(((hw,146),(fw,158))):
                if d and not air:a=rad(76);s.wing(tex,(x-4,y-11,1.5*z),(-.97,-.16 if j else -.1,.05*z),(0,.9,.25*z),z>0);continue
                a=rad((34-62*fl if (j==0) else -28+62*fl) if air else 4);q=(.16 if j else -.16)
                s.wing(tex,(x,y-9,3*z),(q,-sin(a),cos(a)*z),(-1,0,.1*z),z>0)
        n_=9;x0=o.get('x0',38);cl=o.get('claspers',1)
        for i in range(n_):
            a,b=i/n_,(i+.94)/n_;X=lambda q:138-(138-x0)*q;R=lambda q:r*(1.1-.35*sin(pi*min(1,q*1.5))*(.9 if not d else .2)+(.1 if q>.8 else 0))
            col=c if not o.get('tip') or i<7 else o['tip'];s.cone((X(a),y-3+a*a*5,0),R(a),(X(b),y-3+b*b*5,0),R(b),col,hair=0,g=0,k=.8,gloss=.35)
            if o.get('ring'):s.paint((X(a)-4,y-9,0),(X(a)-4,y+9,0),2.4,o['ring'],.6,.5)
        s.cone((144,y-2,0),r*1.9,(162,y-2,0),r*2,t,hair=o.get('hair',0),flow=(-1,0,0),g=1,k=6,gloss=.25)
        for st in o.get('ts',[]):
            for z in(-1,1):s.paint((st,y-10,9*z),(st-5,y+6,10*z),2.4,o['tsc'],.8,1,g=1)
        hx=178;s.ball((hx,y-1+nod,0),r*1.15,o.get('face',t),hair=0,g=2,k=4,gloss=.3);ew=r*(1.5 if not d else 1.0)
        for z in(-1,1):s.eye((hx+(0 if not d else 1),y-4+nod,(r*1.05 if not d else r*1.7)*z),ew,(.35,-.35,.8*z),o['eye'],.985,rim=-.9)
        s.cone((hx+6,y+3+nod,-2),3,(hx+6,y+3+nod,2),3,o.get('face',t),hair=0,g=2,k=3,gloss=.3)
        for i,x in enumerate((164,158,152)):
            for z in(-1,1):
                if air:s.leg((x,y+6,5*z),(x+6,y+14,8*z),(x-2,y+19,7*z),(x-8,y+22,6*z),1.3,'#231a16')
                else:s.leg((x,y+6,5*z),(x+12-i*8,y+5,(16+i*2)*z),(x+16-i*13,170,(20+i*3)*z),(x+20-i*14,173,(21+i*3)*z),1.4,'#231a16')
        return s
    return f
reg('akatombo','fly','アキアカネ','Red dragonfly')(dragon(dict(ab='#d8301e',th='#a8502a',eye='#7a2a1c',face='#c04a2a',ts=(156,146),tsc='#2a1a14')))
reg('oniyanma','fly','オニヤンマ','Golden-ringed dragonfly')(dragon(dict(ab='#1b1816',ring='#f2cf2c',th='#1b1816',eye='#22a860',face='#e6c832',ts=(158,147),tsc='#f2cf2c',r=5.6,wl=86,ww=19,x0=18,stig=(30,24,20,255))))
reg('shiokara','fly','シオカラトンボ','Skimmer dragonfly')(dragon(dict(ab='#a8c0d8',tip='#1f2630',th='#8ea8c2',eye='#2a78b0',face='#8fb0cc',r=5.8,x0=46,stig=(40,34,34,255))))
reg('ginyanma','fly','ギンヤンマ','Emperor dragonfly')(dragon(dict(ab='#5a3a24',th='#7ac23c',eye='#4aa83c',face='#8fcc48',r=5.6,wl=86,ww=19,x0=24,tint=(240,222,170,70),ring='#7fb8e0',stig=(150,90,30,255))))
reg('itotombo','fly','イトトンボ','Damselfly')(dragon(dict(ab='#2a90d8',ring='#15202a',th='#2a90d8',eye='#1f6ab0',face='#3aa0e0',r=3.4,wl=66,ww=11,x0=36,dam=1,ts=(156,),tsc='#15202a',n=3)))
# ---------- バッタ・コオロギ ----------
def hopper(o):
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=B(22,24,140);j=lambda a,b:lp(a,b,k);c=o['col'];b=o.get('belly',c);g=o.get('gl',.25);T=16*k
        def R(p):
            a=rad(-T);x,y=p[0]-140,p[1]-140;return(140+x*cos(a)-y*sin(a),140+x*sin(a)+y*cos(a)-10*k,p[2])
        r=o.get('r',13);x0=o.get('x0',64);yb=o.get('y',146);cone=lambda a,ra,d,rb,col,**w:s.cone(R(a),ra,R(d),rb,col,**dict(dict(hair=0,k=6,gloss=g),**w))
        cone((x0+14,yb+3,0),r*.45,(108,yb+1,0),r*.95,b,g=0);cone((108,yb+1,0),r*.95,(146,yb-2,0),r*1.08,b,g=0)
        for i in range(6):s.line(R((x0+22+i*12,yb-4,r*.7)),R((x0+21+i*12,yb+3,r*.95)),R((x0+22+i*12,yb+9,r*.6)),'#000000',.95,.3)
        cone((150,yb-5,-r*.28),r*1.02,(164,yb-5,r*.28),r*1.0,o.get('pc',c),g=1) ; cone((150,yb-5,r*.28),r*1.02,(164,yb-5,-r*.28),r*1.0,o.get('pc',c),g=1)
        # 前ばね
        wc=o.get('wc',c);wx=o.get('wx',44)
        for z in(-1,1):
            cone((146,yb-9,r*.62*z),r*.55,((146+wx)/2,yb-8,r*.7*z),r*.52,wc,g=4,k=3,fz=1.2);cone(((146+wx)/2,yb-8,r*.7*z),r*.52,(wx,yb-3,r*.28*z),r*.22,wc,g=4,k=3,fz=1.2)
            for q in o.get('ws',[]):s.paint(R((q[0],yb-10,r*1.15*z)),R((q[0]-4,yb-4,r*1.25*z)),q[1],o['wsc'],1.5,5,g=4)
            for i in range(3):s.line(R((142,yb-12+i*4,r*1.12*z)),R(((142+wx)/2,yb-11+i*4,r*1.16*z)),R((wx+12,yb-6+i*2,r*.55*z)),o.get('wv','#000000'),.95,.25)
        # 頭
        H=o.get('head','round');hx,hy=(178,yb-6+nod) if H!='cone' else (176,yb-6+nod);hc=o.get('hc',c)
        if H=='cone':cone((hx-4,hy+2,0),r*.9,(hx+34,hy-22,0),r*.28,hc,g=2);ex=(hx+20,hy-15,r*.5)
        else:cone((hx-3,hy,0),r*.95,(hx+2,hy+r*.55,0),r*.72,hc,g=2);ex=(hx+3,hy-r*.32,r*.72)
        for z in(-1,1):
            s.eye(R((ex[0],ex[1],ex[2]*z)),o.get('er',r*.36),(.45,-.1,.85*z),o.get('ec','#5a3c20'),.45,rim=.0)
            L=o.get('al',46);ac=o.get('ac','#6a5030');s.ant([R((ex[0]+4,ex[1]-4,ex[2]*.5*z)),R((ex[0]+4+L*.45,ex[1]-10-L*.32,(ex[2]+L*.22+e*.2)*z)),R((ex[0]+(L if L<70 else L*.2),ex[1]-8-L*(.42 if L<70 else .72),(ex[2]+L*.45+e*.4)*z))],1.25,ac)
        # 足
        lc=o.get('lc',c);F=o.get('fem',1)
        for z in(-1,1):
            for i,x in enumerate((162,148)):
                a=R((x,yb+5,r*.7*z));p=j((x+(12 if i==0 else -4),yb+4,(r+14)*z),(x-2,yb+8,(r+6)*z));q=j((x+(18 if i==0 else -8),171,(r+20)*z),(x-16,yb+14,(r+6)*z));s.leg(a,p if k<.01 else p,q,(q[0]+6,q[1]+2*(1-k),q[2]),2.1,lc,gloss=g)
            a=R((126,yb+3,(r+2)*z));kn=j((88,yb-34*F,(r+12)*z),(74,yb+20,(r+6)*z));an=j((74+26*(1-F),170,(r+17)*z),(20,yb+44,(r+6)*z));to=(an[0]+j((11,),(-10,))[0],an[1]+2,an[2])
            m=tuple(u*.62+v*.38 for u,v in zip(a,kn));s.cone(a,5.2,m,7.4*F**.3,lc,hair=0,g=5,k=3,gloss=g);s.cone(m,7.4*F**.3,kn,2.8,lc,hair=0,g=5,k=3,gloss=g);s.cone(kn,2.7,an,2,o.get('tc',lc),hair=0,g=5,k=2,gloss=g);s.cone(an,2,to,1.6,o.get('tc',lc),hair=0,g=5,k=2,gloss=g)
            for i in range(5):s.line(tuple(u+(v-u)*(.2+.13*i) for u,v in zip((a[0],a[1]-5,a[2]+6*z),(kn[0],kn[1]-2,kn[2]+2*z))),tuple(u+(v-u)*(.24+.13*i) for u,v in zip((a[0],a[1],a[2]+7*z),(kn[0],kn[1],kn[2]+3*z))),tuple(u+(v-u)*(.2+.13*i) for u,v in zip((a[0],a[1]+5,a[2]+6*z),(kn[0],kn[1]+2,kn[2]+2*z))),'#000000',.95,.25)
        if o.get('ex'):o['ex'](s,R,yb,r,k)
        return s
    return f
reg('tonosama','hop','トノサマバッタ','Migratory locust')(hopper(dict(col='#5fa63a',belly='#c2b070',wc='#8a6a42',ws=[(130,3.6),(112,4),(94,4),(78,3.4),(62,3)],wsc='#4a3420',lc='#6aa63e',tc='#c2603a',r=14.5,wx=34)))
reg('shouryou','hop','ショウリョウバッタ','Long-headed locust')(hopper(dict(col='#6fb93e',belly='#a8cc70',wc='#7cc24a',head='cone',r=10.5,x0=44,wx=14,er=4.2,al=30,ac='#8a9a4a',ws=[(100,2)],wsc='#a8cc70',lc='#7fc04c')))
def cerci(s,R,yb,r,k):
    for z in(-1,1):s.ant([R((84,yb-1,4*z)),R((62,yb-8,10*z)),R((46,yb-10,16*z))],1.3,'#2a1c14')
reg('kirigirisu','hop','キリギリス','Katydid')(hopper(dict(col='#4f9a34',belly='#9ac060',wc='#6a5a34',pc='#6a7a34',ws=[(120,3),(104,3),(90,3)],wsc='#2e241a',r=14,wx=66,al=96,ac='#8a6a40',lc='#5aa03a')))
reg('kutsuwa','hop','クツワムシ','Giant katydid')(hopper(dict(col='#5aae3c',belly='#a8cc70',wc='#58b03c',r=17,wx=36,al=96,ac='#7a8a48',lc='#63b244',wv='#1f4a14',y=140)))
reg('koorogi','hop','エンマコオロギ','Field cricket')(hopper(dict(col='#33221a',belly='#4a3226',wc='#2a1b14',pc='#241711',hc='#1f1410',gl=.5,r=14.5,wx=78,al=84,ac='#3a281c',lc='#4a3022',fem=.72,ec='#1a100c',ex=lambda s,R,yb,r,k:(cerci(s,R,yb,r,k),[s.line(R((184,yb-15,4*z)),R((188,yb-13,7*z)),R((189,yb-9,10*z)),'#d8a860',2,.8) for z in(-1,1)]))))
def suzuw(s,R,yb,r,k):
    cerci(s,R,yb,r,k)
    t=Tex((-4,-22,58,30));t.shape([(0,-4),(18,-16),(40,-17),(54,-2),(42,16),(18,18),(0,6)],(70,52,40,190),(30,20,14,255),1.2)
    for q in(-10,-3,5,12):t.line([(4,q*.4),(28,q*1.1),(50,q*.5)],(200,170,130,200),.7)
    t.done()
    for z in(-1,1):s.wing(t,R((150,yb-16,2*z)),(-.96,-.34,.10*z),(.05,-.35 if z<0 else .55,.8*z),z>0)
reg('suzumushi','hop','スズムシ','Bell cricket')(hopper(dict(col='#3a2a22',belly='#4a362a',wc='#3a2a22',pc='#2a1e18',hc='#2a1e18',r=10.5,x0=78,wx=96,al=110,ac='#f0ece0',lc='#5a4232',fem=.74,ec='#1a100c',ex=suzuw)))
# ---------- カマキリ ----------
def mantis(o):
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=B(22,22,140);c=o['col'];b=0 if ph is None else -abs(sin(ph))*1.5;g=dict(hair=0,gloss=.25)
        s.cone((62,140+b,0),7,(104,136+b,0),12,o.get('ab',c),g=0,k=8,**g);s.cone((104,136+b,0),12,(132,128+b,0),8,o.get('ab',c),g=0,k=8,**g)
        for z in(-1,1):s.cone((132,120+b,4*z),5,(92,126+b,8*z),8.5,o.get('wc',c),g=4,k=3,fz=1.3,**g);s.cone((92,126+b,8*z),8.5,(44,138+b,4*z),3,o.get('wc',c),g=4,k=3,fz=1.3,**g);s.line((132,118+b,9*z),(92,124+b,16*z),(50,137+b,7*z),o.get('wv','#2a4a18'),1,.4)
        s.cone((132,126+b,0),6.5,(160,98+b,0),4.6,c,g=1,k=4,**g);s.cone((160,98+b,0),4.6,(176,76+b,0),6.4,c,g=1,k=4,**g)
        H=(183,60+b+nod*1.4);s.cone((H[0],H[1],-9),5.4,(H[0],H[1],9),5.4,c,g=2,k=6,**g);s.cone((H[0]+1,H[1],0),8,(H[0]+7,H[1]+13,0),3.6,c,g=2,k=6,**g)
        for z in(-1,1):
            s.eye((H[0]+2,H[1]-3,13*z),6.2,(.6,-.05,.6*z),o.get('ec','#b8d86a'),.93,rim=-.6);s.ant([(H[0]+4,H[1]-6,3*z),(H[0]+20,H[1]-26,(10+e*.2)*z),(H[0]+40,H[1]-38,(18+e*.4)*z)],1.1,o.get('ac','#6a7a3a'))
            sw=0 if ph is None else sin(ph+(z>0)*pi)*3;a=(170,88+b,6*z);p=(184+sw,120+b,13*z);q=(214+sw,98+b,14*z);t=(200+sw,122+b,14*z)
            s.cone(a,3.6,p,4.6,c,g=5,k=3,**g);s.cone(p,5,q,3.6,c,g=5,k=3,**g);s.cone(q,3.4,t,2,o.get('sc',c),g=6,k=2,**g);s.cone(t,1.8,(208+sw,131+b,15*z),1.3,o.get('sc',c),g=6,k=2,**g)
            for i in range(6):u=i/6;s.cone((p[0]+(q[0]-p[0])*u+3,p[1]+(q[1]-p[1])*u+4,p[2]),1.3,(p[0]+(q[0]-p[0])*u+5,p[1]+(q[1]-p[1])*u+9,p[2]),.5,o.get('sp','#3a4a1c'),g=5,k=1,**g)
            for i,(x,fx) in enumerate(((132,156),(122,92))):
                dx,dy=gait(ph,(i+(z>0))%2,10);s.leg((x,130+b,6*z),(x+(fx-x)*.45+dx*.4,104+b+dy*.4,22*z),(fx+dx,170+dy,31*z),(fx+dx+8,173+dy,33*z),2.1,o.get('lc',c),gloss=.25)
                if o.get('petal'):s.cone((x+(fx-x)*.2,118+b,12*z),5.5,(x+(fx-x)*.38,108+b,19*z),6.5,'#f6c6d6',g=7,k=3,fz=1.5,**g)
        return s
    return f
reg('kamakiri','walk','オオカマキリ','Praying mantis')(mantis(dict(col='#6fb33c',wc='#7dbb48',ab='#a8c468')))
reg('hanakama','walk','ハナカマキリ','Orchid mantis')(mantis(dict(col='#f8e6ec',wc='#fbf2f2',ab='#f3b8cc',sc='#f0a8c0',sp='#d88aa4',ec='#e8a0b8',ac='#c8909c',wv='#d8a0b0',petal=1,lc='#f8dfe7')))
# ---------- セミ ----------
def cicada(o):
    w1=clearwing(86,30,o.get('v',(60,84,50,255)),o.get('tint',(228,240,240,70)),None,1.,6,o.get('base'));w2=clearwing(54,24,o.get('v',(60,84,50,255)),o.get('tint',(228,240,240,70)),None,.9,4)
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=B(24,28,146);air=fl is not None;y=134 if air else 148;c=o['col'];g=dict(hair=0,gloss=.4);r=o.get('r',1.)
        s.cone((88,y+5,0),6*r,(112,y+2,0),15*r,o.get('ab',c),g=0,k=8,**g);s.cone((112,y+2,0),15*r,(134,y,0),17*r,o.get('ab',c),g=0,k=8,**g)
        for i in range(5):s.line((94+i*8,y-7-i*1.6,-9),(93+i*8,y-10-i*1.7,2),(94+i*8,y-3-i,13),o.get('ring','#000000'),1.5,.55)
        for z in(-1,1):s.cone((142,y-2,8*z),16*r,(158,y-2,9*z),14*r,c,g=1,k=10,**g)
        for p in o.get('mk',[]):
            for z in(-1,1):s.paint((p[0],y-16,p[1]*z),(p[2],y-15,p[3]*z),p[4],o['mc'],1,2,g=1)
        s.cone((174,y+nod,-15*r),8*r,(174,y+nod,15*r),8*r,o.get('hc',c),g=2,k=6,**g);s.cone((180,y+2+nod,-5),8*r,(180,y+2+nod,5),8*r,o.get('hc',c),g=2,k=8,**g)
        for z in(-1,1):s.eye((175,y-2+nod,21*r*z),6.6*r,(.35,-.25,.85*z),o.get('ec','#3a2a20'),.35,rim=.0);s.ant([(185,y-2+nod,8*z),(194,y-7+nod,(12+e*.2)*z)],1,'#2a2420')
        for z in(-1,1):s.ball((180,y-7+nod,3.4*z),1.5,'#d84a3a',hair=0,g=2,k=.5,gloss=.6)
        for z in(-1,1):
            if air:
                a=rad(60-92*fl);s.wing(w2,(138,y-10,10*z),(-.45,-sin(a)*.9,cos(a)*.9*z),(-.9,0,-.3*z),z>0);s.wing(w1,(152,y-11,11*z),(-.1,-sin(a),cos(a)*z),(-1,0,0),z>0)
            else:s.wing(w1,(152,y-15,8*z),(-.985,.05,.13*z),(-.03,.62 if z>0 else .30,.72*z),z>0)
        legs6(s,(164,154,144),y+10,11,2.6,o.get('lc','#3a3a24'),None,(13,15,13),(14,0,-12),0,air=air);return s
    return f
reg('minmin','fly','ミンミンゼミ','Robust cicada')(cicada(dict(col='#2a6a4a',ab='#22282a',ring='#7ab89a',mc='#16181a',mk=[(150,0,140,0,3),(156,9,142,11,2.6)],lc='#3f7a4a',v=(70,120,80,255))))
reg('abura','fly','アブラゼミ','Large brown cicada')(cicada(dict(col='#3a2418',ab='#1f1714',ring='#c8c0b0',mc='#8a5a34',mk=[(152,6,142,8,2)],lc='#5a3a22',v=(70,44,26,255),tint=(150,96,54,240))))
reg('kuma','fly','クマゼミ','Bear cicada')(cicada(dict(col='#1b1a1c',ab='#232022',ring='#d8d4c8',mc='#c0905a',mk=[(140,12,134,14,2)],lc='#4a4a2a',r=1.08,v=(90,130,60,255))))
reg('higurashi','fly','ヒグラシ','Evening cicada')(cicada(dict(col='#4a8a44',ab='#a8643a',ring='#3a2418',mc='#2a2a1c',mk=[(150,0,140,0,2),(154,8,142,9,1.8)],lc='#6a8a44',r=.9,v=(80,110,70,255))))
# ---------- ハチ・アリ・ナナフシ ----------
def bee(o):
    w1=clearwing(58,20,(70,56,44,255),(228,236,244,80),None,.9,4);w2=clearwing(38,15,(70,56,44,255),(228,236,244,80),None,.8,3)
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=B(24,26,142);air=fl is not None;y=128 if air else 142;r=o.get('r',1);h=o.get('hair',4)
        s.cone((88,y+10,0),9*r,(106,y+5,0),17*r,o['ab'],g=0,k=8,hair=h*.5,flow=(-1,.2,0),gloss=.3);s.cone((106,y+5,0),17*r,(126,y,0),14*r,o['ab'],g=0,k=8,hair=h*.5,flow=(-1,.2,0),gloss=.3)
        for i in range(o.get('ns',4)):X=90+i*11;s.paint((X,y-22,0),(X-4,y+30,0),0,o['st'],.1,0);[s.paint((X-a*.18,y+5+20*sin(rad(t)),20*cos(rad(t))),(X-a*.18,y+5+20*sin(rad(t+30)),20*cos(rad(t+30))),5.2,o['st'],1.2,1.4) for t in range(0,360,30) for a in(1,)]
        s.ball((144,y-2,0),18*r,o['th'],g=1,hair=h*1.6,flow=(-1,.1,0),gloss=.1);s.cone((166,y+2+nod,-4),11*r,(168,y+5+nod,4),10.5*r,o['hd'],g=2,k=6,hair=h*.6,flow=(-1,0,0),gloss=.2)
        for z in(-1,1):
            s.eye((170,y+1+nod,10.5*r*z),6.2*r,(.5,-.1,.8*z),'#2a1a12',.35,rim=.2);s.ant([(176,y-4+nod,4*z),(186,y-14+nod,(8+e*.2)*z),(197,y-10+nod,(13+e*.3)*z)],1.5,'#231a16')
            a=rad(58-80*fl) if air else 0
            if air:s.wing(w2,(136,y-14,8*z),(-.5,-sin(a),cos(a)*.9*z),(-.9,0,-.2*z),z>0);s.wing(w1,(144,y-16,8*z),(-.25,-sin(a),cos(a)*z),(-1,0,0),z>0)
            else:s.wing(w1,(146,y-17,7*z),(-.93,-.16,.34*z),(.25,.28,.75*z),z>0)
        legs6(s,(156,146,136),y+12,9,2.5,o.get('lc','#3a281c'),None,(12,14,13),(14,0,-14),-2,air=air)
        if o.get('pollen'):
            for z in(-1,1):s.ball((120,y+(24 if not air else 26),20*z),5.4,'#f2b02c',hair=2,g=5,k=2)
        return s
    return f
reg('mitsubachi','fly','ミツバチ','Honey bee')(bee(dict(ab='#d8962c',st='#33221a',th='#c89a50',hd='#4a3424',pollen=1,hair=4)))
reg('kumabachi','fly','クマバチ','Carpenter bee')(bee(dict(ab='#1f1b1e',st='#1f1b1e',th='#f2c42a',hd='#1f1b1e',hair=5,r=1.16,lc='#1f1b1e')))
def ari(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
    s=B(22,24,140);c='#25211f';g=dict(hair=0,gloss=.6);b=0 if ph is None else -abs(sin(ph));y=144+b
    s.cone((78,y-2,0),15,(98,y-4,0),17,c,g=0,k=8,**g);[s.line((82+i*10,y-19,-4),(80+i*10,y-16,12),(81+i*10,y-4,17),'#a89878',1,.5) for i in(0,1,2)]
    s.cone((116,y-4,0),4.4,(120,y-8,0),5,c,g=1,k=3,**g);s.cone((126,y-2,0),7.5,(150,y-5,0),10,c,g=1,k=6,**g);s.cone((172,y-7+nod,-5),12,(176,y-3+nod,5),11.5,c,g=2,k=8,**g);s.cone((172,y-7+nod,5),12,(176,y-3+nod,-5),11.5,c,g=2,k=8,**g)
    for z in(-1,1):
        s.eye((176,y-9+nod,12*z),3.8,(.5,-.2,.8*z),'#3a2418',.3,rim=.3);s.ant([(184,y-10+nod,6*z),(198,y-28+nod,(16+e*.2)*z)],1.7,c);s.ant([(198,y-28+nod,(16+e*.2)*z),(212,y-24+nod,(20+e*.3)*z),(224,y-16+nod,(22+e*.4)*z)],1.7,c);s.cone((184,y+3+nod,5*z),3,(194,y+6+nod,2*z),1.4,c,g=2,k=2,**g)
    legs6(s,(152,142,132),y+4,7,2.4,c,ph,(26,34,32),(26,2,-32),20,amp=12);return s
reg('ari','walk','クロオオアリ','Carpenter ant')(ari)
def nana(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
    s=B(20,20,140);c='#8f9a4a';g=dict(hair=0,gloss=.12);b=0 if ph is None else -abs(sin(ph))*1.4;y=112+b;X=[20,52,84,116,148,180,202]
    for i in range(6):s.cone((X[i],y+6-i*1.6,0),3.6+(i%2)*.4,(X[i+1]-1,y+4.6-i*1.6,0),4.2,c if i%2 else '#98a252',g=0,k=1,**g)
    s.cone((204,y-5+nod,0),5.4,(214,y-5+nod,0),4.6,c,g=2,k=4,**g)
    for z in(-1,1):s.eye((212,y-7+nod,4.4*z),2.4,(.5,-.2,.8*z),'#3a2a18',.3,rim=.3);s.ant([(216,y-7+nod,2*z),(232,y-16+nod,(8+e*.2)*z),(246,y-18+nod,(14+e*.3)*z)],1.1,'#7a7a3a')
    for i,(x,fx) in enumerate(((190,228),(140,150),(112,70))):
        for z in(-1,1):dx,dy=gait(ph,(i+(z>0))%2,10);s.leg((x,y+2,3*z),(x+(fx-x)*.5+dx*.4,y-22+dy*.4,20*z),(fx+dx,170+dy,30*z),(fx+dx+7,173+dy,31*z),1.9,'#7f8a40',gloss=.1)
    return s
reg('nanafushi','walk','ナナフシ','Stick insect')(nana)
def frames(i):
    f=D[i];k=KIND[i][0];L=[(0,0,0,False),(0,0,0,True),(0,1,0,False),(0,-1,0,False)]
    if k=='fly':return [f(*a) for a in L]+[f(1,fl=t/4) for t in range(5)],3,3
    L+=[(0,0,16,False),(0,0,-16,False)]
    if k=='walk':return [f(*a) for a in L]+[f(0,ph=t/10*2*pi) for t in range(10)],4,4
    return [f(*a) for a in L]+[f(t/6) for t in range(1,7)],4,3
def fitted(i,pool=map):
    """全部のコマが枠に収まる、いちばん大きい倍率と位置を決める"""
    fr,c,h=frames(i);fly=KIND[i][0]=='fly';bb=[]
    for q in fr:q.z0=(list(map(list,q.p)),list(map(list,q.t)),list(map(list,q.l)),list(q.w))
    # いったん広い視野に縮めて測る
    for q in fr:q.fit=(.5,75,40)
    for im in pool(lambda q:q.render(False),fr):a=im.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox();bb.append([((a[0]/1.7-10)-75)/.5,((a[1]/1.7-31)-40)/.5,((a[2]/1.7-10)-75)/.5,((a[3]/1.7-31)-40)/.5])
    U=lambda l:[min(b[0] for b in l),min(b[1] for b in l),max(b[2] for b in l),max(b[3] for b in l)]
    g=[fr[:4],fr[4:]] if fly else [fr];bs=[U(bb[:4]),U(bb[4:])] if fly else [U(bb)];rest=U(bb[:4])
    Z=min([min(290/(b[2]-b[0]),(205 if n else 205)/(b[3]-b[1])) for n,b in enumerate(bs)]+[1.75])
    for n,(l,b) in enumerate(zip(g,bs)):
        dx=150-(b[0]+b[2])/2*Z;dy=(190-rest[3]*Z) if n==0 else 87-(b[1]+b[3])/2*Z
        if n==0 and b[1]*Z+dy<-24:dy=-24-b[1]*Z
        for q in l:q.p,q.t,q.l,q.w=[list(v) for v in q.z0];q.fit=(Z,dx,dy)
    return fr,c,h,Z
if __name__=='__main__':
    import concurrent.futures as cf
    print(len(D));j=[]
    pass
    with cf.ThreadPoolExecutor(2) as x:
        for i in(sys.argv[1:] or D):fr,c,h,Z=fitted(i,x.map);j+=[fr[0],fr[4] if KIND[i][0]=='fly' else fr[8] if KIND[i][0]=='walk' else fr[11]]
        r=list(x.map(lambda q:q.render(),j))
    for p in range(0,len(r),36):
        q=r[p:p+36];w=6;h=-(-len(q)//w);o=Image.new('RGB',(w*330,h*243),'#1d3c66')
        for n,z in enumerate(q):z=z.resize((330,243),Image.LANCZOS);o.paste(z,(n%w*330,n//w*243),z)
        o.save('/tmp/bug%d.png'%(p//36))
