import numpy as np,struct,subprocess,sys,math
from PIL import Image
from math import sin,cos,pi,radians as rad
def C(h):
    h=h.lstrip('#');h=h if len(h)==6 else ''.join(c*2 for c in h);return [ (int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)]
def mx(a,b,t):return [x+(y-x)*t for x,y in zip(a,b)]
class Sc:
    def __init__(s,yaw=17,pitch=9,cx=150):
        s.p=[];s.t=[];s.l=[];a,b=rad(yaw),rad(pitch)
        s.G=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]]);s.G=np.array([[1,0,0],[0,cos(b),sin(b)],[0,-sin(b),cos(b)]])@s.G
        s.o=np.array([cx,176.,0]);s.M=np.eye(3);s.D=np.zeros(3);s.head=False;s.sc=1.
    def place(s,at,scale=1,roll=0,yaw=0):
        r,y=rad(roll),rad(yaw)
        s.M=np.array([[cos(y),0,-sin(y)],[0,1,0],[sin(y),0,cos(y)]])@np.array([[cos(r),-sin(r),0],[sin(r),cos(r),0],[0,0,1]])*scale;s.D=np.array(at,float);s.sc=scale
    def base(s):s.M=np.eye(3);s.D=np.zeros(3);s.sc=1.
    def P(s,a):return s.G@(s.M@np.array(a,float)+s.D-s.o)+s.o
    def V(s,a):return s.G@(s.M@np.array(a,float))
    def add(s,ty,a,ra,b,rb,c,fz,k,g,col,hair,flow,gloss,st,wid):
        st=st or(0,0,C('#000000'),0);f=s.V(flow);f=f/(np.linalg.norm(f)+1e-9)
        s.p.append([ty,*a,ra,*b,rb,*c,fz,k*s.sc,g,*col,hair,*f,gloss,st[0],st[1],*st[2],st[3],wid])
    def cone(s,a,ra,b,rb,col,hair=5,flow=(-1,.15,0),k=9,g=0,gloss=.05,fz=1,st=None,wid=1.):
        s.add(0,s.P(a),ra*s.sc,s.P(b),rb*s.sc,(0,0,0),fz,k,g,C(col),hair,flow,gloss,st,wid)
    def ball(s,a,r,col,**w):s.cone(a,r,(a[0]+.01,a[1],a[2]),r,col,**w)
    def tri(s,a,b,c,r,col,hair=2,flow=(0,-1,0),k=5,g=0,gloss=.05,st=None,wid=1.):
        s.add(1,s.P(a),r*s.sc,s.P(b),0,s.P(c),1,k,g,C(col),hair,flow,gloss,st,wid)
    def eye(s,a,r,gaze,iris='#4a2f1c',pup=.72,shut=None,rim=.42,g=3):
        gz=s.V(gaze);s.add(2,s.P(a),r*s.sc,gz,-1 if shut else pup,(0,0,0),rim,.5,g,C(shut or iris),0,(0,1,0),0,None,1)
    def paint(s,a,b,r,col,soft=2.5,noise=5,g=0):s.t.append([*s.P(a),*s.P(b),r*s.sc,soft,g,*C(col),noise])
    def line(s,a,m,b,col,w=1.4,al=.9):s.l.append([*s.P(a),*s.P(m),*s.P(b),*C(col),w,al])
    def render(s):
        d=struct.pack('4i',len(s.p),len(s.t),len(s.l),0)+np.array(s.p,'<f4').tobytes()+(np.array(s.t,'<f4').tobytes() if s.t else b'')+(np.array(s.l,'<f4').tobytes() if s.l else b'')
        o=subprocess.run(['/home/claude/petgen/fur'],input=d,capture_output=True);return Image.frombytes('RGBA',(544,400),o.stdout)
def lp(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b))

