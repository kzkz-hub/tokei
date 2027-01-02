import concurrent.futures as cf,imagequant,os,sys
from mach import *
O='/home/claude/tokei/machines/img/';ids=list(D);DONE=('shovel','mini','wheelex');a,b=int(sys.argv[1]),int(sys.argv[2])
with cf.ThreadPoolExecutor(2) as x:
    for i in [q for q in ids if KIND[q][0]=='hold'][a:b]:
        if os.path.exists(O+i+'-b.png') and os.path.exists(O+i+'-s.png') and os.path.getsize(O+i+'-b.png')>9000 and i!='spider':continue
        fr,Z=fitted(i,x.map);im=list(x.map(lambda s:s.render(),fr));S2=[Image.new('RGBA',(2720,1500)) for _ in range((len(im)+11)//12)]
        for n,q in enumerate(im):
            S2[n//12].paste(q,(n%4*680,n%12//4*500));g=q.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
            if g[0]<1 or g[1]<1 or g[2]>679 or g[3]>499:print(i,'EDGE',n,g)
        for n,sh in enumerate(S2):imagequant.quantize_pil_image(sh,dithering_level=.7,max_colors=160).save(O+i+('-b' if n else '')+'.png',optimize=True)
        m={'hold':14,'shake':8,'loop':0}[KIND[i][0]]
        if i=='wreck':m=9
        imagequant.quantize_pil_image(im[m].resize((300,220),Image.LANCZOS),dithering_level=.7,max_colors=128).save(O+i+'-s.png',optimize=True)
