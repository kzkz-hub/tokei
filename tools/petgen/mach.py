import numpy as np,struct,subprocess,sys
from math import sin,cos,pi,radians as rad,hypot,atan2,degrees
from PIL import Image
from pets15 import C
Y='#f2b01a';OR='#ee7420';BL='#2c6cc8';GN='#3a9a4c';RD='#d4362a';WH='#eef0f0';K='#232428';GR='#868b92';SV='#c6cbd0';DK='#3a3c42';GL='#2c4454';TY='#1b1b1d';LM='#c8d82a';SB='#58a8dc';ST='#6a6e74'
def rt(pts,deg=0,at=(0,0),s=1.):
    c,n=cos(rad(deg)),sin(rad(deg));return [(at[0]+s*(x*c-y*n),at[1]+s*(x*n+y*c)) for x,y in pts]
def mix(*v):
    """a=0..1 を、並んだ値の間で補う"""
    def f(a):
        a=min(1,max(0,a))*(len(v)-1);i=min(int(a),len(v)-2);t=a-i;t=t*t*(3-2*t);return v[i]+(v[i+1]-v[i])*t
    return f
def beam(a,b,wa,wm,wb,bend=0,m=.5):
    dx,dy=b[0]-a[0],b[1]-a[1];L=hypot(dx,dy) or 1;n=(dy/L,-dx/L);c=(a[0]+dx*m+n[0]*bend,a[1]+dy*m+n[1]*bend);o=lambda p,w:(p[0]+n[0]*w/2,p[1]+n[1]*w/2)
    return [o(a,wa),o(c,wm),o(b,wb),o(b,-wb),o(c,-wm),o(a,-wa)]
