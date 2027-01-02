import concurrent.futures as cf,imagequant,os,sys
from PIL import Image
from bugs import *
O='/home/claude/tokei/insects/img/';tot=0
with cf.ThreadPoolExecutor(2) as x:
    for i in(sys.argv[1:] or D):
        fr,c,r,Z=fitted(i,x.map);im=list(x.map(lambda s:s.render(),fr));sh=Image.new('RGBA',(544*c,400*r));e=[]
        for n,q in enumerate(im):
            sh.paste(q,(n%c*544,n//c*400));a=q.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
            if a[0]<2 or a[1]<2 or a[2]>542 or a[3]>398:e.append((n,a))
        imagequant.quantize_pil_image(sh,dithering_level=.9,max_colors=192).save(O+i+'.png',optimize=True)
        imagequant.quantize_pil_image(im[0].resize((300,220),Image.LANCZOS),dithering_level=.9,max_colors=128).save(O+i+'-s.png',optimize=True)
        k=os.path.getsize(O+i+'.png')//1024;tot+=k
        if e:print(i,'EDGE',e,flush=True)
print('total KB',tot,len(os.listdir(O)))
