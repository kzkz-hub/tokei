import concurrent.futures as cf,imagequant,os
from PIL import Image
from pets15 import *
O='/home/claude/tokei/pets/'
with cf.ThreadPoolExecutor(2) as x:
    for i in D:
        fr,c,r=frames(i);im=list(x.map(lambda s:s.render(),fr));sh=Image.new('RGBA',(544*c,400*r))
        for n,q in enumerate(im):
            sh.paste(q,(n%c*544,n//c*400));a=q.getchannel('A').getbbox();e=[]
            if a[0]<2 or a[1]<2 or a[2]>542 or a[3]>398:e.append((n,a))
            if e:print(i,'EDGE',e)
        imagequant.quantize_pil_image(sh,dithering_level=.9,max_colors=256).save(O+i+'.png',optimize=True)
        imagequant.quantize_pil_image(im[0].resize((300,220),Image.LANCZOS),dithering_level=.9,max_colors=256).save(O+i+'-s.png',optimize=True)
        print(i,len(fr),im[0].getchannel('A').getbbox(),os.path.getsize(O+i+'.png')//1024,'KB',flush=True)