def pol(p,L,deg):return (p[0]+L*cos(rad(deg)),p[1]-L*sin(rad(deg)))
class M:
    def __init__(s,yaw=27,pitch=13):
        a,b=rad(yaw),rad(pitch);s.G=np.array([[1,0,0],[0,cos(b),sin(b)],[0,-sin(b),cos(b)]])@np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]]);s.o=np.array([150.,186.,0.]);s.r=[];s.l=[];s.pt=[];s.fit=(1,0,0)
    def V(s,p):
        Z,X,Yy=s.fit;q=s.G@(np.array(p,float)-s.o)+s.o;return [q[0]*Z+X,q[1]*Z+Yy,q[2]*Z]
    def poly(s,pts,z0,z1,col,r=.7,gl=.22,e=0):
        if z0>z1:z0,z1=z1,z0
        s.r.append(('p',list(pts),z0,z1,r,col,gl,e))
    def rect(s,x0,y0,x1,y1,z0,z1,col,r=.7,gl=.22):s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,col,r,gl)
    def dec(s,pts,z,col,gl=.2,t=.45):s.poly(pts,z-.3,z+t,col,.12,gl)
    def drect(s,x0,y0,x1,y1,z,col,gl=.2):s.dec([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,col,gl)
    def cyl(s,x,y,r,z0,z1,col,rd=.7,gl=.22):s.r.append(('c',x,y,r,min(z0,z1),max(z0,z1),rd,col,gl))
    def rod(s,a,b,r,col,rb=None,gl=.3):s.r.append(('r',a,b,r,r if rb is None else rb,col,gl))
    def line(s,a,b,col,w=.9,al=.95):s.l.append((a,b,col,w,al))
    def hyd(s,a,b,z,r=2.5,col=DK):
        m=(a[0]*.45+b[0]*.55,a[1]*.45+b[1]*.55);s.rod((*a,z),(*m,z),r,col);s.rod((*m,z),(*b,z),r*.55,'#d8dde2',gl=.6)
    def render(s):
        Z,DX,DY=s.fit;R=[];pg=[]
        for q in s.r:
            z9=[0]*9
            if q[0]=='r':
                _,a,b,ra,rb,col,gl=q;R.append([0,*s.V(a),ra*Z,*s.V(b),rb*Z,0,0,0,1,.05,0,*C(col),0,0,1,0,gl,0,0,0,0,0,0,1]);continue
            if q[0]=='p':
                _,pts,z0,z1,r,col,gl,e=q;xs=[p[0] for p in pts];ys=[p[1] for p in pts];i0=len(pg);pg+=pts;ab=(i0,len(pts),0);rr=min(r,(z1-z0)*.45)
            else:_,x,y,rad_,z0,z1,rd,col,gl=q;xs=[x-rad_,x+rad_];ys=[y-rad_,y+rad_];ab=(x,y,0);rr=rad_
            c=[s.V((x,y,z)) for x in(min(xs),max(xs)) for y in(min(ys),max(ys)) for z in(z0,z1)];bx=[min(p[0] for p in c),min(p[1] for p in c),max(p[0] for p in c),max(p[1] for p in c)]
            R.append([3 if q[0]=='p' else 4,*ab,rr,z0,z1,0,(0 if q[0]=='p' else q[6]),bx[0],bx[1],bx[2],1,.05,0,*C(col),0,bx[3],0,0,gl,0,0,0,0,0,0,1])
        L=[[*s.V(a),*s.V(tuple((u+v)/2 for u,v in zip(a,b))),*s.V(b),*C(c),max(.95,w*Z),al] for a,b,c,w,al in s.l]
        P=[[*s.V(a),*s.V(b),r*Z,sf*Z,0,*C(c),n] for a,b,r,c,sf,n in s.pt]
        hd=[*s.G.flatten(),*s.o,Z,DX,DY]
        f=lambda v:np.array(v,'<f4').tobytes() if v else b''
        o=subprocess.run(['/home/claude/petgen/mach'],input=struct.pack('4i',len(R),len(P),len(L),len(pg))+f(hd)+f(R)+f(P)+f(L)+f(pg),capture_output=True);return Image.frombytes('RGBA',(680,500),o.stdout)
# ---------- 足まわり ----------
def wheel(s,x,y,r,w,zo,col=SV,ph=0,lug=0,hub=.56):
    """zo：外側の面のz。手前と奥に付ける"""
    for z in(-1,1):
        s.cyl(x,y,r,z*(zo-w),z*zo,TY,min(3,r*.2),.12)
        if lug:
            for i in range(lug):t=ph+2*pi*i/lug;c=(x+cos(t)*r*.97,y+sin(t)*r*.97);s.poly(rt([(-r*.07,-r*.09),(r*.07,-r*.09),(r*.07,r*.09),(-r*.07,r*.09)],degrees(t)+18,c),z*(zo-w*.95),z*(zo-.4),TY,.4,.1)
        if z>0:
            s.cyl(x,y,r*hub,zo-2,zo+.5,col,.5,.35);s.cyl(x,y,r*hub*.74,zo-1,zo+.9,DK if col!=DK else ST,.3);s.cyl(x,y,r*.2,zo,zo+2,col,.5,.4)
            for i in range(5):t=ph+2*pi*i/5;s.cyl(x+cos(t)*r*hub*.48,y+sin(t)*r*hub*.48,r*.075,zo,zo+1.6,col,.2,.4)
def track(s,x0,x1,y0,y1,zo,w=12,ph=0,col=DK,up=0):
    """ph 0〜1：くつ板1枚ぶんの送り"""
    r=(y1-y0)/2;yc=(y0+y1)/2;n=22
    def path(R):
        o=[]
        for i in range(7):t=pi/2+pi*i/6;o.append((x0+r+cos(t)*R,yc-up*0+sin(t)*R))
        for i in range(7):t=-pi/2+pi*i/6;o.append((x1-r+cos(t)*R,yc+sin(t)*R))
        return o
    P=2*(x1-x0-2*r)+2*pi*r;N=max(8,int(P/7));L=x1-x0-2*r
    def at(d):
        d%=P
        if d<L:return (x0+r+d,yc-r,0)
        d-=L
        if d<pi*r:t=-pi/2+d/r;return (x1-r+cos(t)*r,yc+sin(t)*r,degrees(t)+90)
        d-=pi*r
        if d<L:return (x1-r-d,yc+r,180)
        t=pi/2+(d-L)/r;return (x0+r+cos(t)*r,yc+sin(t)*r,degrees(t)+90)
    for z in(-1,1):
        s.poly(path(r-.8),z*(zo-w),z*zo,'#2a2b2e',.6,.15)
        for i in range(N):x,y,d=at((i+ph)*P/N);s.poly(rt([(-2.5,-1),(2.5,-1),(2.5,1.4),(-2.5,1.4)],d,(x,y)),z*(zo-w-.6),z*(zo+.6),'#3d3f44',.3,.3)
    s.poly(path(r-4.2),zo-1,zo+.7,'#15161a',.3,.1);s.poly([(x0+r,yc-2.2),(x1-r,yc-2.2),(x1-r,yc+2),(x0+r,yc+2)],zo,zo+1.5,col,.4)
    for x in(x0+r,x1-r):
        s.cyl(x,yc,r*.62,zo-1,zo+1.6,col,.5,.3);s.cyl(x,yc,r*.24,zo,zo+2.4,GR,.4,.4)
        for i in range(5):t=ph*2*pi/5*1.0+2*pi*i/5;s.cyl(x+cos(t)*r*.43,yc+sin(t)*r*.43,r*.09,zo+1,zo+2.1,K,.2)
    m=max(2,int(L/13))
    for i in range(m):s.cyl(x0+r+L*(i+.5)/m,y1-4.4,3.1,zo-1,zo+1.3,ST,.4,.3)
def lamp(s,x,y,z,col='#ffd23a',d=1.6):s.rect(x-.5,y-2.2,x+d,y+2.2,z-3,z+3,col,.4,.6)
def beacon(s,x,y,z=0,col='#ff8a1e'):s.rod((x,y,z),(x,y-3.4,z),2.5,col,2.1,.8);s.rect(x-3,y+.5,x+3,y+2.2,z-3,z+3,K,.3)
def cab(s,x,y0,y1,w,z0,z1,col,slope=8,roof=None,win=GL,back=0):
    """運転室。x：後ろの位置 w：長さ y0：屋根 y1：床"""
    t=[(x+back,y0),(x+w-slope,y0),(x+w,y0+(y1-y0)*.52),(x+w,y1),(x,y1)];s.poly(t,z0,z1,col,1.2)
    h=y1-y0;s.dec([(x+back+3,y0+4),(x+w*.42,y0+4),(x+w*.42,y0+h*.55),(x+3,y0+h*.55)],z1,win,.8);s.dec([(x+w*.5,y0+4),(x+w-slope-1.5,y0+4),(x+w-3,y0+h*.53),(x+w-3,y0+h*.80),(x+w*.5,y0+h*.80)],z1,win,.8)
    s.poly([(x+w-slope+2.2,y0+4),(x+w+1.1,y0+h*.53),(x+w+1.1,y0+h*.84),(x+w-2,y0+h*.84),(x+w-2.4,y0+h*.53),(x+w-slope-2,y0+4)],z0+2.5,z1-2.5,win,.3,.9)
    s.rect(x+back-2,y0-3,x+w-slope+4,y0,z0-1,z1+1,roof or col,.9);s.line((x+w*.46,y0+5,z1+.8),(x+w*.46,y1-2,z1+.8),K,.9,.5)
def stripes(s,x0,y0,x1,y1,z,n=6,a=Y,b=K):
    s.drect(x0,y0,x1,y1,z,a);w=(x1-x0)/n;h=y1-y0
    for i in range(n):
        X=x0+i*w;s.dec([(X,y1),(X+w*.5,y1),(min(x1,X+w*.5+h*.5),y0),(min(x1,X+h*.5),y0)],z+.3,b)
def grille(s,x0,y0,x1,y1,z,n=5,c=K):
    for i in range(n):y=y0+(y1-y0)*i/(n-1);s.line((x0,y,z+.6),(x1,y,z+.6),c,1,.7)
# ---------- 油圧ショベルの型 ----------
BK=[(-3,-4),(4,-4),(13,4),(17,14),(14,24),(4,28),(-10,26),(-8,22),(0,20),(2,10)]
def bucket(s,p,rot,sc,z,w,col=DK):
    s.poly(rt(BK,rot,p,sc),z-w,z+w,col,.7,.25)
    for i in range(4):q=z-w+w*2*(i+.5)/4;s.poly(rt([(-9,22),(-9,26.5),(-17,25)],rot,p,sc),q-1.3,q+1.3,SV,.3,.4)
def upper(s,cx,col,dy=0,sc=1.,cabc=None,cw=None):
    X=lambda x:cx+x*sc;Yy=lambda y:154+dy-(154-y)*sc
    s.rect(X(-15),Yy(153),X(15),Yy(160),-14,14,K)
    s.poly([(X(-50),Yy(153)),(X(-50),Yy(128)),(X(-46),Yy(124)),(X(-4),Yy(124)),(X(2),Yy(138)),(X(30),Yy(140)),(X(30),Yy(153))],-24*sc,24*sc,col,1.2)
    s.poly([(X(-54),Yy(153)),(X(-56),Yy(146)),(X(-56),Yy(130)),(X(-51),Yy(125)),(X(-44),Yy(125)),(X(-44),Yy(153))],-25*sc,25*sc,cw or DK,1.4)
    grille(s,X(-38),Yy(131),X(-16),Yy(143),24*sc);s.rod((X(-26),Yy(124),-12*sc),(X(-26),Yy(113),-12*sc),2.2*sc,K)
    cab(s,X(0),Yy(98),Yy(152),29*sc,3*sc,24.9*sc,cabc or col,8*sc)
    return X,Yy
def arms(s,foot,L1,t1,L2,t2,col,w=1.,z=-7,bend=10,hc=DK):
    """ブームとアーム。t：水平からの角度（上が正）"""
    e=pol(foot,L1,t1);q=pol(e,L2,t2);zz=4.2*w
    s.poly(beam(foot,e,11*w,17*w,9*w,bend,.42),z-zz,z+zz,col,.9);back=pol(e,-9*w,t2);s.poly(beam(back,q,9*w,13*w,7*w,-2,.25),z-zz*.8,z+zz*.8,col,.9)
    m=(foot[0]+(e[0]-foot[0])*.45,foot[1]+(e[1]-foot[1])*.45);n=((e[1]-foot[1])/L1,-(e[0]-foot[0])/L1);top=(m[0]-n[0]*(-bend-6*w)*1.0,m[1]-n[1]*(-bend-6*w))
    s.hyd((foot[0]+10*w,foot[1]+5*w),(m[0]+n[0]*(bend*.6),m[1]+n[1]*(bend*.6)),z+zz+2.2,2.6*w,hc);s.hyd(top,(back[0]+0,back[1]-2*w),z,2.5*w,hc)
    for p,r in((e,3.4),(q,2.8),(foot,3.4)):s.cyl(p[0],p[1],r*w,z-zz-1,z+zz+1.2,K,.4)
    a=pol(e,L2*.22,t2);b=pol(e,L2*.86,t2);N=(-(q[1]-e[1])/L2,(q[0]-e[0])/L2);s.hyd((a[0]-N[0]*-8*w,a[1]-N[1]*-8*w) if False else (a[0]+(q[1]-e[1])/L2*-8*w*-1,a[1]-(q[0]-e[0])/L2*8*w),(b[0]+(q[1]-e[1])/L2*7*w,b[1]-(q[0]-e[0])/L2*7*w),z,2.1*w,hc)
    return e,q
def exc(col,tool='bucket',base='track',L1=80,L2=54,t1=(56,34,20,46),t2=(-82,-42,-84,-72),t3=(40,-10,40,82),cab2=None,bend=11,w=1.,sc=1.):
    def f(a=0,ph=0):
        s=M();cx=112;dy=0
        if base=='track':track(s,cx-45,cx+45,162,187,28,12,ph,DK)
        else:
            s.rect(cx-44,160,cx+46,170,-15,15,K);dy=-3
            for x in(cx-32,cx+34):wheel(s,x,173,14,10,27,Y if col!=Y else SV,ph*2*pi/5)
            s.poly([(cx+48,160),(cx+56,168),(cx+56,184),(cx+52,184),(cx+50,168),(cx+44,164)],-24,24,col)
        X,Yy=upper(s,cx,col,dy,sc,cab2);e,q=arms(s,(cx+21,145+dy),L1,mix(*t1)(a),L2,mix(*t2)(a),col,w,bend=bend);r=mix(*t3)(a);z=-7
        if tool=='bucket':bucket(s,q,r,1.0*w,z,11*w)
        if tool=='breaker':
            d=mix(0,0,0,0,0,4)(a);s.poly(rt([(-7,-3),(7,-3),(8,30),(-8,30)],r,q),z-6,z+6,K);p=rt([(0,30+d),(0,52+d)],r,q);s.rod((*p[0],z),(*p[1],z),3.4,SV,1.2,.6);s.poly(rt([(-5,3),(5,3),(5,24),(-5,24)],r,q),z+6,z+6.8,OR,.2)
        if tool=='crusher':
            g=mix(34,34,34,30,6)(a);s.poly(rt([(-6,-3),(6,-3),(8,14),(-8,14)],r,q),z-6,z+6,K);o=rt([(0,14)],r,q)[0]
            for k in(-1,1):s.poly(rt([(k*-3,-3),(k*8,2),(k*13,18),(k*7,33),(k*2,31),(k*5,18),(k*1,6)][::k],r-k*g*.8,o),z-5-k,z+5+k,RD if k>0 else DK,.6)
        if tool=='grapple':
            g=mix(40,40,40,26,0)(a);s.poly(rt([(-5,-3),(5,-3),(6,10),(-6,10)],r,q),z-5,z+5,K);o=rt([(0,10)],r,q)[0]
            for k in(-1,1):
                for zz in((-7,0,7) if k>0 else(-3.5,3.5)):s.poly(rt([(0,-2),(k*9,2),(k*17,14),(k*13,28),(k*1,34),(k*0,31),(k*8,25),(k*11,14),(k*4,7)][::k],r-k*g,o),z+zz-1.6,z+zz+1.6,OR if col!=OR else SV,.5)
        if tool=='magnet':
            o=(q[0],q[1]+16);s.line((q[0],q[1],z),(o[0]-9,o[1],z+5),K,1);s.line((q[0],q[1],z),(o[0]+9,o[1],z+5),K,1);s.line((q[0],q[1],z),(o[0],o[1],z-6),K,1);s.poly([(o[0]-18,o[1]),(o[0]+18,o[1]),(o[0]+20,o[1]+4),(o[0]+20,o[1]+10),(o[0]-20,o[1]+10),(o[0]-20,o[1]+4)],z-17,z+17,RD,1.5);s.rect(o[0]-7,o[1]-4,o[0]+7,o[1],z-7,z+7,K)
            if a>.55:
                G=np.random.default_rng(3)
                for i in range(11):x=o[0]-17+G.random()*34;s.poly(rt([(-6,-2),(6,-2),(5,3),(-5,2)],G.random()*180,(x,o[1]+15+G.random()*7)),z-15+G.random()*24,z-8+G.random()*24,[GR,SV,'#8a5a3a',ST][i%4],.4,.4)
        if tool=='clam':
            g=mix(46,46,46,20,2)(a);s.rect(q[0]-4,q[1],q[0]+4,q[1]+12,z-4,z+4,K);o=(q[0],q[1]+12)
            for k in(-1,1):s.poly(rt([(0,-3),(k*12,2),(k*18,14),(k*14,26),(0,30),(k*2,10)][::k],-k*g,o),z-10,z+10,DK,.7)
        return s
    return f
D={};KIND={}
def reg(i,mode,snd,ja,en):
    def w(f):D[i]=f;KIND[i]=(mode,snd,ja,en);return f
    return w
reg('shovel','hold','dig','油圧ショベル','Excavator')(exc(Y))
def mini(a=0,ph=0):
    s=M();cx=104;track(s,cx-34,cx+34,166,187,26,11,ph,DK);s.poly([(cx+30,172),(cx+44,170),(cx+50,166),(cx+52,176),(cx+49,187),(cx+45,186),(cx+46,178),(cx+30,178)],-26,26,OR,.7)
    s.rect(cx-14,158,cx+14,167,-12,12,K);s.poly([(cx-34,160),(cx-38,150),(cx-36,134),(cx-28,128),(cx-6,128),(cx-2,148),(cx+22,148),(cx+22,160)],-23,23,OR,1.6);grille(s,cx-32,136,cx-14,146,23,4)
    s.poly([(cx-10,128),(cx-4,132),(cx-3,144),(cx+6,145),(cx+6,149),(cx-9,149)],-9,11,K)
    for x in(cx-26,cx+17):
        for z in(-20,20):s.rod((x,148 if x>cx else 130,z),(x-(2 if x>cx else 0),92,z),1.7,K)
    s.rect(cx-31,88,cx+20,92,-23,23,OR,1.2);s.rod((cx+13,148,4),(cx+11,136,4),1.1,K)
    e,q=arms(s,(cx+30,156),58,mix(62,38,20,50)(a),38,mix(-88,-40,-86,-72)(a),OR,.78,0,8);s.rect(cx+20,148,cx+33,162,-5,5,K);bucket(s,q,mix(40,-10,40,84)(a),.78,0,8);return s
reg('mini','hold','dig','ミニショベル','Mini excavator')(mini)
reg('wheelex','hold','dig','ホイールショベル','Wheeled excavator')(exc(WH,base='wheel',cab2=GN))
reg('breaker','shake','break','油圧ブレーカー','Hydraulic breaker')(exc(OR,'breaker',t1=(56,42,34,30),t2=(-82,-60,-72,-72),t3=(8,-4,0,0)))
reg('longreach','hold','crush','ロングリーチ解体機','Demolition machine')(exc(RD,'crusher',L1=118,L2=70,t1=(64,66,64),t2=(-62,-24,-8),t3=(0,-60,-78),bend=4,cab2=WH))
reg('crusher','hold','crush','圧砕機','Concrete crusher')(exc(BL,'crusher',t1=(56,40,40),t2=(-82,-44,-34),t3=(10,-40,-56)))
reg('grapple','hold','dig','フォークグラップル','Grapple')(exc(GN,'grapple',t1=(54,30,20,50),t2=(-80,-50,-70,-58),t3=(0,0,0,0)))
reg('magnet','hold','mag','マグネット機','Magnet handler')(exc(Y,'magnet',L1=86,L2=56,t1=(54,30,28,52),t2=(-62,-40,-44,-34),t3=(0,0),cab2=WH))
reg('clam','hold','dig','クラムシェル','Clamshell')(exc(SB,'clam',L1=78,L2=62,t1=(58,40,30,54),t2=(-90,-90,-90,-90),t3=(0,0),cab2=WH))
def wreck(a=0,ph=0):
    """鉄球クレーン：振り子のように鉄球を振る"""
    s=M();cx=92;track(s,cx-48,cx+48,163,187,31,14,ph);X,Yy=upper(s,cx,Y,0,1.05,None,K);stripes(s,cx-50,144,cx-12,151,25.4,5);F=(cx+26,146);e=pol(F,150,58);lattice(s,F,e,11,-7,4.6,RD,11)
    g=(cx-22,94)
    for z in(-12,0):s.rod((cx-30,126,z),(*g,-6),1.9,K)
    s.line((*g,-6),(e[0]-2,e[1]+5,-6),K,1.1);s.cyl(*e,5,-11,-2,K);th=mix(0,-26,34,-20,30,0)(a);L=92;q=(e[0]+4+sin(rad(th))*L,e[1]+cos(rad(th))*L);s.rod((e[0]+4,e[1]+3,-6),(q[0],q[1]-15,-6),1.1,GR);s.rod((q[0],q[1]-20,-6),(q[0],q[1]-13,-6),3.4,K);s.rod((*q,-6),(q[0]+.1,q[1],-6),17,'#5a5f68',gl=.7);return s
reg('wreck','hold','ball','鉄球クレーン','Wrecking ball')(wreck)
def minshovel(a=0,ph=0):
    s=M();cx=104;track(s,cx-54,cx+54,158,187,36,17,ph);X,Yy=upper(s,cx,OR,-6,1.34,WH,K);F=(cx+38,140);e=pol(F,54,mix(24,10,26,46)(a));t2=mix(-78,-66,-28,-6)(a);q=pol(e,46,t2);s.poly(beam(F,e,15,17,14,4),-16,2,OR);s.poly(beam(e,q,13,14,11),-15,1,OR);s.hyd((F[0]+6,F[1]+10),(e[0]-8,e[1]+5),5,3.4);r=mix(-10,-26,-50,-20)(a)+mix(0,10,20,40)(a)
    s.poly(rt([(-6,-16),(4,-20),(8,-4),(10,14),(36,20),(40,26),(4,28),(-8,18)],r,q),-32,20,DK,1);[s.poly(rt([(35,20),(48,25),(36,27)],r,q),z-2,z+2,SV,.4) for z in(-28,-14,0,14)];return s
reg('miningshovel','hold','dig','ローディングショベル','Mining shovel')(minshovel)
def backhoe(a=0,ph=0):
    s=M();s.rect(74,152,196,164,-13,13,K);wheel(s,92,166,21,12,27,WH,ph*2*pi/5,12);wheel(s,178,173,14,9,25,WH,ph*2*pi/5);s.poly([(150,150),(152,132),(196,136),(200,142),(200,154),(150,154)],-15,15,Y,1.2);grille(s,160,140,188,149,15,4);s.rect(200,140,201.5,152,-11,11,K,.3)
    s.poly([(70,150),(74,140),(110,140),(116,154),(74,156)],-27,27,Y,1);cab(s,104,92,152,44,-20,20,Y,6,K)
    t=mix(-14,8,24,34)(a);F=(158,136);e=pol(F,62,t)
    for z in(-1,1):s.poly(beam(F,e,8,10,8,5),17*z,22*z,Y,.6);s.hyd((160,150),(F[0]+(e[0]-F[0])*.6,F[1]+(e[1]-F[1])*.6+2),20*z,2)
    s.poly(rt([(-3,-10),(4,-12),(8,6),(26,10),(27,14),(0,14),(-6,4)],mix(0,-4,-26,40)(a),e),-28,28,DK,.8)
    b=(66,150);e2=pol(b,50,104);q=pol(e2,40,mix(-112,-112)(a));s.rect(60,142,76,166,-6,6,K);s.poly(beam(b,e2,9,12,8,-6),-4,4,Y);s.poly(beam(pol(e2,-8,-112),q,8,10,6),-3,3,Y);s.poly(rt([(-x,y) for x,y in BK][::-1],-30,q,.72),-8,8,DK);return s
reg('backhoe','hold','dig','バックホーローダー','Backhoe loader')(backhoe)
# ---------- ブル・ローダー ----------
def dozer(a=0,ph=0):
    s=M();track(s,70,172,150,187,31,15,ph,Y);s.poly([(78,152),(78,128),(112,126),(168,130),(174,136),(174,156),(78,156)],-16,16,Y,1.3);grille(s,134,137,164,150,16,5);s.rect(174,136,175.5,154,-12,12,K,.3);cab(s,84,92,130,34,-18,18,Y,5,K);s.rod((146,130,0),(146,112,0),2.4,K);y=mix(0,-16,2,0)(a)
    for z in(-1,1):s.poly([(110,168),(186,172+y*.8),(186,179+y*.8),(110,175)],32*z,37*z,Y,.6);s.hyd((164,134),(188,152+y),10*z,2.3)
    B=[(188,140),(194,142),(190,156),(191,170),(198,184),(192,187),(184,172),(184,154)];s.poly([(x,v+y) for x,v in B],-44,44,Y,.7);s.poly([(x+.4,v+y) for x,v in((193,176),(199.5,186),(196,188),(190,180))],-44,44,SV,.4,.4);return s
reg('dozer','hold','dig','ブルドーザー','Bulldozer')(dozer)
def scraper(a=0,ph=0):
    s=M();wheel(s,206,166,21,13,26,Y,ph*2*pi/5,12);wheel(s,70,166,21,13,26,Y,ph*2*pi/5,12);s.poly([(186,152),(188,128),(232,132),(238,140),(238,156),(186,156)],-16,16,Y,1.3);cab(s,188,96,134,28,-16,16,Y,5,K);s.poly([(140,124),(176,108),(190,112),(192,124),(178,120),(146,136)],-9,9,Y);y=mix(0,8,10,0)(a)
    s.poly([(84,126+y),(150,126+y),(154,160+y),(140,176+y),(96,174+y),(84,150)],-28,28,Y,1.2);s.poly([(146,128+y),(156,132+y),(160,160+y),(150,170+y)],-27,27,DK);s.rect(44,146,86,156,-13,13,K);s.poly([(40,142),(44,126),(70,128),(72,146)],-14,14,Y,1.2);s.rod((142,128,24),(150,152,24),2.3,DK);stripes(s,90,160+y,134,167+y,28);return s
reg('scraper','hold','dig','モータースクレーパー','Motor scraper')(scraper)
def loader(col=Y,wh=Y,trk=0,sc=1.):
    def f(a=0,ph=0):
        s=M()
        if trk:track(s,66,162,156,187,31,14,ph,col);x0=72
        else:
            wheel(s,82,165,22,14,28,wh,ph*2*pi/5,13);wheel(s,164,165,22,14,28,wh,ph*2*pi/5,13);x0=60
        s.poly([(x0,152),(x0-2,132),(x0+6,126),(104,124),(108,152)],-17,17,col,1.5);grille(s,x0+8,133,98,146,17,5);s.rect(106,146,176,158,-13,13,K);cab(s,102,86,142,36,-17,17,col,6,K);s.poly([(136,140),(152,128),(162,128),(176,150),(140,154)],-12,12,col)
        t=mix(-26,-26,10,36)(a);F=(152,132);e=pol(F,62,t)
        for z in(-1,1):s.poly(beam(F,e,11,13,10,7),9*z,15*z,col,.7);s.hyd((150,148),(F[0]+(e[0]-F[0])*.55,F[1]+(e[1]-F[1])*.55+1),12*z,2.6)
        r=mix(0,-2,-34,26)(a);s.hyd((154,126),rt([(-2,-15)],r,e)[0],0,2.4);s.poly(rt([(-6,-18),(3,-20),(10,-16),(8,2),(34,9),(36,14),(2,15),(-8,6)],r,e),-37,37,col,1);s.poly(rt([(32,8.5),(42,13),(32,15)],r,e),-37,37,SV,.3)
        if .3<a<.95 and not trk:s.poly(rt([(0,-18),(8,-22),(20,-12),(30,8),(8,2)],r,e),-34,34,'#9a7448',3)
        beacon(s,118,81);return s
    return f
reg('loader','hold','dig','ホイールローダー','Wheel loader')(loader())
reg('trackloader','hold','dig','トラックローダー','Track loader')(loader(OR,OR,1))
def skid(a=0,ph=0):
    s=M();
    for x in(92,136):wheel(s,x,170,17,12,27,WH,ph*2*pi/5,11)
    s.poly([(72,160),(70,128),(78,122),(100,122),(104,148),(156,150),(156,162)],-16,16,GN,1.4);cab(s,98,94,150,40,-15,15,GN,4,K);F=(78,118);t=mix(-22,-22,2,26)(a);e=pol(F,96,t);e=(e[0],e[1])
    for z in(-1,1):s.poly([F,(F[0]+4,F[1]-6),(F[0]+(e[0]-F[0])*.72,F[1]+(e[1]-F[1])*.55-8),(e[0]+3,e[1]-3),(e[0]-3,e[1]+5),(F[0]+(e[0]-F[0])*.68,F[1]+(e[1]-F[1])*.55+2),(F[0]+2,F[1]+6)],17*z,22*z,GN,.6);s.hyd((84,150),(F[0]+(e[0]-F[0])*.35,F[1]+(e[1]-F[1])*.32),19.5*z,2)
    r=mix(0,0,-32,34)(a);s.poly(rt([(-5,-10),(3,-12),(6,10),(28,14),(29,18),(-2,19),(-7,10)],r,e),-30,30,DK,.8);return s
reg('skid','hold','dig','スキッドステア','Skid steer')(skid)
# ---------- 運ぶ ----------
def truck(s,x,col,ph,rear=(70,),base=50,zc=24,top=104,r=14,wc=SV,front=None):
    """キャブオーバーのトラック。x：キャブの後ろ。右が前"""
    s.rect(base,158,x+34,167,-12,12,K);f=front or [x+20]
    for q in f:wheel(s,q,173,r,9,zc+1,wc,ph*2*pi/5)
    for q in rear:wheel(s,q,173,r,13,zc+1,wc,ph*2*pi/5)
    h=168-top;s.poly([(x,166),(x,top+3),(x+3,top),(x+27,top),(x+36,top+h*.42),(x+38,166)],-zc,zc,col,1.6);s.poly([(x+f[0]-x-17,168),(x+f[0]-x-15,158),(x+f[0]-x-8,154),(x+f[0]-x+8,154),(x+f[0]-x+15,158),(x+f[0]-x+17,168)],zc-9,zc+.6,K,.3)
    s.dec([(x+6,top+6),(x+25,top+6),(x+31.5,top+h*.43),(x+6,top+h*.43)],zc,GL,.85);s.poly([(x+29,top+4),(x+37.4,top+h*.42),(x+37.9,top+h*.5),(x+34,top+h*.5),(x+25,top+4)],-zc+3,zc-3,GL,.3,.95)
    s.rect(x+36,160,x+40,168,-zc,zc,DK,.8);lamp(s,x+37.5,155,zc-6,'#fff3c8');lamp(s,x+37.5,155,-zc+6,'#fff3c8');s.line((x+4.5,top+h*.46,zc+.8),(x+4.5,164,zc+.8),K,.9,.4);s.drect(x+7,top+h*.5,x+12,top+h*.53,zc,K);s.rod((x+33,top+12,zc+4),(x+34,top+21,zc+4),1.9,K);return x
def dumpt(a=0,ph=0):
    s=M();truck(s,170,BL,ph,(76,106),46);t=mix(0,16,34,46)(a);P=(54,156);bed=[(-6,0),(-10,-34),(112,-40),(116,-40),(116,-34),(110,-32),(110,0)];s.poly(rt(bed,-t,P),-25,25,BL,1)
    for i in range(6):q=rt([(4+i*18,-3),(4+i*18,-33)],-t,P);s.line((*q[0],25.8),(*q[1],25.8),'#1c4a92',1.6,.9)
    G=[(0,-34),(20,-44),(56,-50),(92,-46),(106,-39)]
    if a<.7:s.poly(rt(G+[(104,-30),(0,-28)],-t,P),-21,21,'#8a6a48',3.5)
    if a>.15:s.hyd((140,158),rt([(96,0)],-t,P)[0],0,3.4)
    if a>.45:
        g=np.random.default_rng(5)
        for i in range(int(30*a)):x=30+g.random()*24-10*a;y=186-g.random()**1.6*30*a;s.rod((x,y,(g.random()-.5)*36),(x+.1,y,(g.random()-.5)*36),3.4,['#8a6a48','#a07e58','#75583a'][i%3],gl=.05)
    return s
reg('dump','hold','dump','ダンプトラック','Dump truck')(dumpt)
def rigid(a=0,ph=0):
    s=M();wheel(s,84,160,27,22,36,Y,ph*2*pi/5,14);wheel(s,190,160,27,14,36,Y,ph*2*pi/5,14);s.rect(70,140,214,156,-16,16,K);s.poly([(160,148),(162,122),(220,122),(224,130),(224,150)],-30,30,Y,1.5);s.rect(224,128,226,148,-16,16,K,.3);cab(s,166,94,124,32,2,28,Y,5,Y);s.rect(150,121,226,123.5,-32,32,DK);t=mix(0,18,38,48)(a);P=(62,138);s.poly(rt([(-6,0),(-16,-12),(4,-42),(108,-54),(152,-56),(152,-50),(112,-44),(96,0)],-t,P),-33,33,Y,1.3)
    for i in range(5):q=rt([(8+i*20,-4),(10+i*20,-42-i*1.5)],-t,P);s.line((*q[0],33.8),(*q[1],33.8),'#a87608',2,.9)
    if a<.7:s.poly(rt([(6,-40),(30,-58),(62,-64),(96,-58),(106,-50),(98,-44)],-t,P),-27,27,'#77706a',5)
    if a>.15:s.hyd((130,142),rt([(84,0)],-t,P)[0],10,4.5)
    s.line((226,124,22),(228,150,26),Y,2);return s
reg('mining','hold','dump','重ダンプ','Mining dump truck')(rigid)
def adt(a=0,ph=0):
    s=M()
    for x in(66,104,200):wheel(s,x,168,19,13,27,OR,ph*2*pi/5,12)
    s.rect(50,148,216,159,-12,12,K);s.poly([(176,154),(178,128),(224,134),(232,144),(232,158),(176,158)],-19,19,OR,1.6);s.rect(232,146,233.5,156,-12,12,K,.3);cab(s,166,92,132,32,-18,18,OR,6,K);t=mix(0,18,38,50)(a);P=(54,146);s.poly(rt([(-4,0),(-14,-16),(-6,-36),(102,-36),(104,-30),(92,0)],-t,P),-27,27,OR,1.4)
    for i in range(4):q=rt([(10+i*22,-3),(10+i*22,-33)],-t,P);s.line((*q[0],27.8),(*q[1],27.8),'#a84c10',1.8,.9)
    if a<.7:s.poly(rt([(0,-34),(26,-44),(60,-47),(92,-40),(96,-32)],-t,P),-22,22,'#8a6a48',4)
    if a>.15:s.hyd((120,150),rt([(78,0)],-t,P)[0],8,3.4)
    return s
reg('adt','hold','dump','中折れダンプ','Articulated hauler')(adt)
def crawler(a=0,ph=0):
    s=M();track(s,62,212,160,187,30,15,ph,GN);s.rect(64,150,210,160,-22,22,K);cab(s,170,100,152,36,-22,22,GN,8,WH);s.poly([(150,152),(150,128),(170,128),(170,152)],-22,22,GN,1);t=mix(0,18,38,50)(a);P=(66,150);s.poly(rt([(-6,0),(-12,-26),(80,-28),(82,0)],-t,P),-28,28,GN,1.2);[s.line((*rt([(6+i*18,-3)],-t,P)[0],28.8),(*rt([(6+i*18,-25)],-t,P)[0],28.8),'#226a30',1.7,.9) for i in range(5)]
    if a<.7:s.poly(rt([(-6,-26),(18,-36),(50,-38),(76,-28)],-t,P),-23,23,'#8a6a48',3)
    if a>.15:s.hyd((130,152),rt([(66,0)],-t,P)[0],8,3)
    return s
reg('crawler','hold','dump','クローラーダンプ','Crawler carrier')(crawler)
def fork(a=0,ph=0):
    s=M();wheel(s,92,173,14,10,22,WH,ph*2*pi/5);wheel(s,158,171,16,12,23,WH,ph*2*pi/5);s.poly([(74,164),(72,140),(78,132),(112,132),(118,146),(166,148),(168,166),(74,168)],-19,19,Y,1.8);s.poly([(72,164),(70,142),(76,134),(88,134),(88,164)],-20,20,DK,2)
    for x,y in((92,134),(150,148)):
        for z in(-16,16):s.rod((x,y,z),(x+(4 if x<100 else -10),92,z),1.8,K)
    s.rect(92,88,146,92,-19,19,K,1);s.poly([(104,126),(109,110),(114,110),(113,130),(128,131),(128,136),(104,136)],-9,9,K);s.rod((138,148,0),(132,126,0),1.3,K);h=mix(0,14,44,66)(a)
    for z in(-11,11):s.rect(170,84,175,180,z-2.5,z+2.5,DK);s.rect(171.5,84-h*.5,174.5,170-h*.5,z*.78-1.5,z*.78+1.5,ST)
    s.rect(176,150-h,180,178-h,-16,16,K)
    for z in(-9,9):s.poly([(179,176-h),(212,179-h),(212,181-h),(177,181-h)],z-3,z+3,ST,.3)
    for i in range(3):s.rect(183,172-h,213,175.5-h,-20+i*16,-12+i*16,'#b98a50',.3,.05)
    s.rect(184,148-h,211,172-h,-18,18,'#c99a5e',.8,.05);s.drect(195,148-h,200,172-h,18,'#a87a42');return s
reg('forklift','hold','motor','フォークリフト','Forklift')(fork)
def tele(a=0,ph=0):
    s=M()
    for x in(84,176):wheel(s,x,169,18,12,26,Y,ph*2*pi/5,12)
    s.rect(64,148,198,162,-13,13,K);s.poly([(60,150),(62,138),(200,140),(206,150),(206,158),(60,158)],-17,17,RD,1.3);cab(s,112,96,148,38,5,24,RD,7,K);F=(74,128);t=mix(-4,12,28,36)(a);L=mix(0,0,30,54)(a);e=pol(F,136,t);q=pol(F,136+L,t);s.poly(beam(F,e,15,15,14),-12,0,RD);s.poly(beam(pol(F,60,t),q,10,10,9),-10.5,-1.5,WH);s.rect(62,122,84,144,-13,1,RD);s.hyd((110,148),pol(F,54,t),-6,3);s.poly([(q[0]-4,q[1]-3),(q[0]+6,q[1]-3),(q[0]+9,q[1]+12),(q[0]+9,q[1]+24),(q[0]+4,q[1]+24),(q[0]+2,q[1]+10)],-20,8,K)
    for z in(-15,3):s.rect(q[0]+8,q[1]+21,q[0]+36,q[1]+24,z-2.5,z+2.5,ST,.3)
    return s
reg('telehandler','hold','motor','テレハンドラー','Telehandler')(tele)
# ---------- クレーン・高所作業 ----------
def hook(s,p,L,z=0,col=Y,load=None):
    s.line((p[0],p[1],z-1.4),(p[0],p[1]+L,z-1.4),K,.95);s.line((p[0]+2,p[1],z+1.4),(p[0]+2,p[1]+L,z+1.4),K,.95);y=p[1]+L;s.rect(p[0]-4,y,p[0]+6,y+10,z-3,z+3,col,1);q=[(1,10),(1,14),(4,16),(3.5,20),(0,21),(-3,18)];[s.rod((p[0]+a[0],y+a[1],z),(p[0]+b[0],y+b[1],z),1.5,K) for a,b in zip(q,q[1:])]
    if load:
        y+=21;s.line((p[0],y,z),(p[0]-26,y+16,z),K,.95);s.line((p[0],y,z),(p[0]+26,y+16,z),K,.95);s.rect(p[0]-34,y+16,p[0]+34,y+18,z-6,z+6,load,.3);s.rect(p[0]-34,y+18,p[0]+34,y+25,z-1.2,z+1.2,load,.3);s.rect(p[0]-34,y+25,p[0]+34,y+27,z-6,z+6,load,.3)
def tbm(s,F,t,L,w,cols,z,n=3,ext=0.):
    """伸縮ブーム"""
    for i in range(n-1,-1,-1):
        L2=L*(1+ext*i*.42)+i*5;p=pol(F,0 if i==0 else L*.3+i*8,t);s.poly(beam(p,pol(F,L2,t),w-i*2.6,w-i*2.6,w-i*2.8),z-w*.42+i*1.,z+w*.42-i*1.,cols[i%len(cols)],.8)
    return pol(F,L*(1+ext*(n-1)*.42)+(n-1)*5,t)
def rough(a=0,ph=0):
    s=M();
    for x in(92,184):wheel(s,x,167,20,12,28,Y,ph*2*pi/5)
    s.poly([(62,162),(62,150),(214,150),(220,156),(220,164),(62,164)],-22,22,OR,1);s.rect(112,142,160,150,-16,16,K);s.poly([(84,142),(82,120),(118,118),(122,142)],-20,2,OR,1.2);s.rect(78,120,92,142,-22,22,DK,1.4);cab(s,128,100,146,38,4,26,OR,8,WH)
    if a>.1:
        for x in(68,212):
            for z in(-1,1):s.rect(x-4,154,x+4,160,22,22+10*z if z>0 else -32,WH) if 0 else s.rect(x-4,153,x+4,159,min(20*z,40*z),max(20*z,40*z),WH);s.rod((x,158,38*z),(x,182,38*z),2.4,SV);s.rect(x-7,183,x+7,186.5,38*z-7,38*z+7,K)
    F=(100,118);t=mix(3,22,46,52)(a);e=tbm(s,F,t,118,17,[OR,WH,OR],-7,3,mix(0,0,.25,.5)(a));s.hyd((126,138),pol(F,58,t),-7,4);s.poly([(e[0]-3,e[1]-6),(e[0]+8,e[1]-4),(e[0]+8,e[1]+6),(e[0]-3,e[1]+6)],-12,-2,K);hook(s,(e[0]+6,e[1]+4),mix(8,18,34,52)(a),-7);return s
reg('rough','hold','ball','ラフター','Rough terrain crane')(rough)
def allt(a=0,ph=0):
    s=M();
    for x in(54,80,170,196):wheel(s,x,173,13,10,25,SV,ph*2*pi/5)
    s.poly([(34,162),(34,150),(200,150),(206,162)],-23,23,BL,1);s.poly([(200,164),(200,122),(224,122),(234,142),(236,164)],-24,24,BL,1.8);s.dec([(204,126),(222,126),(229,142),(204,142)],24,GL,.9);s.poly([(224.5,124),(234.8,142),(235,147),(232,147),(222,124)],-20,20,GL,.3,.95);lamp(s,235,156,18,'#fff3c8');s.rect(78,142,122,150,-17,17,K);s.rect(44,122,66,146,-23,23,DK,1.4);s.poly([(62,146),(62,122),(104,124),(108,146)],-20,3,BL,1);cab(s,108,106,146,26,5,24,BL,6,WH)
    if a>.1:
        for x in(40,146):
            for z in(-1,1):s.rect(x-4,154,x+4,160,min(20*z,42*z),max(20*z,42*z),WH);s.rod((x,158,40*z),(x,182,40*z),2.4,SV);s.rect(x-7,183,x+7,186.5,40*z-7,40*z+7,K)
    F=(70,118);t=mix(2,20,44,50)(a);e=tbm(s,F,t,134,16,[WH,BL,WH,BL],-8,4,mix(0,0,.2,.34)(a));s.hyd((100,140),pol(F,62,t),-8,4);s.rect(e[0]-3,e[1]-6,e[0]+7,e[1]+6,-13,-3,K);hook(s,(e[0]+5,e[1]+4),mix(8,20,40,58)(a),-8);return s
reg('allterrain','hold','ball','オールテレーン','All terrain crane')(allt)
def lattice(s,a,b,w,z,hz,col,n=10):
    L=hypot(b[0]-a[0],b[1]-a[1]);u=((b[0]-a[0])/L,(b[1]-a[1])/L);N=(-u[1],u[0]);P=lambda t,k:(a[0]+(b[0]-a[0])*t+N[0]*k*w*min(1,t*7+.25,(1-t)*7+.25)/2,a[1]+(b[1]-a[1])*t+N[1]*k*w*min(1,t*7+.25,(1-t)*7+.25)/2)
    ts=[0,.1]+[.1+.8*i/n for i in range(1,n+1)]+[1]
    for zz in(-1,1):
        for k in(-1,1):
            for t0,t1 in zip(ts,ts[1:]):
                if t0 in(0,) or t1==1 or abs(t0-.1)<1e-6:s.rod((*P(t0,k),z+zz*hz*min(1,t0*7+.25,(1-t0)*7+.25)),(*P(t1 if t1!=ts[2] else .9,k),z+zz*hz*min(1,(t1 if t1!=ts[2] else .9)*7+.25,(1-(t1 if t1!=ts[2] else .9))*7+.25)),1.25,col)
        for i in range(1,len(ts)-2):
            k=1 if i%2 else -1;s.line((*P(ts[i],k),z+zz*hz),(*P(ts[i+1],-k),z+zz*hz),col,1.15)
def crawlc(a=0,ph=0):
    s=M();cx=98;track(s,cx-50,cx+50,162,187,33,14,ph);s.rect(cx-16,154,cx+16,163,-15,15,K);s.poly([(cx-48,154),(cx-48,124),(cx+20,126),(cx+26,154)],-22,22,RD,1.2);s.rect(cx-60,126,cx-44,154,-24,24,DK,1.5);grille(s,cx-38,133,cx-8,147,22);cab(s,cx+12,104,152,26,4,24,RD,7,WH);F=(cx+22,148);t=mix(64,62,60)(a);e=pol(F,168,t);lattice(s,F,e,12,-8,5,RD,11);g=(cx-24,92);s.rod((cx-30,126,-8),(*g,-8),2,K);s.rod((cx-10,126,-8),(*g,-8),2,K);s.line((*g,-8),(e[0]-2,e[1]+6,-8),K,1);s.cyl(*e,5,-12,-4,K);hook(s,(e[0]+4,e[1]+2),mix(92,96,40)(a),-8,Y,OR);return s
reg('crawlercrane','hold','ball','クローラークレーン','Crawler crane')(crawlc)
def tower(a=0,ph=0):
    s=M(22,10);s.rect(96,180,152,187,-26,26,GR,1);lattice(s,(124,182),(124,58),18,0,9,Y,10);s.rect(114,50,134,60,-10,10,K);cab(s,130,58,84,20,-9,9,WH,5,Y);lattice(s,(128,50),(292,46),11,0,5,Y,13);lattice(s,(120,50),(62,48),10,0,5,Y,5);s.rect(58,52,76,72,-9,9,GR,1);s.poly([(118,50),(124,20),(130,50)],-3,3,Y,.4);s.line((124,21,0),(232,46,0),K,1);s.line((124,21,0),(72,46,0),K,1);x=mix(246,246,206,170)(a);s.rect(x-6,52,x+6,56,-7,7,K);hook(s,(x-1,56),mix(66,30,24,60)(a),0,Y,RD);return s
reg('tower','hold','ball','タワークレーン','Tower crane')(tower)
def spider(a=0,ph=0):
    s=M();track(s,102,170,166,187,18,9,ph);s.poly([(100,164),(100,146),(168,148),(172,164)],-15,15,GN,1.4);s.rect(124,138,146,150,-10,10,K);k=mix(0,1,1,1)(a)
    for x0,x1 in((112,70-18*k),(160,196+18*k)):
        for z in(-1,1):Z=z*(16+34*k);s.rod((x0,152,14*z),((x0+x1)/2,128+12*(1-k),z*(16+18*k)),3.2,GN);s.rod(((x0+x1)/2,128+12*(1-k),z*(16+18*k)),(x1,182-18*(1-k),Z),2.6,GN);s.rect(x1-6,182-18*(1-k),x1+6,186-18*(1-k),Z-6,Z+6,K)
    F=(132,140);t=mix(12,40,62,64)(a);e=tbm(s,F,t,70,12,[GN,WH,GN],0,3,mix(0,0,.5,.9)(a));s.hyd((146,146),pol(F,34,t),0,2.8);hook(s,(e[0]+2,e[1]+3),mix(6,16,40,50)(a),0);return s
reg('spider','hold','ball','カニクレーン','Spider crane')(spider)
def unic(a=0,ph=0):
    s=M();truck(s,186,WH,ph,(68,98),36);s.rect(36,150,158,158,-25,25,ST);
    for z in(-1,1):s.rect(36,138,158,150,24*z,26*z,SB,.4)
    s.rect(36,138,38,150,-25,25,SB,.4);s.rect(164,140,182,158,-14,14,K);s.rod((173,142,0),(173,112,0),6.5,RD);F=(173,112);t=mix(176,150,126,118)(a);e=tbm(s,F,t,84,11,[RD,WH,RD],0,3,mix(0,0,.3,.5)(a));s.hyd((168,126),pol(F,34,t),0,2.6)
    if a>.1:
        for z in(-1,1):s.rect(168,152,176,158,min(16*z,38*z),max(16*z,38*z),RD);s.rod((172,156,36*z),(172,182,36*z),2.2,SV);s.rect(166,183,178,186.5,36*z-6,36*z+6,K)
    for i,(y,w) in enumerate(((147,14),(143.5,9),(140,5))):
        for q in range(-w//5,w//5+1):s.rod((48,y,q*4.6),(140 if a<.5 else 140,y,q*4.6),2.2,'#9aa0a6')
    hook(s,(e[0]-2,e[1]+3),mix(5,16,46,62)(a),0);return s
reg('unic','hold','ball','ユニック車','Loader crane truck')(unic)
def basket(s,p,z0,z1,w=26,col=WH,h=22,man=1):
    x,y=p;s.rect(x,y-2,x+w,y+1,z0,z1,GR,.5)
    for X in(x+1,x+w-1):
        for z in(z0+1,z1-1):s.rod((X,y,z),(X,y-h,z),1.1,col)
    for Yy in(y-h,y-h*.5):
        for z in(z0+1,z1-1):s.rod((x+1,Yy,z),(x+w-1,Yy,z),1.1,col)
        for X in(x+1,x+w-1):s.rod((X,Yy,z0+1),(X,Yy,z1-1),1.1,col)
    if man:person(s,x+w*.5,y-2,(z0+z1)/2)
def person(s,x,y,z,sc=1.,v=OR):
    for q in(-2.4,2.4):s.rod((x,y,z+q*sc),(x,y-9*sc,z+q*sc),2.1*sc,'#2c3c5c')
    s.rod((x,y-11*sc,z),(x,y-19*sc,z),4.2*sc,v,4.4*sc);s.rod((x,y-14*sc,z-4.6*sc),(x,y-15*sc,z+4.6*sc),.9*sc,LM)
    for q in(-1,1):s.rod((x,y-20*sc,z+q*5*sc),(x+6*sc,y-14*sc,z+q*5.4*sc),1.7*sc,v)
    s.rod((x,y-26*sc,z),(x+.1,y-26*sc,z),3.6*sc,'#e8b890');s.rod((x-.3,y-28.4*sc,z),(x+.2,y-28.6*sc,z),4*sc,WH);s.rod((x+1,y-27.6*sc,z),(x+4.4*sc,y-27.4*sc,z),1.2*sc,WH)
def buckett(a=0,ph=0):
    s=M();truck(s,186,WH,ph,(74,),44);s.rect(44,150,176,158,-24,24,ST);s.poly([(44,150),(44,134),(150,134),(154,150)],-24,24,WH,1);s.drect(50,139,146,145,24,GN)
    for i in range(4):s.line((60+i*24,135,24.8),(60+i*24,149,24.8),K,.9,.5)
    s.rod((74,134,0),(74,116,0),9,GR);F=(74,112);t=mix(3,24,46,52)(a);e=tbm(s,F,t,112,13,[WH,GR,WH],0,3,mix(0,0,.15,.3)(a));s.hyd((88,128),pol(F,42,t),0,3)
    if a>.1:
        for z in(-1,1):
            for x in(58,166):s.rod((x,156,26*z),(x,182,30*z),2.2,SV);s.rect(x-6,183,x+6,186.5,30*z-6,30*z+6,K)
    basket(s,(e[0]+3,e[1]+12),-13,13,24,GN,20,1);s.rect(e[0]-2,e[1]-4,e[0]+5,e[1]+12,-4,4,K);beacon(s,200,99);return s
reg('aerial','hold','motor','高所作業車','Bucket truck')(buckett)
def scissor(a=0,ph=0):
    s=M();
    for x in(112,186):wheel(s,x,177,10,7,21,GR,ph*2*pi/5)
    s.poly([(96,174),(96,158),(202,158),(202,174)],-17,17,BL,1.2);stripes(s,100,163,198,169,17,12);h=mix(4,20,48,70)(a);n=3;dh=h/n;y=156
    for i in range(n):
        y0=y-i*dh;y1=y0-dh;X0,X1=150-44*(1-.25*h/70),150+44*(1-.25*h/70)
        for z in(-1,1):s.poly(beam((X0,y0),(X1,y1),4,4,4),12*z,14.5*z,OR,.3);s.poly(beam((X1,y0),(X0,y1),4,4,4),8.5*z,11*z,OR,.3)
        s.cyl(150,(y0+y1)/2,2.2,-15,15,K)
    basket(s,(94,y-h-1),-19,19,112,BL,22,0);person(s,130,y-h-3,2);person(s,166,y-h-3,-4,1,BL if 0 else RD);return s
reg('scissor','hold','motor','シザースリフト','Scissor lift')(scissor)
def boomlift(a=0,ph=0):
    s=M();
    for x in(104,170):wheel(s,x,172,15,10,25,WH,ph*2*pi/5,10)
    s.rect(90,154,184,166,-15,15,K);s.poly([(86,154),(84,132),(150,134),(154,154)],-19,19,SB,1.4);s.rect(78,132,94,154,-20,20,DK,1.5);F=(104,128);t1=mix(6,40,64,68)(a);p=pol(F,62,t1);s.poly(beam(F,p,10,10,9),-5,5,SB);t=mix(-6,6,30,26)(a);q=pol(p,86+mix(0,0,8,26)(a),t);s.poly(beam(p,pol(p,70,t),9,9,8),-4,4,SB);s.poly(beam(pol(p,40,t),q,6,6,6),-3,3,WH);s.hyd((124,136),pol(F,34,t1),0,2.6);s.hyd(pol(F,40,t1),pol(p,22,t),0,2.1);s.rect(q[0]-2,q[1]-3,q[0]+5,q[1]+12,-3,3,K);basket(s,(q[0]+4,q[1]+13),-15,15,24,OR,20);return s
reg('boomlift','hold','motor','ブームリフト','Boom lift')(boomlift)
# ---------- 道路 ----------
def paver(a=0,ph=0):
    s=M();track(s,96,176,162,187,26,12,ph);s.poly([(92,162),(92,138),(160,136),(164,162)],-22,22,Y,1.3);grille(s,120,143,154,155,22,4);s.poly([(164,160),(160,134),(178,124),(222,124),(232,134),(226,164)],-30,30,Y,1.2);s.poly([(170,126),(180,118-4*a),(212,118-4*a),(220,127)],-26,26,'#26262a',2.5)
    for x in(98,146):
        for z in(-19,19):s.rod((x,138,z),(x,98,z),1.5,K)
    s.rect(88,94,156,98,-24,24,OR,1);s.poly([(104,134),(108,120),(112,120),(112,134),(124,134),(124,138),(104,138)],-8,8,K);person(s,116,138,0,.95);s.poly([(60,178),(62,164),(92,166),(94,182),(60,183)],-42,42,DK,1);stripes(s,62,167,92,174,42,5);s.rect(58,183,96,187,-43,43,ST,.5);s.rod((120,166,27),(90,170,30),2.4,Y);L=mix(0,12,26,40)(a);s.rect(58-L,184,62,187.5,-40,40,'#1f1f22',.5,.1)
    return s
reg('paver','hold','paver','アスファルト舗装機','Asphalt paver')(paver)
def drum(s,x,y,r,w,ph,col=SV,n=6):
    s.cyl(x,y,r,-w,w,col,1.2,.5);s.cyl(x,y,r*.74,w-1,w+.6,DK,.4);s.cyl(x,y,r*.2,w,w+2.6,Y,.5)
    for i in range(n):t=ph+2*pi*i/n;s.poly(rt([(r*.2,-1.3),(r*.74,-1.3),(r*.74,1.3),(r*.2,1.3)],degrees(t),(x,y)),w,w+1.4,GR,.3)
def macadam(a=0,ph=0):
    s=M();P=ph*2*pi/6;v=(a>.9)*.8;drum(s,186,164,23,17,P)
    for z in(-1,1):s.cyl(94,158,29,z*20,z*33,SV,1.2,.5)
    s.cyl(94,158,21,32,33.6,DK,.4);s.cyl(94,158,6,33,36,OR,.5)
    for i in range(6):t=P*.8+2*pi*i/6;s.poly(rt([(6,-1.4),(21,-1.4),(21,1.4),(6,1.4)],degrees(t),(94,158)),33,34.4,GR,.3)
    s.poly([(72,142-v),(76,120-v),(108,118-v),(114,136-v),(190,138-v),(196,146-v),(190,154-v),(150,152-v),(80,156-v)],-16,16,OR,1.5);s.poly([(162,140-v),(202,136-v),(208,160-v),(186,166-v),(182,150-v)],18,22,OR,.7);s.poly([(162,140-v),(202,136-v),(208,160-v),(186,166-v),(182,150-v)],-22,-18,OR,.7)
    for x in(80,136):
        for z in(-14,14):s.rod((x,126 if x<100 else 139,z),(x,86,z),1.6,K)
    s.rect(72,82,146,86,-20,20,OR,1);person(s,102,121,0,.95);grille(s,134,142,168,149,16,3);beacon(s,110,80);return s
reg('macadam','shake','roll','マカダムローラー','Three wheel roller')(macadam)
def tandem(a=0,ph=0):
    s=M();P=ph*2*pi/6;v=(a>.9)*.8
    for x in(88,186):drum(s,x,164,23,26,P);s.poly([(x-20,140-v),(x+20,140-v),(x+14,152),(x+5,166),(x-5,166),(x-14,152)],27,30,Y,.6)
    s.poly([(64,142-v),(68,128-v),(128,126-v),(134,142-v),(210,140-v),(214,130-v),(206,126-v),(150,128-v),(148,150-v),(124,150-v),(118,146-v)],-22,22,Y,1.4);s.rect(66,124-v,120,144-v,-24,24,Y,1.3);s.rect(152,124-v,210,142-v,-24,24,Y,1.3);grille(s,160,129,202,138,24,3)
    for x in(114,160):
        for z in(-18,18):s.rod((x,126,z),(x,84,z),1.6,K)
    s.rect(106,80,170,84,-22,22,K,1);person(s,136,128,0,.95);return s
reg('tandem','shake','roll','タンデムローラー','Tandem roller')(tandem)
def tire(a=0,ph=0):
    s=M();
    for x in(88,186):
        for z in range(4):s.cyl(x,169,18,-27+z*14,-17+z*14,TY,2.4,.12)
        s.cyl(x,169,10,24,26.2,WH,.4);s.cyl(x,169,7.2,25,26.8,DK,.3);[s.cyl(x+cos(ph*2*pi/5+2*pi*i/5)*4.6,169+sin(ph*2*pi/5+2*pi*i/5)*4.6,1.4,26,27.6,WH,.2) for i in range(5)]
    s.poly([(62,160),(64,132),(112,128),(118,146),(158,146),(164,130),(206,132),(212,160)],-25,25,SB,1.6);stripes(s,70,150,110,156,25,5);grille(s,172,138,200,150,25,4)
    for x in(112,160):
        for z in(-20,20):s.rod((x,132,z),(x,88,z),1.7,K)
    s.rect(102,84,172,88,-25,25,WH,1);person(s,134,145,0,.95);beacon(s,136,82);return s
reg('tire','shake','roll','タイヤローラー','Pneumatic roller')(tire)
def soil(a=0,ph=0):
    s=M();v=(a>.9)*.9;wheel(s,90,165,22,13,27,Y,ph*2*pi/5,13);drum(s,186,161,26,28,ph*2*pi/6);[s.poly(rt([(24.5,-3),(28.5,-2),(28.5,2),(24.5,3)],degrees(ph*2*pi/6)+i*24,(186,161)),z*14-6,z*14+6,SV,.5,.5) for i in range(15) for z in(-1.3,0,1.3)]
    s.poly([(62,152),(64,130),(70,124),(108,124),(112,152)],-17,17,Y,1.4);grille(s,70,132,98,146,17);cab(s,106,86,148,38,-19,19,Y,6,K);s.rect(140,146,166,156,-12,12,K);s.poly([(158,142-v),(212,142-v),(216,148-v),(216,164-v),(210,164-v),(208,154-v),(158,154-v)],29,34,Y,.7);s.rect(158,142-v,166,156-v,-34,34,Y,.8);s.rect(210,144-v,216,156-v,-34,34,Y,.8);return s
reg('soil','shake','roll','振動ローラー','Vibratory roller')(soil)
def hand(a=0,ph=0):
    s=M();v=(a>.9)*1.;drum(s,150,166,20,20,ph*2*pi/6);drum(s,200,166,20,20,ph*2*pi/6);s.poly([(132,148-v),(134,128-v),(214,128-v),(218,148-v)],-20,20,OR,2);s.rect(140,146-v,210,152-v,21,24,K);grille(s,150,133,196,143,20,4);s.rod((134,140-v,12),(104,146-v,12),2,K);s.rod((134,140-v,-12),(104,146-v,-12),2,K);s.rod((104,146-v,-13),(104,146-v,13),2.2,K);person(s,90,186,4,1.72);return s
reg('hand','shake','roll','ハンドガイドローラー','Walk-behind roller')(hand)
def grader(a=0,ph=0):
    s=M();
    for x in(66,102):wheel(s,x,169,18,11,25,Y,ph*2*pi/5,12)
    wheel(s,250,169,18,10,24,Y,ph*2*pi/5,12);s.poly([(48,154),(50,130),(104,128),(108,154)],-16,16,Y,1.5);grille(s,58,136,92,148,16,4);cab(s,104,88,148,34,-17,17,Y,4,K);s.poly([(134,146),(138,134),(200,118),(246,128),(262,144),(260,160),(250,160),(246,144),(200,130),(146,148)],-7,7,Y,1);s.rect(240,160,260,168,-16,16,K);y=mix(-8,0,2,0)(a);s.hyd((186,124),(186,160+y),10,2);s.hyd((186,124),(186,160+y),-10,2);s.poly([(160,158+y),(246,152),(246,157),(200,164+y),(160,164+y)],-4,4,Y);s.poly([(182,160+y),(188,162+y),(185,172+y),(190,184+y),(184,186+y),(179,174+y)],-44,44,Y,.6);s.poly([(186,180+y),(192,186+y),(186,188+y)],-44,44,SV,.3);return s
reg('grader','hold','dig','モーターグレーダー','Motor grader')(grader)
def mill(a=0,ph=0):
    s=M();y=mix(-6,0,0,0)(a)
    for x in(74,178):track(s,x-20,x+20,166,187,26,11,ph)
    s.poly([(54,158+y),(54,122+y),(150,120+y),(168,126+y),(206,128+y),(208,158+y)],-26,26,GN,1.5);s.drect(60,138+y,142,143+y,26,WH);grille(s,64,127,104,134,26,3);s.poly([(104,156+y),(148,156+y),(146,180+y),(106,180+y)],-27,27,DK,1);s.cyl(126,172+y,15,-24,28,ST,.8)
    for i in range(10):t=a*pi*1.6+2*pi*i/10;s.poly(rt([(13,-2),(18.5,0),(13,2)],degrees(t),(126,172+y)),20,29.5,SV,.3)
    for x in(66,118):
        for z in(-22,22):s.rod((x,122+y,z),(x,90+y,z),1.5,K)
    s.rect(58,86+y,126,90+y,-26,26,WH,1);person(s,92,122+y,0,.9);p=(200,136+y);q=pol(p,92,24);s.poly(beam(p,q,10,9,8),-9,9,GN);s.poly(beam((p[0]+2,p[1]-7),(q[0],q[1]-6),2,2,2),-7,7,K)
    g=np.random.default_rng(2)
    for i in range(12):t=((i+a*3)%12)/12;r=pol((p[0],p[1]-9),92*t,24);s.rod((*r,g.random()*8-4),(r[0]+.1,r[1],0),2.4,'#3a3a3e',gl=.05)
    return s
reg('mill','loop','grind','路面切削機','Cold planer')(mill)
def stab(a=0,ph=0):
    s=M();
    for x in(74,206):wheel(s,x,164,23,15,28,WH,ph*2*pi/5,13)
    s.rect(60,142,222,154,-14,14,K);s.poly([(168,148),(170,122),(226,128),(234,138),(234,152),(168,152)],-18,18,OR,1.4);grille(s,180,134,220,146,18,4);cab(s,96,86,144,38,-19,19,OR,6,K);s.poly([(60,148),(62,130),(96,130),(98,148)],-18,18,OR,1.3);y=mix(-8,2,2,2)(a);s.poly([(108,150+y),(168,150+y),(176,176+y),(100,176+y)],-32,32,OR,1.2);s.cyl(138,168+y,15,-28,33,ST,.6);[s.poly(rt([(12,-2.4),(19,0),(12,2.4)],degrees(a*pi*1.5)+i*40,(138,168+y)),30,34.5,SV,.3) for i in range(9)];return s
reg('stabilizer','loop','grind','ロードスタビライザー','Road stabilizer')(stab)
def tank(s,x0,x1,y,r,col,band=None):
    s.rod((x0+r,y,0),(x1-r,y,0),r,col,gl=.5)
    for i in range(3):x=x0+r+(x1-x0-2*r)*(i+.5)/3;s.cyl(x,y,1,0,0,col) if 0 else None
def water(a=0,ph=0):
    s=M();truck(s,186,SB,ph,(66,96),40);s.rect(44,150,178,158,-22,22,K);s.rod((66,128,-4),(160,128,-4),21.5,WH,gl=.5);s.rod((66,128,4),(160,128,4),21.5,WH,gl=.5)
    for x in(74,112,150):s.line((x,108,10),(x,128,26.6),GR,1.2,.7);s.line((x,128,26.6),(x,146,16),GR,1.2,.7)
    s.dec([(84,126),(140,126),(140,132),(84,132)],25.6,SB);s.rect(100,102,124,107,-8,8,GR);s.rod((40,160,-20),(40,160,20),2.4,K);s.rect(34,152,44,166,-16,16,K)
    if a>.05:
        for i in range(9):
            z=-26+i*6.5
            for j in range(5):
                u=j/5;q=lambda u:(38-44*u*(.4+a*.6),162-9*u+34*u*u,z*(1+u*.5));s.line(q(u),q(u+.2),'#bfe6ff',1.3,.8)
        s.rect(-2,186,36,187.4,-34,34,'#3a5a70',.3,.9)
    return s
reg('water','shake','water','散水車','Water truck')(water)
def sweep(a=0,ph=0):
    s=M();truck(s,176,WH,ph,(74,),48);s.poly([(48,156),(50,112),(56,106),(162,106),(170,116),(170,156)],-24,24,WH,1.8);s.drect(52,138,168,145,24,GN);s.drect(52,147,168,150,24,Y);grille(s,60,116,100,130,24,4);beacon(s,70,104);beacon(s,192,99);s.rod((122,158,24),(122,172,31),2,K);s.rod((122,172,31),(122,177,31),11,K,11);g=a*pi
    for i in range(18):t=g+2*pi*i/18;s.rod((122+cos(t)*9,178,31+sin(t)*9),(122+cos(t)*18,186,31+sin(t)*18),1.1,OR if i%2 else '#8a4a1a')
    s.cyl(102,176,10,-20,22,'#4a6a3a',.5);return s
reg('sweeper','loop','sweep','路面清掃車','Street sweeper')(sweep)
def sign(a=0,ph=0):
    """標識車：荷台の電光表示板が立ち上がる"""
    s=M(-32,10);truck(s,186,Y,ph,(72,),44);s.rect(40,150,178,158,-25,25,ST)
    for z in(-1,1):s.rect(40,140,178,150,24*z,26*z,Y,.4)
    s.rect(38,140,41,158,-25,25,Y,.4);[s.poly([(37.2,141+0),(37.8,141),(37.8,157),(37.2,157)],-25+i*8.4,-20.8+i*8.4,K,.1) for i in range(6)]
    for i in range(4):s.rod((64+i*13,150,16),(64+i*13,130,16),4.6,RD,1.4);s.rod((64+i*13,142,16),(64+i*13,139,16),3.9,WH,3.3)
    t=mix(4,46,90)(a);P=(148,146);s.rect(142,140,154,150,-10,10,K)
    def b(x,y):return rt([(-x,-y)],t,P)[0]
    def slab(x0,x1,y0,y1,z0,z1,col,gl=.2):s.poly([b(x0,y0),b(x1,y0),b(x1,y1),b(x0,y1)],z0,z1,col,.3,gl)
    slab(10,76,-3,3,-30,30,K);
    on=a>.95
    f=lambda u,v:(u,v)
    # 矢印（上から見て z 方向に左右）
    L='#ffb020' if a>.6 else '#7a5a20'
    for zc in(-16,2,20):
        for k in range(5):
            z=zc-8+k*3.4;h=k*4.4
            for q in(-1,1):slab(43+q*(h)-2.2,43+q*(h)+2.2,-4.6,-3,-z-1.6,-z+1.6,L,.9)
    for z in(-24,24):
        for x in(15,71):slab(x-3,x+3,-5.4,-3,z-3,z+3,RD if a<=.6 else '#ff5a3a',.9)
    beacon(s,200,99);return s
reg('sign','hold','sign','標識車','Arrow board truck')(sign)
def marker(a=0,ph=0):
    s=M();truck(s,186,WH,ph,(72,),44);s.rect(44,150,178,158,-25,25,ST)
    for z in(-1,1):s.rect(44,142,178,150,24*z,26*z,WH,.4);s.drect(50,144,172,148,26 if z>0 else -26,RD)
    for x,c in((72,Y),(100,WH),(128,Y)):s.rod((x,142,0),(x,116,0),11.5,c,gl=.4);s.rod((x,112,0),(x,106,0),4,K)
    s.rect(148,118,172,150,-16,16,GR,1);grille(s,152,124,168,140,16,4);person(s,56,150,8,.9);s.rod((116,158,25),(116,170,34),2,K);s.rect(104,166,126,178,28,42,OR,1);s.cyl(108,181,5,30,33,TY);s.cyl(122,181,5,30,33,TY);s.rod((100,172,38),(100,182,38),1.7,K);L=mix(0,30,66,96)(a)
    s.rect(98-L,185.8,100,187.4,33,43,'#ffffff',.3,.1);return s
reg('marker','hold','water','ラインマーカー車','Line marking truck')(marker)
# ---------- コンクリート・基礎 ----------
def mixer(a=0,ph=0):
    s=M();truck(s,190,WH,ph,(66,96),44,24,104,14,SV,[210]);s.rect(44,150,186,158,-15,15,K);A=np.array([66.,116.]);Bp=np.array([170.,134.]);u=(Bp-A)/np.linalg.norm(Bp-A);R=lambda t:np.interp(t,[0,.25,.55,.82,1],[11,20,27,23,13]);P=lambda t:A+(Bp-A)*t
    for i in range(12):t,t2=i/12,(i+1)/12;s.rod((*P(t),0),(*P(t2),0),R(t),WH,R(t2),.45)
    N=np.array([-u[1],u[0]])
    for k in range(2):
        for i in range(60):
            t=i/60;th=2*pi*(t*1.6-a+k/2)
            if cos(th)<-.1:continue
            r=R(t)+.2;p=P(t)+N*sin(th)*r;t2=t+1/60;th2=2*pi*(t2*1.6-a+k/2);p2=P(t2)+N*sin(th2)*(R(t2)+.2);s.line((*p,cos(th)*r+.6),(*p2,cos(th2)*(R(t2)+.2)+.6),OR if k else BL,3.4,1)
    s.poly([(50,104),(70,102),(64,118),(56,118)],-12,12,ST);s.poly([(46,120),(58,120),(44,150),(36,148)],-7,7,ST);s.poly([(54,118),(62,118),(62,152),(52,152)],-14,14,K);s.rect(168,132,182,152,-14,14,K);s.line((52,104,13),(56,156,16),ST,1.6);return s
reg('mixer','loop','mix','ミキサー車','Concrete mixer')(mixer)
def pump(a=0,ph=0):
    s=M();truck(s,186,RD,ph,(60,88),36);s.rect(36,150,178,158,-22,22,K);s.poly([(36,150),(38,138),(128,138),(130,150)],-22,22,WH,1);s.poly([(20,140),(44,140),(40,160),(26,160)],-16,16,ST,.8);F=(160,118);s.rod((160,150,0),(160,122,0),8,RD);z=0;t=[mix(178,150,118,100)(a),mix(-2,20,40,64)(a),mix(178,120,30,10)(a),mix(0,40,-60,-76)(a)];p=F;L=[104,88,76,52];cs=[RD,WH,RD,WH]
    if a>.1:
        for q in(-1,1):
            for x in(48,160):s.rod((x,154,20*q),(x-6 if x<100 else x+6,182,42*q),2.8,WH);s.rect((x-6 if x<100 else x+6)-6,183,(x-6 if x<100 else x+6)+6,186.5,42*q-6,42*q+6,K)
    for i in range(4):
        q=pol(p,L[i]*.82,t[i]);zz=(i-1.5)*6.2;w=10-i*1.6;s.poly(beam(p,q,w,w,w*.8),zz-2.8,zz+2.8,cs[i],.5);s.rod((p[0],p[1]-w*.5-1.5,zz),(q[0],q[1]-w*.5-1.5,zz),1.7,GR);s.cyl(*q,w*.45,zz-4,zz+8,K);p=q
    s.rod((*p,10),(p[0],p[1]+14+10*a,10),2.2,K);return s
reg('pump','hold','motor','コンクリートポンプ車','Concrete pump')(pump)
def drillr(col,name):
    def f(a=0,ph=0):
        s=M();cx=100;track(s,cx-46,cx+46,162,187,31,13,ph);X,Yy=upper(s,cx,col,0,1.,WH);x=cx+70;s.poly([(x-7,182),(x-7,10),(x+1,10),(x+1,182)],-16,-2,col if name=='pile' else ST,.7);s.hyd((cx+14,126),(x-7,60),-9,3);s.poly([(cx+26,148),(x-4,140),(x-4,152),(cx+26,158)],-14,-4,col)
        for i in range(14):s.line((x-6,18+i*12,-1.4),(x,24+i*12,-1.4),K,.95,.5)
        s.poly([(x-10,10),(x-4,2),(x+12,2),(x+14,10)],-15,-3,K)
        if name=='drill':
            y=mix(0,10,22,30)(a);s.rect(x+2,64+y,x+20,88+y,-17,-1,K,1);s.line((x+11,4,-9),(x+11,64+y,-9),K,1);s.rod((x+11,86+y,-9),(x+11,156+y*.9,-9),3,SV);N=64
            for i in range(N):
                t=i/N;Y0=98+y+(178-98)*t*.98;th=2*pi*(t*6-a*2)
                if Y0>185:break
                s.rod((x+11,Y0,-9),(x+11+cos(th)*10.5,Y0+1,-9+sin(th)*10.5),2.5,ST if i%4<2 else GR,2.1)
            if a>.2:
                g=np.random.default_rng(1);[s.rod((x+11+(g.random()-.5)*40,186-g.random()*9*a,-9+(g.random()-.5)*40),(x+11+(g.random()-.5)*40,186-g.random()*5*a,-9+(g.random()-.5)*36),3.2,'#8a6a48',gl=.03) for i in range(int(16*a))]
        else:
            y=mix(0,6,14,20)(a);h=mix(0,-22,-22,0,-22,0)(a);s.rod((x+11,98+y,-9),(x+11,184,-9),6.5,SV,gl=.4);s.rect(x+2,80+y,x+20,98+y,-18,0,K,1);s.rect(x+3,46+y+h,x+19,80+y+h,-17,-1,RD,1.2);s.line((x+11,4,-9),(x+11,46+y+h,-9),K,1)
        return s
    return f
reg('earthdrill','loop','grind','アースドリル','Drilling rig')(drillr(GN,'drill'))
reg('pile','shake','pile','杭打機','Pile driver')(drillr(BL,'pile'))
def shield(a=0,ph=0):
    s=M(50,10)
    for i,(x0,x1,c) in enumerate(((60,110,GR),(112,160,WH),(162,206,GR))):s.rod((x0,126,0),(x1,126,0),1,c) if 0 else None
    # 横向きの円筒：円すいを重ね、前面に回る面板
    N=34
    def ring(x0,x1,R,col,gl=.3):
        for i in range(N):
            t=2*pi*i/N;t2=2*pi*(i+1)/N;s.rod((x0,126+sin(t)*(R-9),cos(t)*(R-9)),(x1,126+sin(t)*(R-9),cos(t)*(R-9)),12,col,gl=gl)
    ring(70,112,56,SB);ring(120,160,56,WH);ring(168,196,57,SB);s.cyl(0,0,0.1,0,.1,K)
    for i in range(8):
        t=a*pi/2+2*pi*i/8
        for r0,r1,w,c in((8,52,7.5,OR),):s.rod((206,126+sin(t)*r0,cos(t)*r0),(206,126+sin(t)*r1,cos(t)*r1),w,c,5.5,.35)
        for r in(18,29,40,51):s.rod((213,126+sin(t)*r,cos(t)*r),(216,126+sin(t)*r,cos(t)*r),2.5,SV,1.2,.6)
        t+=pi/8
        for r in(24,38,50):s.rod((205,126+sin(t)*r,cos(t)*r),(206,126+sin(t)*r,cos(t)*r),8.5 if r>24 else 6,'#3a3c42')
    s.rod((207,126,0),(216,126,0),11,K,7)
    s.rect(64,180,200,187,-34,34,ST,.8);return s
reg('shield','loop','grind','シールドマシン','Tunnel boring machine')(shield)
def frames(i):
    f=D[i];n=20 if KIND[i][0]=='hold' else 8
    return [f(0,t/4) for t in range(4)]+[f((t+1)/n,0) for t in range(n)]
def fitted(i,pool=map):
    fr=frames(i);bb=[]
    for q in fr:q.fit=(.55,68,60)
    for im in pool(lambda q:q.render(),fr if len(fr)<16 else [fr[0]]+fr[4::3]+[fr[-1]]):a=im.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox();bb.append([((a[0]/2.125-10)-68)/.55,((a[1]/2.125-31)-60)/.55,((a[2]/2.125-10)-68)/.55,((a[3]/2.125-31)-60)/.55])
    b=[min(x[0] for x in bb),min(x[1] for x in bb),max(x[2] for x in bb),max(x[3] for x in bb)];Z=min(306/(b[2]-b[0]),226/(b[3]-b[1]))
    for q in fr:q.fit=(Z,150-(b[0]+b[2])/2*Z,200-b[3]*Z)
    return fr,Z
if __name__=='__main__':
    import concurrent.futures as cf
    ids=sys.argv[1:] or list(D);print(len(D));j=[]
    with cf.ThreadPoolExecutor(2) as x:
        for i in ids:
            try:fr,Z=fitted(i,x.map);j+=[fr[0],fr[8] if KIND[i][0]!='loop' else fr[6],fr[11]]
            except Exception as e:print(i,repr(e))
        r=list(x.map(lambda q:q.render(),j))
    for p in range(0,len(r),30):
        q=r[p:p+30];w=6;h=-(-len(q)//w);o=Image.new('RGB',(w*340,h*250),'#3a5a78')
        for n,z in enumerate(q):z=z.resize((340,250),Image.LANCZOS);o.paste(z,(n%w*340,n//w*250),z)
        o.save('/tmp/mc%d.png'%(p//30))
