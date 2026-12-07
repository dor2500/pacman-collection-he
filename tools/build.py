# -*- coding: utf-8 -*-
"""Build the Hebrew Pac-Man Collection ROM.

usage: python tools/build.py original.gba out.gba
Needs data/mania_font.bin (the decompressed Pac-Mania font, see README)."""
import sys, struct, pathlib, collections
from bidi.algorithm import get_display

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import glyphs, translations as T, graphics

ROOT = pathlib.Path(__file__).resolve().parent.parent
GBA = 0x08000000
LET = glyphs.LETTERS

src, dst = sys.argv[1], sys.argv[2]
rom = bytearray(open(src, "rb").read())
assert rom[0xa0:0xac] == b"PACMANCOLLE\0", "not Pac-Man Collection (USA)"
ORIG_SIZE = len(rom)
rom += b"\xff" * (0x80000)          # new free space: 0x400000-0x47ffff
free = ORIG_SIZE

def alloc(data, align=4):
    global free
    free = (free + align - 1) & ~(align - 1)
    a = free
    rom[a:a + len(data)] = data
    free += len(data)
    assert free <= len(rom)
    return a

def u32(a): return struct.unpack_from("<I", rom, a)[0]
def w32(a, v): struct.pack_into("<I", rom, a, v)

# ---------- encodings ----------
ENC_LOWER = {ch: 0x60 + i for i, ch in enumerate(LET)}            # shell + arcade
MANIA_SLOTS = list(range(0x42, 0x58)) + [0x58, 0x59, 0x5A, 0x5C, 0x5E]
ENC_MANIA = {ch: MANIA_SLOTS[i] for i, ch in enumerate(LET)}

def visual(s):
    """Logical Hebrew -> left-to-right visual order (keeps %d / numbers LTR)."""
    has = "%d" in s
    if has:
        assert "7" not in s
        s = s.replace("%d", "7")
    v = get_display(s)
    return v.replace("7", "%d") if has else v

def encode(v, enc):
    out = bytearray()
    for k, ch in enumerate(v):
        if ch == "d" and k and v[k - 1] == "%": out.append(ord(ch)); continue
        if ch in enc: out.append(enc[ch])
        elif ch == "״": out.append(ord('"'))
        else:
            assert ord(ch) < 0x7f, (ch, v)
            if enc is ENC_MANIA and ch.isalpha() and ch.isupper() and ch != "A":
                raise ValueError("Latin letter %r collides with Hebrew in Pac-Mania font" % ch)
            if ch.isalpha() and ch.islower():
                raise ValueError("lower-case Latin is reserved for Hebrew: %r" % v)
            out.append(ord(ch))
    return bytes(out)

def ptrs_to(off):
    target = GBA + off
    return [i for i in range(0, ORIG_SIZE - 3, 4) if u32(i) == target]

_ptr_index = collections.defaultdict(list)
for i in range(0, ORIG_SIZE - 3, 4):
    v = u32(i)
    if GBA <= v < GBA + ORIG_SIZE: _ptr_index[v - GBA].append(i)

def relocate(off, data):
    ps = _ptr_index[off]
    assert ps, "no pointers to %x" % off
    new = alloc(data + b"\0")
    for p in ps: w32(p, GBA + new)
    return new

def inplace(off, data):
    old = rom.index(b"\0", off) - off
    assert len(data) <= old, (hex(off), len(data), old)
    rom[off:off + old] = data + b" " * (old - len(data))

report = []

# ---------- 1. shell font (0x55618, ASCII tiles from 0x20) ----------
SHELL_FONT = 0x55618
for i, ch in enumerate(LET):
    tile = (0x60 + i) - 0x20
    rom[SHELL_FONT + tile * 32: SHELL_FONT + tile * 32 + 32] = glyphs.tile4(glyphs.bitmap(ch), 0xF)

for off, he in T.SHELL.items():
    relocate(off, encode(visual(he), ENC_LOWER))
    report.append(("shell", hex(off), he))

def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w) if cur else w
    if cur: lines.append(cur)
    return lines

TIP_W = 29
empty = alloc(b"\0")
for arr, he in T.TIPS.items():
    n = 0
    while u32(arr + 4 * n): n += 1
    lines = wrap(he, TIP_W)
    assert len(lines) <= n, ("tip too long", hex(arr), len(lines), n, lines)
    for k in range(n):
        if k < len(lines):
            v = visual(lines[k]).rjust(TIP_W)
            w32(arr + 4 * k, GBA + alloc(encode(v, ENC_LOWER) + b"\0"))
        else:
            w32(arr + 4 * k, GBA + empty)
    report.append(("tip", hex(arr), he))