# ---------- 座る・跳ぶ四つ足 ----------
def quad(s,o,k):
    f=o.get('fat',1);t=o.get('thin',1);h=o.get('hair',6);F=o['fur'];st=o.get('st');lg=o.get('leg',F);so=o.get('sock',lg);g=0
    j=lambda a,b:lp(a,b,k)
    pel,mid,che,nec=j((124,148,0),(84,104,0)),j((152,133,0),(140,103,0)),j((184,112,0),(196,101,0)),j((201,88,0),(221,84,0))
    fl=j((-.75,.65,0),(-1,.1,0));w=dict(hair=h,flow=fl,k=14)
    S=lambda n,ph:(n,st[0],C(st[1]),ph) if st else None
    s.cone(pel,32*f-3*k,mid,31*f-3*k,F,st=S(2.2,.1),**w);s.cone(mid,31*f-3*k,che,26*f,F,st=S(2.2,.4),**w);s.cone(che,25*f,nec,18*f*o.get('neck',1),F,st=S(1.4,.2),**w)
    for z in(-1,1):
        q=dict(k=10,hair=h*.62,g=0 if z>0 else 7);fx=0 if z>0 else 1;q5=dict(k=5,hair=h*.35,g=q['g'])
        hip,kn,ho,to=j((126,152,15*z),(84,108,14*z)),j((154,160,22*z),(60+6*fx,127-3*fx,14*z)),j((128,177,20*z),(34+16*fx,146-1*fx,14*z)),j((158,180,23*z),(15+20*fx,157-0*fx,14*z))
        s.cone(hip,21*f,kn,14*f,F,flow=j((.2,1,0),(-1,.6,0)),st=S(1.3,.3),**q);s.cone(kn,13*f*t,ho,7.6*t,lg,flow=j((-.8,.7,0),(-1,.6,0)),**q);s.cone(ho,7.4*t,to,7.6*t,so,flow=j((1,.1,0),(-1,.4,0)),**q5)
        sh,el,wr,tt=j((192,122,13*z),(208,112,13*z)),j((196,148,14*z),(232-2*fx,126-7*fx,13*z)),j((199,171,14*z),(260-6*fx,124-13*fx,13*z)),j((210,180.5,14*z),(275-7*fx,129-13*fx,13*z))
        s.cone(sh,14*f,el,9*t*f**.5,F,flow=j((0,1,0),(1,.4,0)),**q);s.cone(el,8.8*t*f**.5,wr,7*t,lg,flow=j((0,1,0),(1,.1,0)),st=S(1.5,.2),**q);s.cone(wr,7*t,tt,7.4*t,so,flow=(1,.3,0),**q5)
        if o.get('sockhi'):
            s.paint(j((199,172,14*z),(262-7*fx,125-13*fx,13*z)),tt,9,so,2,3);s.paint(j((134,178,20*z),(32+16*fx,148,14*z)),to,10,so,2,3)
    if o.get('bib'):s.paint(j((214,104,6),(230,100,0)),j((206,140,8),(196,122,0)),o.get('bibr',15),o['bib'],4,7)
    if o.get('belly'):s.paint(j((150,166,0),(100,132,0)),j((190,140,0),(190,128,0)),11,o['belly'],4,6)
    # しっぽ
    for q in[o['tail']]:
        A,B,r=q['a'],q['b'],q['r'];n=len(A)
        for i in range(n-1):
            a,b=j((*A[i],q.get('z',0)),(*B[i],0)),j((*A[i+1],q.get('z',0)),(*B[i+1],0));d=tuple(y-x for x,y in zip(a,b))
            s.cone(a,r[i],b,r[i+1],q.get('col',F),hair=q.get('hair',h),flow=(d[0],d[1]+.01,.0),k=5,st=(q['st'][0],1,C(q['st'][1]),i*.5) if q.get('st') else None)
    return j((210,66,0),(237,69,0))
CTA=[(102,168),(76,178),(54,172),(44,154),(50,138)];CTB=[(66,92),(46,84),(30,68),(20,48),(26,32)]
def ears(s,kind,F,I,e,o):
    for z in(-1,1):
        w=e*(1 if z>0 else -.6)
        def R(p):
            a=rad(w*1.1);x,y=p[0]+4,p[1]+16;return(x*cos(a)-y*sin(a)-4,x*sin(a)+y*cos(a)-16,p[2]*z)
        if kind=='up':
            s.tri(R((-16,-11,16)),R((9,-20,6)),R((-6,-41,20)),2.8,F,hair=2.5,k=6);s.tri(R((-10,-16,18.8)),R((4,-21.5,12)),R((-5,-35,22)),1.6,I,hair=2,k=1.5)
        if kind=='bat':
            s.cone(R((-4,-16,16)),11,R((-7,-37,23)),7,F,hair=2,flow=(0,-1,0),k=7,fz=1.8);s.cone(R((-2,-20,21)),6.4,R((-5,-35,27)),4.2,I,hair=1.4,flow=(0,-1,0),k=1.5,fz=1.8)
        if kind=='big':
            s.tri(R((-18,-8,17)),R((7,-20,10)),R((-16,-45,33)),3.2,F,hair=2.5,k=6);s.tri(R((-13,-13,20.5)),R((3,-22,15)),R((-14,-39,34.5)),1.8,I,hair=1.6,k=1.5)
        if kind=='flop':
            s.cone(R((-7,-15,19)),7,R((-10,8,25)),9.5,F,hair=5,flow=(-.1,1,0),k=4,g=1,fz=1.7);s.cone(R((-10,8,25)),9.5,R((-6,20,24)),6,F,hair=6,flow=(0,1,0),k=4,g=1,fz=1.7)
def doghead(s,o,e,blink):
    F=o['fur'];m,r=o['mz'];h=o.get('hh',3.6);Mz=o.get('muz',F);hd=dict(hair=h,flow=(-1,.25,0),k=8)
    s.cone((-3,-1,0),23,(6,2,0),21,F,**hd);s.cone((8,9,8),12,(8,9,-8),12,Mz if o.get('cheek') else F,**hd)
    s.cone((14,7,0),r+4,(m,10,0),r,Mz,hair=h*.55,flow=(-1,.2,0),k=8)
    if o.get('flat'):
        for z in(-1,1):s.cone((22,7,5*z),8.5,(24,16,9*z),7.5,Mz,hair=h*.5,flow=(-.4,1,0),k=4)
        s.cone((18,0,-7),3,(18,0,7),3,F,hair=2,flow=(0,1,0),k=3)
    ears(s,o['ear'],o.get('earc',F),o.get('eari','#d9a79a'),e,o)
    n=m+r*.72;s.cone((n,5,-2.6),3.9,(n,5,2.6),3.9,'#15110f',hair=0,g=2,k=2,gloss=.75);s.cone((n-1,5,0),3.4,(n-1,9,0),2.2,'#15110f',hair=0,g=2,k=2,gloss=.5)
    for z in(-1,1):s.eye((o.get('ex',16),-5,z*o.get('ez',13)),o.get('er',5.4),(.72,-.02,z*.75),o.get('iris','#3b2414'),.55,shut=F if blink else None,rim=.35)
    y=16 if not o.get('flat') else 15;ml=o.get('mline','#24150e')
    for z in(-1,1):s.line((n+1,11,z*1),(m+2,y+3,z*r*.8),(m-13,y+1,z*(r+3)),ml,1.5,.85)
    if o.get('brow'):
        for z in(-1,1):s.paint((18,-14,z*9),(18.1,-14,z*9),3.2,o['brow'],1.5,2)
    if o.get('mask'):s.paint((20,6,0),(m,10,0),r+6,o['mask'],3,4)
    if o.get('blaze'):s.paint((8,-24,0),(22,-4,0),5,o['blaze'],2,3);s.paint((24,8,0),(m,12,0),r+3,o['blaze'],3,3)
    if o.get('tongue'):s.cone((m+1,18,2),4,(m+2,25,3),4.4,'#e5788a',hair=0,g=2,k=3,gloss=.3,fz=1.3)
