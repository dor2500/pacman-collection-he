"""Extract the decompressed Pac-Mania font (resource 0x305) from your own ROM.
It is stored with a custom compression, so we let the game unpack it: boot Pac-Mania
in mGBA via tools/run.py and copy the 8 KB buffer from EWRAM.
usage: python tools/dump_mania_font.py "Pac-Man Collection (USA).gba" """
import sys, subprocess, pathlib, shutil, zlib
here = pathlib.Path(__file__).resolve().parent; root = here.parent
rom = sys.argv[1]
assert zlib.crc32(open(rom, 'rb').read()) == 0x6E5C16F4, "expected Pac-Man Collection (USA), CRC32 6E5C16F4"
tmp = root / "work" / "_fontdump"
if tmp.exists(): shutil.rmtree(tmp)
subprocess.run([sys.executable, str(here / "run.py"), rom, str(tmp), "1000:START 1150:LEFT 1300:A 1600:A 1800:A", "2000", "2000"], check=True)
e = (tmp / "ewram.bin").read_bytes()
font = e[0x2E780:0x30780]
assert zlib.crc32(font) == 0x30349799, "font dump mismatch (timing?) - try again"
(root / "data").mkdir(exist_ok=True)
(root / "data" / "mania_font.bin").write_bytes(font)
print("wrote data/mania_font.bin", hex(zlib.crc32(font)))
