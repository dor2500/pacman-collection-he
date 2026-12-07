"""Scripted mGBA harness (Windows): boots a ROM, presses keys on given frames, saves
screenshots and RAM/VRAM dumps. Drives mGBA's Scripting window through UI Automation.

Run a ROM in mGBA with a scripted key schedule and screenshots.
usage: run.py rom outdir "frame:KEYS ..." shotframes(comma)  max_frames
KEYS like A,START,UP (pressed for 6 frames)"""
import sys, subprocess, os, time, pathlib
rom, outdir, sched, shots, maxf = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
load = save = None
for a in sys.argv[6:]:
    if a.startswith('load='): load = pathlib.Path(a[5:]).resolve().as_posix()
    if a.startswith('save='): save = pathlib.Path(a[5:]).resolve().as_posix()
outdir = pathlib.Path(outdir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
done = outdir / "done.txt"
if done.exists(): done.unlink()
keymap = dict(A=0,B=1,SELECT=2,START=3,RIGHT=4,LEFT=5,UP=6,DOWN=7,R=8,L=9)
ev = []
for tok in sched.split():
    f, k = tok.split(":"); m = 0
    for kk in k.split(","): m |= 1 << keymap[kk]
    ev.append((int(f), m))
started = outdir / "started.txt"
if started.exists(): started.unlink()
lua = [f"local hs=io.open('{started.as_posix()}','w') hs:write('1') hs:close()",
       "local ev = {" + ",".join("{%d,%d}" % e for e in ev) + "}",
       "local shots = {" + ",".join(f"[{s}]=true" for s in shots.split(",") if s) + "}",
       ("emu:loadStateFile('%s')" % load) if load else "emu:reset()",
       "local f = 0",
       "callbacks:add('frame', function()",
       "  f = f + 1",
       "  local keys = 0",
       "  for _,e in ipairs(ev) do if f >= e[1] and f < e[1]+6 then keys = keys | e[2] end end",
       "  emu:setKeys(keys)",
       f"  if shots[f] then emu:screenshot('{outdir.as_posix()}/f' .. f .. '.png') end",
       (f"  if f == {maxf} then emu:saveStateFile('{save}') end") if save else "",
       f"  if f == {maxf} then for _,r in ipairs({{{{'vram',0x06000000,0x18000}},{{'pal',0x05000000,0x400}},{{'oam',0x07000000,0x400}},{{'io',0x04000000,0x60}},{{'ewram',0x02000000,0x40000}},{{'iwram',0x03000000,0x8000}}}}) do local h=io.open('{outdir.as_posix()}/'..r[1]..'.bin','wb') h:write(emu:readRange(r[2],r[3])) h:close() end end",
       f"  if f == {maxf} then local h = io.open('{done.as_posix()}', 'w') h:write('ok') h:close() end",
       "end)"]
script = outdir / "run.lua"; script.write_text("\n".join(lua))
exe = pathlib.Path(__file__).resolve().parent.parent / "emu/mGBA-0.10.5-win64/mGBA.exe"
qt = exe.parent / "qt.ini"   # the harness opens the scripting window with this shortcut
if "scripting=Ctrl+Shift+F12" not in (qt.read_text() if qt.exists() else ""):
    with open(qt, "a") as fh: fh.write("
[shortcutKey]
scripting=Ctrl+Shift+F12
")
p = subprocess.Popen([str(exe), str(pathlib.Path(rom).resolve())])
from pywinauto import Application, Desktop, keyboard
time.sleep(3)
D = Desktop(backend="uia")
def mine(): return [x for x in D.windows() if x.element_info.process_id == p.pid]
app = Application(backend="uia").connect(process=p.pid)
main = app.top_window()
sw = None
for attempt in range(6):
    try:
        main.set_focus(); time.sleep(0.4)
        keyboard.send_keys('^+{F12}'); time.sleep(1.5)
        c = [x for x in mine() if x.window_text() == 'Scripting']
        if c: sw = c[0]; break
    except Exception as e: print('retry', e)
    time.sleep(1)
for attempt in range(5):
    for e in sw.descendants(control_type="Edit"):
        try: e.set_edit_text("dofile('%s')" % script.as_posix())
        except Exception: pass
    [b for b in sw.descendants(control_type="Button") if b.window_text() == 'Run'][0].invoke()
    t1 = time.time()
    while not started.exists() and time.time() - t1 < 5: time.sleep(0.2)
    if started.exists(): break
    print('script not started, retrying')
try: sw.minimize(); main.minimize()
except Exception: pass
t0 = time.time()
while not done.exists() and time.time() - t0 < 180: time.sleep(0.5)
time.sleep(0.5); p.kill(); subprocess.run(['taskkill','/F','/IM','mGBA.exe'],capture_output=True)
print("done" if done.exists() else "timeout", sorted(os.listdir(outdir)))