def cathead(s,o,e,blink):
    F=o['fur'];st=o.get('st');hd=dict(hair=3.2,flow=(-1,.2,0),k=8)
    s.cone((-4,0,0),23,(5,2,0),21.5,F,st=(3,st[0]*.6,C(st[1]),.2) if st else None,**hd);s.cone((9,9,8),11.5,(9,9,-8),11.5,o.get('cheek',F),**hd)
    for z in(-1,1):s.cone((21,10,4.6*z),7.6,(20,11,7*z),6.6,o['muz'],hair=2,flow=(-1,.2,0),k=4)
    s.ball((20,17,0),5,o['muz'],hair=1.6,k=4);s.cone((16,-1,0),7,(25,4,0),4.4,o.get('bridge',F),hair=1.6,flow=(-1,-.3,0),k=5)
    ears(s,'up',o.get('earc',F),o.get('eari','#d8a39a'),e,o)
    s.cone((28.6,5,-1.6),2.3,(28.6,5,1.6),2.3,o.get('nose','#d98480'),hair=0,g=2,k=2,gloss=.35)
    for z in(-1,1):
        s.eye((14.5,-4,z*12),7.3,(.74,.0,z*.72),o['iris'],.80,shut=F if blink else None,rim=.33)
        s.line((29,8,0),(28,14,z*2.5),(23,15.5,z*8),'#3a2620',1.2,.8)
        for i in range(4):s.line((24,9+i*1.6,z*9),(28,8+i*3,z*22),(20,6+i*5,z*36),o.get('whis','#f4f4f4'),.62,.85)
    if o.get('mask'):s.paint((19,6,0),(26,9,0),14,o['mask'],7,5)
    if st:
        for d in(-7,0,7):s.paint((-6,-24,d),(9,-20,d*.9),1.7,st[1],1.2,2)
        for z in(-1,1):s.paint((4,4,z*19),(-14,1,z*23),1.6,st[1],1.2,2);s.paint((5,12,z*18),(-12,13,z*21),1.6,st[1],1.2,2)
def mkquad(body,head,fn):
    def f(k=0,nod=0,e=0,blink=False,ph=None):
        s=Sc();H=quad(s,body,k);sc=head.get('sc',1);dy=head.get('dy',0)
        s.place((H[0]+head.get('dx',0)*(1-k),H[1]+dy+nod*1.6,0),sc,roll=nod*3+5*k,yaw=32);fn(s,head,e-14*k,blink);s.base();return s
    return f
D={}
D['chihua']=mkquad(dict(fur='#d8a56a',bib='#f6e6cc',belly='#f0dcbc',sock='#f3e2c8',sockhi=1,fat=.80,thin=.78,hair=3.6,neck=.9,tail=dict(a=[(103,160),(80,152),(66,132),(68,112)],b=[(62,92),(42,80),(30,62),(30,44)],r=[7,5.5,5,3.5])),
  dict(fur='#d8a56a',muz='#f1dfc2',mz=(27,8),ear='big',earc='#c08a52',eari='#e6b5a4',er=6.6,ex=15,ez=13.5,brow='#f3e2c8',sc=1.02,dy=4),doghead)
D['golden']=mkquad(dict(fur='#d9a650',bib='#efd092',belly='#efd092',fat=1.06,thin=1.08,hair=9,neck=1.15,tail=dict(a=[(100,170),(74,180),(48,178),(24,168)],b=[(62,92),(40,88),(20,76),(4,56)],r=[11,12,11,6],hair=13,col='#dfb164')),
  dict(fur='#d9a650',muz='#e6bd74',mz=(35,10.5),ear='flop',earc='#c08a3a',er=5.6,hh=5,sc=1.08,dy=-2,tongue=1),doghead)
D['french']=mkquad(dict(fur='#4b4a50',bib='#eeeae4',bibr=17,fat=1.08,thin=1.1,hair=2.6,neck=1.35,tail=dict(a=[(96,160),(88,154)],b=[(58,92),(50,86)],r=[8,5])),
  dict(fur='#4b4a50',muz='#55535a',mz=(20,12),flat=1,ear='bat',earc='#454449',eari='#c08e8c',er=6.4,ex=17.5,ez=12.5,sc=1.12,dy=6,hh=2,blaze='#eeeae4',mline='#17120f'),doghead)
D['kuro']=mkquad(dict(fur='#3b3a3e',hair=5,thin=.95,tail=dict(a=CTA,b=CTB,r=[8,7.5,7,7,5.5])),dict(fur='#3b3a3e',muz='#474649',nose='#3b3238',earc='#343337',eari='#6a4e52',iris='#f0c22e',whis='#c9c9d2'),cathead)
D['kiji']=mkquad(dict(fur='#a28460',hair=5.5,thin=.95,st=(.85,'#4f3b28'),bib='#d9c3a0',belly='#cdb591',tail=dict(a=CTA,b=CTB,r=[8,7.5,7,7,5.5],st=(1.6,'#4a3624'))),dict(fur='#a28460',muz='#e6d6bb',cheek='#bfa37d',st=(.8,'#4f3b28'),earc='#8b6d4c',iris='#a7c04a',nose='#b8685c'),cathead)
D['siam']=mkquad(dict(fur='#ecdcc0',leg='#8d6f58',sock='#4d3930',hair=3.6,thin=.86,fat=.92,tail=dict(a=CTA,b=CTB,r=[6.5,6,5.5,5.5,4.5],col='#4f3a30',hair=3.5)),dict(fur='#e3cfb0',muz='#54402f',bridge='#5b4536',mask='#4d3930',nose='#33241e',earc='#43312a',eari='#7c5d52',iris='#4aa3f2',whis='#fff'),cathead)

