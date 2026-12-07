"""Assemble dist/PacMan-Collection-HE (and a release zip without the ROM).
usage: package.py [--with-rom out/pacman-collection-he.gba]"""
import sys, shutil, pathlib, zipfile
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "dist" / "PacMan-Collection-HE"
if D.exists(): shutil.rmtree(D)
(D / "assets").mkdir(parents=True); (D / "patch").mkdir(); (D / "game").mkdir()
shutil.copy(ROOT / "launcher" / "bin" / "PacMan-Collection-HE.exe", D)
shutil.copy(ROOT / "patch" / "pacman-collection-he.ips", D / "patch")
emu_src = ROOT / "emu" / "mGBA-0.10.5-win64"
shutil.copytree(emu_src, D / "emulator", ignore=shutil.ignore_patterns(
    "config.ini", "qt.ini", "*.sqlite3", "README_*.html"))
# default keyboard mapping + no update nag
(D / "emulator" / "config.ini").write_text(
    "[ports.qt]\nupdateAutoCheck=0\nshowLibrary=0\npauseOnFocusLost=0\n", encoding="utf-8")
shots = ["01-title", "03-menu-pacman", "07-tips", "09-pacmania-story", "06-settings", "04-pacman-characters"]
B = Image.new("RGB", (1284, 572), (0, 0, 0))
for i, s in enumerate(shots):
    im = Image.open(ROOT / "screenshots" / f"{s}.png").resize((420, 280), Image.LANCZOS)
    B.paste(im, (6 + (i % 3) * 426, 6 + (i // 3) * 286))
B.save(D / "assets" / "banner.png")
(D / "קרא אותי.txt").write_text((ROOT / "launcher" / "dist_readme.txt").read_text(encoding="utf-8"), encoding="utf-8-sig")
# release zip (no ROM)
z = ROOT / "dist" / "PacMan-Collection-HE.zip"
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for p in D.rglob("*"):
        if p.is_file(): zf.write(p, p.relative_to(D.parent))
print("zip", z, z.stat().st_size // 1024, "KB")
if "--with-rom" in sys.argv:
    shutil.copy(sys.argv[sys.argv.index("--with-rom") + 1], D / "game" / "pacman-collection-he.gba")
    print("local copy includes the patched ROM")
