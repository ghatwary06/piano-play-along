"""Frames of the hold animation on a phone: play the first chord, capture as it slides into the keys."""
from playwright.sync_api import sync_playwright
OUT="/tmp/claude-1000/s/057732163716/scratchpad"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/chromium"); errs=[]
    pg=b.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/"); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.evaluate("pickSong('b-chords',0); settings.tapSound=false")
    pg.wait_for_timeout(500)
    pg.evaluate("['C4','E4','G4'].forEach(n=>markPlayed(parseNote(n)))")
    for i,t in enumerate([150,600,800]):
        pg.wait_for_timeout(t); pg.screenshot(path=f"{OUT}/hold{i}.png")
    print("hold after 3s:", pg.evaluate("hold"), "step", pg.evaluate("step"), "errors", errs)
    b.close()