# ---------- 立って歩く ----------
def gait(ph,g,a):
    if ph is None:return 0,0
    s=ph+g*pi;return sin(s)*a,-max(0,cos(s))*a*.6
def walker(s,o,ph):
    F=o['fur'];h=o['hair'];w=dict(hair=h,flow=(-1,.25,0),k=15);A,B,Cc=o['body'];lg=o.get('leg',F);so=o.get('sock',lg);bob=0 if ph is None else -abs(sin(ph))*1.2
    y=lambda p:(p[0],p[1]+bob,0)
    s.cone(y(A),A[2],y(B),B[2],F,**w);s.cone(y(B),B[2],y(Cc),Cc[2],F,**w)
    if o.get('nk'):n=o['nk'];s.cone(y(Cc),Cc[2]*.9,y(n),n[2],o.get('nkc',F),**w)
    r=o['lr'];zz=o['z'];G=o.get('gy',180)
    for z in(-1,1):
        for X,hd,g in((o['lx'][0],1,(z>0)),(o['lx'][1],0,(z<0))):
            dx,dy=gait(ph,int(g),o['a']);top=(X,o['ly']+bob,zz*z)
            kn=(X+dx*.45+(5 if hd else -2),(o['ly']+G)/2+3+dy*.6,(zz+2)*z);an=(X+dx-(3 if hd else 0),G-6+dy,(zz+2)*z);to=(X+dx+o.get('toe',9),G+dy+.5,(zz+2)*z)
            gg=0 if z>0 else 7
            s.cone(top,r*1.9 if hd else r*1.6,kn,r*1.15,F,hair=h*.6,flow=(-.2,1,0),k=10,g=gg);s.cone(kn,r*1.12,an,r,lg,hair=h*.4,flow=(0,1,0),k=6,g=gg);s.cone(an,r,to,r*1.02,so,hair=h*.25 if not o.get('hoof') else 0,flow=(1,.2,0),k=4 if not o.get('hoof') else 1.5,g=gg)
    return bob
