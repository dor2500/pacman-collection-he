"""Decode/encode shell sprite labels: a strip of 16px-high pieces (32x16 or 8x16/16x16) in 1D tile order."""
import struct
def piece_widths(total_w):
    ws=[]
    while total_w>=32: ws.append(32); total_w-=32
    if total_w: ws.append(total_w)
    return ws
def decode(rom, off, w, h=16, bpp=4):
    img=[[0]*w for _ in range(h)]; o=off; x0=0
    for pw in piece_widths(w):
        tw=pw//8
        for ty in range(h//8):
            for tx in range(tw):
                for y in range(8):
                    for x in range(8):
                        img[ty*8+y][x0+tx*8+x]=(rom[o+y*4+x//2]>>((x&1)*4))&15 if bpp==4 else rom[o+y*8+x]
                o+=32 if bpp==4 else 64
        x0+=pw
    return img
def encode(img, bpp=4):
    h=len(img); w=len(img[0]); out=bytearray(); x0=0
    for pw in piece_widths(w):
        for ty in range(h//8):
            for tx in range(pw//8):
                for y in range(8):
                    if bpp==8:
                        out+=bytes(img[ty*8+y][x0+tx*8+x] for x in range(8)); continue
                    row=bytearray(4)
                    for x in range(8):
                        row[x//2]|=(img[ty*8+y][x0+tx*8+x]&15)<<((x&1)*4)
                    out+=row
        x0+=pw
    return bytes(out)
def palette(rom, off):
    return [(((c&31)<<3),((c>>5)&31)<<3,((c>>10)&31)<<3) for c in struct.unpack_from('<16H',rom,off)]
