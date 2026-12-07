<div dir="rtl">

<p align="center"><img src="screenshots/icon.png" width="96"></p>

# פקמן קולקשן – בעברית 🇮🇱

תרגום מעריצים מלא לעברית של **Pac-Man Collection** ל-Game Boy Advance, עם משגר (EXE) שמריץ את המשחק במסך מלא ברזולוציית 4K עם פילטרים להגדלת התמונה.

<p align="center"><img src="screenshots/banner.png" width="900"></p>

## מה תורגם

| | |
|---|---|
| ✅ **תפריטים משותפים** | המשך / הגדרות / טיפים / תפריט ראשי / יציאה, חלון "בטוח?" |
| ✅ **הגדרות** | חיים, בונוס, רמת קושי, סוף משחק – וכל הערכים (קל, רגיל, קשה מאוד…) |
| ✅ **כל הטיפים** | 25 טיפים לארבעת המשחקים, מנוסחים מחדש בעברית |
| ✅ **כותרות גרפיות** | "לחצו START", "שחק", "מסך מלא", "גלילה", "הגדרות", "טיפים" – צוירו מחדש באותו סגנון |
| ✅ **פקמן (ארקייד)** | מסך הדמויות: דמות / כינוי, צל – "בלינקי", מהיר – "פינקי"… |
| ✅ **פקמניה** | כל מסכי הסיפור בין העולמות וסיום המשחק |
| ⬜ לא תורגם | לוגואים, ה-HUD בתוך המשחקים (1UP / HIGH), מסכי הבחירה המצוירים של Pac-Attack ורשימת הדמויות ב-Arrangement |

## לפני ואחרי

<p align="center">
<img src="screenshots/compare/01-title.png" width="900"><br>
<img src="screenshots/compare/03-menu-pacman.png" width="900"><br>
<img src="screenshots/compare/07-tips.png" width="900"><br>
<img src="screenshots/compare/06-settings.png" width="900"><br>
<img src="screenshots/compare/09-pacmania-story.png" width="900"><br>
<img src="screenshots/compare/04-pacman-characters.png" width="900">
</p>

## תמונה ב-4K

המשגר מפעיל את mGBA במסך מלא עם פילטר **xBR** שמחליק את הפיקסלים לרזולוציה של המסך (עד 4K), או במראה פיקסלים מקורי, מסך GBA, LCD או טלוויזיה ישנה.

<p align="center"><img src="screenshots/xbr-upscale.png" width="900"></p>

## המשגר

<p align="center"><img src="screenshots/launcher.png" width="500"></p>

* בפעם הראשונה בוחרים את קובץ ה-ROM המקורי – המשגר בודק שהוא הגרסה הנכונה (CRC32 `6E5C16F4`) ומחיל עליו את התרגום.
* מסך מלא 4K או חלון, 7 פילטרים, החלקת תנועה. ההגדרות נשמרות.
* מקשים: חצים = תזוזה · X = A · Z = B · Enter = Start · Tab = הרצה מהירה · Shift+F1..F9 = שמירת מצב · F1..F9 = טעינה · Ctrl+F = מסך מלא. אפשר גם לשחק עם שלט.

## התקנה

1. מורידים את `PacMan-Collection-HE.zip` מדף ה-[Releases](../../releases) ומחלצים.
2. מפעילים את `PacMan-Collection-HE.exe`.
3. לוחצים **"בחירת קובץ ROM מקורי"** ובוחרים את `Pac-Man Collection (USA).gba` שבבעלותכם.
4. לוחצים **שחק**.

רוצים רק את הפאץ'? `patch/pacman-collection-he.ips` – מחילים עם כל כלי IPS (למשל Floating IPS) על `Pac-Man Collection (USA).gba` ומריצים בכל אמולטור.

## גלריה

<p align="center">
<img src="screenshots/01-title.png" width="290"> <img src="screenshots/03-menu-pacman.png" width="290"> <img src="screenshots/08-menu-pacmania.png" width="290"><br>
<img src="screenshots/05-pause.png" width="290"> <img src="screenshots/06-settings.png" width="290"> <img src="screenshots/07-tips.png" width="290"><br>
<img src="screenshots/09-pacmania-story.png" width="290"> <img src="screenshots/11-pacmania-tips.png" width="290"> <img src="screenshots/11b-pacmania-tips2.png" width="290"><br>
<img src="screenshots/04-pacman-characters.png" width="290"> <img src="screenshots/13-pacattack-pause.png" width="290"> <img src="screenshots/10-pacmania-game.png" width="290">
</p>

</div>

---

## English

A complete Hebrew fan translation of **Pac-Man Collection (USA)** for the Game Boy Advance, plus a Windows launcher that runs it full-screen at up to 4K with xBR upscaling.

### How it works (technical notes)

| Part | Technique |
|---|---|
| Shell menus, settings, tips | Font at ROM `0x55618` (ASCII tiles from `0x20`). The 27 Hebrew letters (incl. finals) replace the unused lower-case slots `0x60–0x7A` with hand-drawn 8×8 glyphs. Every string is rewritten in visual (RTL) order with `python-bidi`, moved to new space appended after `0x400000` and all its pointers repointed. Tips are pointer arrays and get re-wrapped to 29 columns, right-aligned. |
| Arcade Pac-Man | Font at `0x92E60` is relocated with 27 extra bold Hebrew tiles; the three loaders (two DMA words + one `movs r2,#n`) are enlarged and the ASCII→tile table at `0x4B118` maps `0x60–0x7A` to the new tiles. |
| Pac-Mania | Its resource archive (base `0x0809D230`) stores the font (resource `0x305`) with a custom compression. Bit 3 of an entry's flags makes the loader use the data in place, so the entry at `0x1FC500` now points to an uncompressed copy with Hebrew in the `B–Z` slots (`A` stays Latin). Story lines keep their fixed 32-byte format (colour code + 30 columns + `#`). |
| Graphic labels | PLAY / SCROLL / FULL SCREEN / TIPS / SETTINGS (4bpp) and PRESS START (8bpp) are raw sprite tiles; they are re-rendered from a Hebrew TTF, anti-aliased onto each label's own colour ramp. |
| Testing | `tools/run.py` drives the real mGBA through its Lua scripting window (UI Automation): scripted key presses, screenshots and VRAM/RAM dumps. All screenshots here were produced that way. |

### Build from source

Requirements: Windows, Python 3.10+ (`pip install -r requirements.txt`), 7-Zip, and your own `Pac-Man Collection (USA).gba` (CRC32 `6E5C16F4`).

```powershell
.\build.ps1 -Rom "C:\path\Pac-Man Collection (USA).gba"
```

This downloads mGBA, extracts the Pac-Mania font from your ROM (`tools/dump_mania_font.py`), builds `out/pacman-collection-he.gba`, writes `patch/pacman-collection-he.ips`, compiles the launcher with the C# compiler that ships with Windows, and assembles `dist/`.

Translations live in [`tools/translations.py`](tools/translations.py); glyphs in [`tools/glyphs.py`](tools/glyphs.py).

### Legal

No ROM or game data is distributed here: apply the patch to a copy you own. Pac-Man Collection © Namco. mGBA © endrift and contributors, MPL 2.0. Tools in this repository: MIT.
