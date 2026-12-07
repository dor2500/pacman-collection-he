import sys,struct
from PIL import Image
rom=open(sys.argv[1],'rb').read(); pal=open(sys.argv[2],'rb').read()
start,end=int(sys.argv[3],16),int(sys.argv[4],16); bank=int(sys.argv[5]); out=sys.argv[6]
cols=[(0,0,0)]+[(((c&31)<<3),((c>>5)&31)<<3,((c>>10)&31)<<3) for c in struct.unpack_from('<15H',pal,0x200+bank*32+2)]
nblk=(end-start)//256  # 32x16 blocks
per=8
img=Image.new('RGB',(per*34,((nblk+per-1)//per)*18),(40,0,40))
for b in range(nblk):
    bx,by=(b%per)*34,(b//per)*18
    for t in range(8):
        o=start+b*256+t*32
        tx,ty=(t%4)*8,(t//4)*8
        for y in range(8):
            for x in range(8):
                p=(rom[o+y*4+x//2]>>((x&1)*4))&15
                if p: img.putpixel((bx+tx+x,by+ty+y),cols[p])
img=img.resize((img.width*2,img.height*2),Image.NEAREST); img.save(out); print(nblk)
