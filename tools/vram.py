import sys,struct
from PIL import Image
d,char,mapb,bpp=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4])
rows=int(sys.argv[5]) if len(sys.argv)>5 else 8
v=open(d+'/vram.bin','rb').read()
m=[struct.unpack_from('<H',v,mapb+2*i)[0] for i in range(32*rows)]
for r in range(rows): print('%2d '%r+' '.join('%03x'%(e&0x3ff) for e in m[r*32:r*32+30]))
ts=32 if bpp==4 else 64
img=Image.new('L',(32*8,16*8))
for t in range(512):
    o=char+t*ts
    if o+ts>len(v): break
    for y in range(8):
        for x in range(8):
            p=(v[o+y*4+x//2]>>((x&1)*4))&15 if bpp==4 else v[o+y*8+x]
            img.putpixel(((t%32)*8+x,(t//32)*8+y),min(255,p*16 if bpp==4 else p))
img.resize((1024,512),Image.NEAREST).save(d+'/tiles_%x.png'%char)
