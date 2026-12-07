import sys,struct
from capstone import *
d=open(sys.argv[1],'rb').read()
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
def dis(a,b):
    for i in md.disasm(d[a:b],0x08000000+a):
        extra=''
        if i.mnemonic=='ldr' and 'pc' in i.op_str:
            off=int(i.op_str.split('#')[-1].rstrip(']'),16) if '#' in i.op_str else 0
            lit=((i.address+4)&~3)+off
            extra=' ; =%x'%struct.unpack_from('<I',d,lit-0x08000000)[0]
        print('%x: %-6s %s%s'%(i.address,i.mnemonic,i.op_str,extra))
def refs(lit):
    out=[]
    for a in range(max(0,lit-0x400),lit,2):
        h=struct.unpack_from('<H',d,a)[0]
        if h>>11==0b01001 and ((a+4)&~3)+(h&0xff)*4==lit: out.append(a)
    return out
if __name__=='__main__':
    if sys.argv[2]=='refs':
        for x in sys.argv[3:]:
            for a in refs(int(x,16)): print('---',x,hex(a)); dis(a-int('30',16),a+0x30)
    else: dis(int(sys.argv[2],16),int(sys.argv[3],16))
