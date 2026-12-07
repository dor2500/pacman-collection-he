"""Capture README screenshots from a ROM with the scripted mGBA harness.
usage: gallery.py rom outdir [prefix]"""
import sys, subprocess, pathlib, shutil
from PIL import Image
rom, outdir = sys.argv[1], pathlib.Path(sys.argv[2]); prefix = sys.argv[3] if len(sys.argv) > 3 else ''
outdir.mkdir(parents=True, exist_ok=True)
here = pathlib.Path(__file__).parent
RUNS = [
    ("", {1100: "01-title"}),
    ("1000:START 1150:RIGHT 1300:A 1700:START 1800:DOWN 1850:A 2000:B 2100:DOWN 2160:A",
     {1150: "02-menu-arrangement", 1290: "03-menu-pacman", 1600: "04-pacman-characters",
      1760: "05-pause", 1950: "06-settings", 2250: "07-tips"}),
    ("1000:START 1150:LEFT 1300:A 1600:A 1800:A",
     {1290: "08-menu-pacmania", 1950: "09-pacmania-story", 2300: "10-pacmania-game"}),
    ("1000:START 1150:LEFT 1300:A 1700:START 1800:DOWN 1850:DOWN 1900:A 2100:RIGHT",
     {2050: "11-pacmania-tips", 2250: "11b-pacmania-tips2"}),
    ("1000:START 1150:LEFT 1300:LEFT 1450:A 1850:START 1950:DOWN 2000:DOWN 2050:A 2250:RIGHT",
     {1440: "12-menu-pacattack", 2200: "13-pacattack-tips", 2400: "14-pacattack-tips2"}),
]
tmp = outdir / "_tmp"
for sched, shots in RUNS:
    if tmp.exists(): shutil.rmtree(tmp)
    frames = sorted(shots)
    subprocess.run([sys.executable, str(here / "run.py"), rom, str(tmp), sched or "5:R", ",".join(map(str, frames)), str(frames[-1])], check=True)
    for f, name in shots.items():
        p = tmp / f"f{f}.png"
        if p.exists():
            Image.open(p).convert("RGB").resize((960, 640), Image.NEAREST).save(outdir / f"{prefix}{name}.png")
shutil.rmtree(tmp, ignore_errors=True)
print(sorted(x.name for x in outdir.iterdir()))