def corgi(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc();F='#d98d3e';b=walker(s,dict(fur=F,leg='#e8b071',sock='#f8efe0',hair=6.5,body=((76,134,29),(136,136,28),(194,130,29)),nk=(208,104,20),lr=8.6,lx=(78,196),ly=152,z=14,a=12),ph)
    s.paint((214,112+b,8),(206,152,8),17,'#faf3e6',4,7);s.paint((90,164+b,0),(190,162+b,0),10,'#faf3e6',4,6);s.paint((50,142+b,6),(56,158+b,8),13,'#faf3e6',4,7)
    s.cone((52,122+b,0),10,(42,114+b,0),7,F,hair=8,flow=(-1,-.3,0),k=8)
    s.place((218,78+b+nod*1.6,0),1.02,nod*3,32);doghead(s,dict(fur=F,muz='#f3dfc0',mz=(32,8.2),ear='bat',earc='#c97c30',eari='#e9bfa6',er=5.4,blaze='#faf3e6',cheek=0,hh=4.5),e,blink);s.base();return s
def ferret(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc();F='#d9c39a';K='#4a372b';b=walker(s,dict(fur=F,leg=K,sock=K,hair=7,body=((78,146,23),(134,128,24),(188,140,20)),nk=(212,122,14),lr=6,lx=(80,190),ly=156,z=11,a=12,toe=8),ph)
    for a,c,r1,r2 in(((58,150),(34,160),9,8),((34,160),(6,164),8,4)):s.cone((a[0],a[1]+b,0),r1,(c[0],c[1]+b*.5,0),r2,K,hair=10,flow=(-1,.1,0),k=8)
    s.paint((78,122+b,0),(170,104+b,0),10,'#a5835a',9,7)
    s.place((222,108+b+nod*1.6,0),.78,nod*3,30);h=dict(hair=3.6,flow=(-1,.2,0),k=8);s.cone((-4,0,0),21,(6,3,0),19,'#eadfc8',**h);s.cone((12,6,0),13,(31,10,0),6.4,'#f6eedd',**h)
    for z in(-1,1):
        s.ball((-8,-17,15*z),7.5,'#cbb28a',hair=2.5,k=4,flow=(0,-1,0));s.eye((15,-3,11*z),4.6,(.7,0,.75*z),'#20130c',.4,shut='#5a4434' if blink else None);s.paint((15,-3,11*z),(2,-2,18*z),6.6,'#4a372b',3,3)
        for i in range(3):s.line((28,10+i*2,z*5),(30,10+i*3,z*18),(22,8+i*6,z*32),'#fff',.6,.8)
        s.line((36,13,0),(31,18,z*3),(20,18,z*9),'#4a2e26',1.3,.8)
    s.cone((36.5,8,-1.6),2.9,(36.5,8,1.6),2.9,'#d98a88',hair=0,g=2,k=2,gloss=.45);s.base();return s
def guinea(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc();W='#f3ece0';b=0 if ph is None else -abs(sin(ph))*1.5;w=dict(hair=9,flow=(-1,.35,0),k=16)
    s.cone((94,142+b,0),38,(150,138+b,0),39,W,**w);s.cone((150,138+b,0),39,(196,140+b,0),30,W,**w)
    s.paint((84,120+b,10),(92,140+b,30),25,'#a65f2c',3,9);s.paint((66,150+b,0),(74,164+b,10),16,'#2b2523',3,8);s.paint((158,104+b,10),(166,120+b,34),18,'#2b2523',3,9)
    for z in(-1,1):
        for X,g in((100,z>0),(188,z<0)):
            dx,dy=gait(ph,int(g),9);s.cone((X+dx*.5,168+b,17*z),9,(X+dx+11,181+dy,19*z),5.4,'#dca99a',hair=1.2,flow=(1,.2,0),k=6)
    s.place((214,128+b+nod*1.6,0),1.0,nod*3,30);h=dict(hair=5,flow=(-1,.2,0),k=10);s.cone((-10,0,0),28,(10,3,0),23,W,**h);s.cone((10,4,0),21,(24,8,0),14,W,**h)
    s.paint((-6,-8,20),(8,-8,20),15,'#a65f2c',3,6);s.paint((-6,-8,-20),(8,-8,-20),15,'#2b2523',3,6)
    for z in(-1,1):
        s.cone((-14,-19,17*z),7,(-20,-8,29*z),8,'#b98775',hair=1.2,flow=(-.3,1,0),k=4,fz=1.6,g=1);s.eye((14,-6,18*z),6.4,(.6,0,.8*z),'#160e0a',.3,shut='#8a5530' if blink else None)
        s.line((37,8,0),(35,16,3*z),(28,17,9*z),'#5a372c',1.4,.8)
        for i in range(3):s.line((33,9+i*2,z*8),(34,10+i*3,z*22),(26,9+i*6,z*36),'#fff',.6,.75)
    s.cone((37,3,-3),3,(37,3,3),3,'#dc9a8e',hair=0,g=2,k=2,gloss=.3);s.base();return s
def sheep(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc();W='#f2ebdc';K='#3a322f';b=walker(s,dict(fur=W,leg=K,sock='#1c1715',hair=3,body=((92,120,32),(136,116,36),(180,118,32)),lr=6.2,lx=(94,180),ly=140,z=15,a=12,toe=6,hoof=1),ph)
    rng=np.random.default_rng(4)
    for i in range(150):
        t,a=rng.random(),rng.random()*2*pi;x=62+t*146;R=(37-abs(x-136)*.10)*(1-max(0,(abs(x-136)-56)/40)**2);y=118+sin(a)*R;z=cos(a)*R
        if z<-22:continue
        s.ball((x,y+b,z),8.5+3*rng.random(),W,hair=3.2,flow=(rng.random()-.5,rng.random()-.3,rng.random()-.5),k=2.4,wid=.9)
    s.cone((62,120+b,0),9,(54,136+b,0),7,W,hair=4,flow=(0,1,0),k=4)
    s.place((222,92+b+nod*1.6,0),1.0,nod*3+8,34);h=dict(hair=1.6,flow=(1,.3,0),k=8);s.cone((-2,0,0),17,(24,16,0),10.5,K,**h);s.cone((24,14,0),10.5,(30,18,0),9,'#4a413d',**h)
    for i in range(16):
        a=i*2.4;r=3+i*.95;s.ball((-9+cos(a)*r*.8,-14+abs(sin(i))*3-4*(1-i/16),sin(a)*r),7.5,W,hair=3,flow=(0,-1,0),k=2.4)
    for z in(-1,1):
        s.cone((-6,-4,15*z),5.5,(-14,2+e*.3,36*z),5,K,hair=1.6,flow=(-.2,.2,z),k=5,fz=1.3);s.eye((11,-1,13.5*z),4.8,(.65,0,.78*z),'#d9a640',.80,shut='#2c2523' if blink else None)
        s.line((38,18,0),(34,24,3*z),(26,24,9*z),'#120d0b',1.4,.8);s.ball((38.2,13.5,3*z),1.5,'#120d0b',hair=0,g=2,k=1)
    s.base();return s
def duck(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc();W='#f6f3ea';Y='#ef9a26';b=0 if ph is None else -abs(sin(ph))*2;w=dict(hair=6,flow=(-1,.12,0),k=14,wid=1.5)
    s.cone((108,132+b,0),25,(150,136+b,0),35,W,**w);s.cone((150,136+b,0),35,(186,128+b,0),27,W,**w);s.cone((108,130+b,0),22,(66,110+b,0),7,W,**w)
    s.cone((190,122+b,0),19,(206,88+b,0),12.5,W,hair=4,flow=(-.3,1,0),k=12,wid=1.4)
    for z in(-1,1):
        for i in range(7):s.cone((158-i*5,120+i*4.2+b,(34+min(i,3)*1.2)*z),8,(92-i*1.5,116+i*4.6+b,(28+i*.6)*z),3.4,W,hair=0,g=4,k=1.2,fz=1.9,gloss=.02)
        if z>0:
            for i in range(7):y0,x1,y1=120+i*4.2+b,92-i*1.5,116+i*4.6+b;s.line((150-i*5,y0+5,42),(124-i*3,y0+6,40),(x1-1,y1+3.4,34),'#a9a18d',1.2,.7)
        dx,dy=gait(ph,int(z>0),13);X=148+4*z;s.cone((X+dx*.4,164+b,11*z),5.5,(X+dx,178+dy,12*z),3.6,Y,hair=0,g=5,k=3,gloss=.15)
        for q in(-9,0,9):s.cone((X+dx-3,180+dy,12*z),3,(X+dx+17-abs(q)*.4,182+dy,12*z+q),2.4,Y,hair=0,g=5,k=8,gloss=.15)
    s.place((210,74+b+nod*1.6,0),1.02,nod*3,30);s.cone((-4,0,0),18.5,(5,1,0),17,W,hair=3,flow=(-1,.2,0),k=8,wid=1.3)
    s.cone((17,3,-4),6.5,(17,3,4),6.5,Y,hair=0,g=2,k=6,gloss=.25);s.cone((20,4,0),7,(43,8,-4),4,Y,hair=0,g=2,k=6,gloss=.25);s.cone((20,4,0),7,(43,8,4),4,Y,hair=0,g=2,k=6,gloss=.25)
    for z in(-1,1):s.eye((8,-5,14.5*z),4.2,(.5,0,.86*z),'#1a120c',.3,shut='#d8d2c0' if blink else None);s.line((46,9.5,z*5),(34,12.5,z*10),(20,9,z*11.5),'#8a4a0c',1.2,.8);s.ball((27,-1,3*z),1.1,'#7a420c',hair=0,g=2,k=.5)
    s.base();return s
def penguin(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc(yaw=30,pitch=7);K='#2c3140';W='#f7f5ee';Y='#e98a2a';sw=0 if ph is None else sin(ph)*5;b=0 if ph is None else -abs(sin(ph))*2
    w=dict(hair=3.4,flow=(0,1,0),k=14,wid=1.3);X=150;t=lambda x,y,z:(X+x+sw*(180-y)/100*.6,y+b,z+sw*(180-y)/100*.5)
    s.cone(t(0,142,0),40,t(3,108,0),32,K,**w);s.cone(t(3,108,0),32,t(6,84,0),23,K,**w);s.cone(t(-14,166,0),16,t(-40,180,0),4,K,**w)
    s.paint(t(38,152,2),t(34,106,2),30,W,3,3)
    for z in(-1,1):
        fl=(0 if ph is None else sin(ph)*6*z);s.cone(t(0,100,33*z),9,t(-4,128,46*z+fl),8.5,K,hair=2,flow=(0,1,0),k=7,g=4,fz=1.6,wid=1.2);s.cone(t(-4,128,46*z+fl),8.5,t(-8,152,50*z+fl),4,K,hair=2,flow=(0,1,0),k=7,g=4,fz=1.6)
        dx,dy=gait(ph,int(z>0),9)
        for q in(-8,0,8):s.cone((X+dx+6,180+dy,17*z),6,(X+dx+26-abs(q)*.4,182+dy,17*z+q),3.4,Y,hair=0,g=5,k=6,gloss=.15)
    H=t(8,64,0);s.place((H[0],H[1]+nod*1.6,H[2]),1.12,nod*3,14);s.cone((-3,-1,0),25,(5,1,0),23,K,hair=2.6,flow=(-1,.3,0),k=8,wid=1.2)
    for z in(-1,1):s.paint((17,2,11*z),(12,10,17*z),11.5,W,2.5,2);s.eye((19.5,-3,13*z),4.6,(.74,0,.7*z),'#140d0a',.3,shut='#c9c6ba' if blink else None);s.paint((14,14,20*z),(14.1,14,20*z),5,'#f2b63c',5,3)
    s.cone((26,3,0),6.4,(44,8,0),2.2,Y,hair=0,g=2,k=4,gloss=.3);s.line((47,8.5,1),(36,9,5),(27,8,7),'#7a3c08',1.1,.8);s.base();return s
D.update(corgi=corgi,ferret=ferret,guinea=guinea,sheep=sheep,duck=duck,penguin=penguin)

# ---------- かえる ----------
def frog(k=0,nod=0,e=0,blink=False,ph=None):
    s=Sc();G='#5da843';Y='#dfe7a6';j=lambda a,b:lp(a,b,k);w=dict(hair=0,k=16,gloss=.22)
    s.cone(j((104,156,0),(94,112,0)),24-3*k,j((150,132,0),(146,100,0)),34-5*k,G,**w);s.cone(j((150,132,0),(146,100,0)),34-5*k,j((192,112,0),(204,88,0)),29-2*k,G,**w)
    s.paint(j((120,184,0),(96,142,0)),j((214,158,0),(214,124,0)),23,Y,5,3)
    for a,b2,r in((((112,128,14),(100,86,12)),((172,96,20),(178,66,18)),3.4),):
        for z in(-1,1):s.paint(j((a[0][0],a[0][1],16*z),(a[1][0],a[1][1],14*z)),j((b2[0][0],b2[0][1],20*z),(b2[1][0],b2[1][1],18*z)),r,'#3a7a2a',2,3)
    for p in((130,112,24),(150,118,32),(120,134,24),(150,98,8),(136,130,33)):s.paint(j(p,(p[0]-6,p[1]-30,p[2]-3)),j(p,(p[0]-6,p[1]-30,p[2]-3)),4.6,'#3a7a2a',2,3)
    for z in(-1,1):
        l=[j((108,156,20*z),(94,114,18*z)),j((152,144,40*z),(60,132,20*z)),j((112,174,38*z),(40,122+8*(z>0),18*z)),j((150,181,42*z),(24+10*(z<0),148+4*(z>0),18*z))];R=[17,13,8,5]
        for i in range(3):s.cone(l[i],R[i],l[i+1],R[i+1],G if i<2 else '#6db34f',hair=0,k=8,gloss=.22,g=0 if k>.5 else 4)
        for q in(-1,0,1):a=l[3];s.cone(a,3.6,j((a[0]+13-abs(q)*2,a[1]+1,a[2]+q*7),(a[0]-12,a[1]+4+q*5,a[2]+q*3)),3,'#8cc365',hair=0,k=3,gloss=.2,g=0 if k>.5 else 4)
        l=[j((186,138,22*z),(206,110,17*z)),j((194,160,30*z),(230,120-6*(z<0),20*z)),j((198,179,30*z),(256,122-14*(z<0),20*z))]
        s.cone(l[0],11,l[1],7.5,G,hair=0,k=8,gloss=.22);s.cone(l[1],7.5,l[2],5.5,'#6db34f',hair=0,k=6,gloss=.22)
        for q in(-1,0,1):a=l[2];s.cone(a,3.6,(a[0]+11,a[1]+2+q*3*k,a[2]+q*7),3,'#8cc365',hair=0,k=3,gloss=.2)
    H=j((208,102,0),(230,78,0));s.place((H[0],H[1]+nod*1.6,0),1.02,nod*3-4*k,28);s.cone((-8,2,-13),24,(-8,2,13),24,G,hair=0,k=10,gloss=.22);s.cone((8,6,-9),20,(8,6,9),20,G,hair=0,k=10,gloss=.22)
    s.paint((2,29,0),(26,27,0),14,Y,3,2)
    for z in(-1,1):
        s.ball((2,-18,19*z),12.5,G,hair=0,k=8,gloss=.22);s.eye((6,-20,22*z),9.6,(.62,-.08,.78*z),'#e6b32e',.74,shut='#4f9238' if blink else None,rim=.25);s.line((29,12,0),(24,20,14*z),(-4,13,33*z),'#22481a',1.9,.85);s.ball((27.5,0,4*z),1.2,'#2c5a20',hair=0,g=2,k=.5)
    s.base();return s
D['frog']=frog

# ---------- 鳥 ----------
def feathers(s,z,fl,o):
    """たたんだ翼（fl=None）または羽ばたき（fl 0:上 〜 1:下）"""
    c1,c2,c3=o['wing'];n=9
    if fl is None:
        for i in range(n):
            t=i/(n-1);a=(194-t*18,104+t*26,(25+4*sin(t*3))*z);b=(136-t*4+(0 if i%2 else 4),150+t*14,(19-t*3)*z)
            s.cone(a,7.5,b,4,c2 if t<.55 else c3,hair=0,g=4,k=1.0,fz=2.1,gloss=.04)
            if z>0:
                e=o.get('edge','#14301f');s.line((a[0]-6,a[1]+6,a[2]+5),((a[0]+b[0])/2+1,(a[1]+b[1])/2+6,(a[2]+b[2])/2+5),(b[0],b[1]+3.6,b[2]+4),e,1.3,.8);s.line((a[0]-12,a[1]+3,a[2]+6),((a[0]+b[0])/2,(a[1]+b[1])/2+1,(a[2]+b[2])/2+6),(b[0]+5,b[1],b[2]+5),o.get('shaft','#8fd08a'),.95,.4)
        for r in range(3):
            for i in range(6):t=i/5;x=196-r*12-t*13;y=101+r*13+t*22;s.cone((x,y,(27+2*r)*z),7,(x-15,y+13,(27+r)*z),5,c1,hair=2,flow=(-.8,.7,0),g=4,k=1.5,fz=1.9,wid=1.3)
    else:
        ang=rad(-118+165*fl);bx,by=182,98
        for i in range(12):
            t=i/11;sp=ang+rad(-46*(t-.15))*(1 if fl<.5 else -.6)+rad(18);L=88-34*t;x0=bx-t*20;y0=by+t*4;zz=(18+26*(1-abs(2*fl-1)))*z
            s.cone((x0,y0,18*z),6,(x0+cos(sp)*L*-abs(cos(ang))*.35-t*10-L*.28,y0+sin(ang)*L*(1-.12*t),zz),5.2,c2 if i>5 else c3,hair=0,g=4,k=.8,fz=1.8,gloss=.04)
            p=s.p[-1];s.l.append([p[1]-3,p[2],p[3]+6,(p[1]+p[5])/2-3.2,(p[2]+p[6])/2,(p[3]+p[7])/2+6,p[5]-3.4,p[6],p[7]+6,*C(o.get('edge','#14301f')),1.3,.8])
        for i in range(8):
            t=i/7;x0=bx-t*19;s.cone((x0,by+t*4,20*z),8,(x0-12-t*6,by+sin(ang)*40*(1-.1*t),(20+12*(1-abs(2*fl-1)))*z),6,c1,hair=2,flow=(-.3,sin(ang),0),g=4,k=2,fz=1.6,wid=1.3)
def bird(o):
    def f(k=0,nod=0,e=0,blink=False,ph=None,fl=None):
        s=Sc();B=o['body'];fy=fl is not None;r=o.get('fat',1);w=dict(hair=4.2,k=13,wid=1.4)
        if not fy:
            s.cone((160,140,0),24*r,(178,122,0),28*r,B,flow=(-.7,.8,0),st=o.get('bars'),**w);s.cone((178,122,0),28*r,(194,94,0),19*r,B,flow=(-.6,.9,0),st=o.get('bars'),**w);H=(204,72,0);T=[(150,150),(o.get('tl',112),182)]
        else:
            s.cone((132,120,0),21*r,(162,110,0),28*r,B,flow=(-1,.2,0),st=o.get('bars'),**w);s.cone((162,110,0),28*r,(200,94,0),19*r,B,flow=(-1,.3,0),st=o.get('bars'),**w);H=(222,80,0);T=[(126,122),(o.get('tl',112)-36,136)]
        for i in range(5):
            z=(i-2)*4.2;s.cone((*T[0],z*.6),7,(T[1][0]+abs(i-2)*4,T[1][1]-abs(i-2)*2,z),4.4,o['tail'][i%2],hair=0,g=5,k=.8,fz=1.4,gloss=.04)
        s.paint((T[0][0]+2,T[0][1]-14,0),(T[0][0]+10,T[0][1]-6,0),12,o.get('rump',B),4,4)
        if o.get('front'):
            if fy:s.paint((150,142,4),(208,112,8),15,o['front'],6,5)
            else:s.paint((206,104,6),(186,152,10),17,o['front'],6,5)
        for z in(-1,1):
            feathers(s,z,fl,o);L=o['leg']
            if fy:s.cone((148,134,9*z),4,(132,144,9*z),3,L,hair=0,g=6,k=2);[s.cone((132,144,9*z),2.8,(122,146+q*5,9*z+q*3),2.2,L,hair=0,g=6,k=2) for q in(-1,0,1)]
            else:
                s.cone((172,160,11*z),o.get('thigh',6),(174,177,11*z),3.4,L,hair=0 if not o.get('fluff') else 2,flow=(0,1,0),g=6,k=3)
                for q in(-1,0,1):s.cone((174,180,11*z),3.2,(187-abs(q)*2,182.5,11*z+q*6),2.6,L,hair=0,g=6,k=2.5)
                s.cone((174,180,11*z),3,(164,182,11*z),2.4,L,hair=0,g=6,k=2)
        s.place((H[0],H[1]+nod*1.6,0),o.get('hs',1),nod*3,o.get('hy',28));o['head'](s,blink);s.base();return s
    return f
def lovehead(s,blink):
    P_='#f2774e';G='#4fae52'
    s.cone((-4,-1,0),22,(4,2,0),21,P_,hair=2.8,flow=(-1,.25,0),k=8,wid=1.3);s.paint((-20,-14,0),(-26,10,0),14,G,5,5)
    for z in(-1,1):s.ball((10,-5,16.5*z),6,'#f7f4ec',hair=0,g=1,k=1);s.eye((11.5,-5,18*z),4.5,(.5,0,.86*z),'#1c100a',.3,shut='#f7f4ec' if blink else None)
    s.cone((18,1,0),8.6,(27,8,0),5,'#d8b98a',hair=0,g=2,k=6,gloss=.3);s.cone((27,8,0),4.9,(26,16,0),1.7,'#cfae7c',hair=0,g=2,k=4,gloss=.3);s.cone((18,11,0),5.4,(21,15.5,0),3,'#c4a06c',hair=0,g=2,k=1.5,gloss=.2)
def owlhead(s,blink):
    B='#8f6b46';L='#ecdcc0'
    s.cone((-4,0,-5),25,(-4,0,5),25,B,hair=3.6,flow=(-1,.2,0),k=9,wid=1.3,st=(.2,.75,C('#5b4029'),9));s.cone((4,2,-8),20,(4,2,8),20,B,hair=3,flow=(-1,.1,0),k=8,wid=1.2)
    for z in(-1,1):
        for i in range(10):
            a=i*pi/5;s.cone((22,-1,10.5*z),3,(17-abs(sin(a))*1,-1+sin(a)*13,z*10.5+cos(a)*12.5),4.2,L,hair=2.6,flow=(-.2,sin(a),cos(a)),k=5,fz=1,wid=1.1)
        s.eye((23.5,-2,10.8*z),7.6,(.95,0,.30*z),'#f3a51e',.76,shut='#b58f63' if blink else None,rim=.2)
        s.cone((-2,-21,13*z),6.5,(-8,-37,21*z),2.6,'#6d4d31',hair=4,flow=(-.3,-1,.3*z),k=5,wid=1.2)
    s.cone((28,2,0),4,(31,13,0),1.8,'#3a332c',hair=0,g=2,k=3,gloss=.35)
D['love']=bird(dict(body='#5cbb4e',wing=('#4aa846','#3c8f42','#2f6f48'),tail=('#3f9a52','#e0653c'),rump='#3f8fd0',front='#8ed06a',leg='#a7a09a',tl=124,fat=.98,head=lovehead,hs=1.04))
D['owl']=bird(dict(body='#a07b52',bars=(.17,.85,C('#573d27'),9),front='#dcc49e',wing=('#7d5b3a','#5f4329','#8a6947'),tail=('#6b4c30','#8a6947'),leg='#cdb48c',tl=126,edge='#2e1f13',shaft='#c9a477',fat=1.22,thigh=9,fluff=1,head=owlhead,hs=1.12,hy=48))
WALKS=('corgi','ferret','guinea','sheep','duck','penguin');BIRDS=('love','owl')
def frames(i):
    f=D[i];L=[(0,0,0,False),(0,0,0,True),(0,1,0,False),(0,-1,0,False)]
    if i in BIRDS:return [f(*a) for a in L]+[f(1,fl=t/4) for t in range(5)],3,3
    L+=[(0,0,11,False),(0,0,-11,False)]
    if i in WALKS:return [f(*a) for a in L]+[f(0,ph=t/10*2*pi) for t in range(10)],4,4
    return [f(*a) for a in L]+[f(t/6) for t in range(1,7)],4,3
if __name__=='__main__':
    import concurrent.futures as cf
    ids=sys.argv[1:] or list(D);j=[]
    for i in ids:
        f=D[i];j+=[(i,f())]+[(i,f(1,fl=0.) if i in BIRDS else f(0,ph=1.2) if i in WALKS else f(1))]
    with cf.ThreadPoolExecutor(2) as x:r=list(x.map(lambda q:q[1].render(),j))
    w=4;h=-(-len(r)//w);o=Image.new('RGB',(w*490,h*360),'#1d3c66')
    for n,q in enumerate(r):q=q.resize((490,360));o.paste(q,(n%w*490,n//w*360),q)
    o.save('/tmp/try.png')
