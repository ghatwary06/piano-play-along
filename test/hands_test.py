"""Load a MIDI three ways (both / right / left hand) and check the split at middle C.
Run: python test/hands_test.py <file.mid>  (page served on :8765)"""
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1] if len(sys.argv)>1 else "test/sample.mid"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/chromium"); errs=[]; bad=0
    pg=b.new_page(viewport={"width":390,"height":844}); pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/"); pg.evaluate("localStorage.clear()"); pg.reload()
    for hand in ["both","right","left"]:
        pg.click("#songBtn"); pg.set_input_files("#midiIn",f); pg.wait_for_timeout(300)
        pg.check(f"#tracks input[value={hand}]"); pg.click("#tracks button.primary")
        r=pg.evaluate("""({name:song.name,steps:song.steps.length,lo:Math.min(...song.steps.flatMap(s=>s.notes)),hi:Math.max(...song.steps.flatMap(s=>s.notes)),
          maxChord:Math.max(...song.steps.map(s=>s.notes.length)),keys:nameOf(lo)+'-'+nameOf(hi)})""")
        ok=(hand!="right" or r["lo"]>=60) and (hand!="left" or r["hi"]<60)
        bad+=not ok; print(hand, "ok" if ok else "FAIL", r)
    print("saved songs:", pg.evaluate("mySongs.length"), "errors:", errs); b.close(); sys.exit(1 if bad or errs else 0)
