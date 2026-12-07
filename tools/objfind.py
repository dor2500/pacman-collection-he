import sys,struct
d=sys.argv[1]; rom=open(sys.argv[2],'rb').read()
v=open(d+'/vram.bin','rb').read(); oam=open(d+'/oam.bin','rb').read()
sizes={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
for i in range(128):
    a0,a1,a2=struct.unpack_from('<HHH',oam,i*8)
    if (a0>>8)&3==2 or (a0==0 and a1==0 and a2==0): continue
    w,h=sizes[(a0>>14,a1>>14)]; t=a2&1023; bpp8=(a0>>13)&1
    n=w*h//64*(2 if bpp8 else 1)
    data=v[0x10000+t*32:0x10000+t*32+n*32]
    print(i,'x',a1&511,'y',a0&255,'%dx%d'%(w,h),'tile',hex(t),'pal',a2>>12,'rom',hex(rom.find(data)) if any(data) else '-')