# ---------- 2. arcade Pac-Man font: relocate + 27 Hebrew tiles ----------
OLD_FONT, NTILES = 0x92E60, 0x56
font = bytearray(rom[OLD_FONT:OLD_FONT + NTILES * 32])
for ch in LET:
    m, sh = glyphs.bold(glyphs.bitmap(ch))
    font += glyphs.tile4(m, 2, 2, sh)
newfont = alloc(bytes(font))
for lit in (0x26A0, 0x289C, 0x94F4):
    assert u32(lit) == GBA + OLD_FONT; w32(lit, GBA + newfont)
words = len(font) // 4
for lit in (0x26A8, 0x94FC):
    assert u32(lit) == 0x840002B0; w32(lit, 0x84000000 | words)
assert rom[0x2834:0x2836] == b"\xac\x22" and words % 4 == 0 and words // 4 < 256
rom[0x2834] = words // 4                          # movs r2,#n ; lsls r2,#2
TABLE = 0x4B118                                    # ASCII -> tile (u16)
for i, ch in enumerate(LET):
    struct.pack_into("<H", rom, TABLE + 2 * (0x60 + i), NTILES + i)

inplace(0x4BDB8, encode(visual(T.PACMAN[0x4BDB8]), ENC_LOWER))
inplace(0x4BE00, encode(visual(T.PACMAN[0x4BE00]), ENC_LOWER))
inplace(0x4BFA8, encode(visual(T.PACMAN[0x4BFA8]).center(20), ENC_LOWER))
for a_char, a_nick, he_char, he_nick in T.PACMAN_ROSTER:
    f1 = ("+" + visual(he_nick) + '"').ljust(10, "-")
    f2 = ("-" + visual(he_char)).rjust(7, "-")
    inplace(a_char, encode(f1, ENC_LOWER))
    relocate(a_nick, encode(f2, ENC_LOWER))
report.append(("pacman", "roster", ""))

# ---------- 3. Pac-Mania: raw font resource + strings ----------
mfont = bytearray(open(ROOT / "data" / "mania_font.bin", "rb").read())
import zlib
assert len(mfont) == 0x2000 and zlib.crc32(mfont) == 0x30349799, "run tools/dump_mania_font.py first"
def colours(t):
    c = collections.Counter()
    for b in mfont[t * 32:t * 32 + 32]: c[b & 15] += 1; c[b >> 4] += 1
    c.pop(0, None); cs = [k for k, _ in c.most_common()]
    return cs[0], (cs[1] if len(cs) > 1 else cs[0])
for base_off in (0x00,):                          # normal font only; bold = HUD (kept English)
    main, shadow = colours(0x41 + base_off)
    for i, ch in enumerate(LET):
        t = MANIA_SLOTS[i] + base_off
        bm = glyphs.bitmap(ch)
        if base_off:
            m, sh = glyphs.bold(bm); data = glyphs.tile4(m, main, shadow, sh)
        else:
            data = glyphs.tile4(bm, main)
        mfont[t * 32:t * 32 + 32] = data
newm = alloc(bytes(mfont))
ARCH_BASE, ENTRY = 0x0809D230, 0x1FC500
assert rom[ENTRY:ENTRY + 8] == bytes.fromhex("0000000a00200000")
rom[ENTRY] |= 0x08                                # raw: use data in place
w32(ENTRY + 8, GBA + newm - ARCH_BASE)

for off, he in T.MANIA_STORY.items():
    colour = rom[off]
    v = visual(he)
    v = v.center(30) if off in T.MANIA_CENTER else v.rjust(30)
    data = bytes([colour]) + encode(v, ENC_MANIA) + b"#"
    assert len(data) == 32, (hex(off), len(data))
    rom[off:off + 32] = data
# T.MANIA_MSG is drawn with the bold HUD font, which has no free slots: kept English.

# ---------- 4. graphics (menus / title) ----------
graphics.apply(rom, alloc)

# ---------- finish ----------
end = (free + 0xFFFF) & ~0xFFFF
rom = rom[:end]
# header checksum
chk = 0
for b in rom[0xA0:0xBD]: chk = (chk - b) & 0xFF
rom[0xBD] = (chk - 0x19) & 0xFF
open(dst, "wb").write(rom)
print("wrote", dst, hex(len(rom)), "used", hex(free - ORIG_SIZE), "bytes of new space;", len(report), "text groups")
