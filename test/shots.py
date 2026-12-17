from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/chromium")
    for name,w,h in [("phone",390,844),("phone-landscape",844,390),("laptop",1440,900)]:
        pg=b.new_page(viewport={"width":w,"height":h},device_scale_factor=2 if w<1000 else 1)
        pg.goto("http://127.0.0.1:8765/"); pg.evaluate("localStorage.clear()"); pg.reload()
        pg.evaluate("pickSong('b-chords',1); done.add(parseNote('F4')); heard=new Set([parseNote('F4'),parseNote('C4')]); listening=true; document.getElementById('micBtn').textContent='Listening'; document.getElementById('micBtn').classList.add('on'); refresh()")
        pg.wait_for_timeout(900); pg.screenshot(path=f"/tmp/claude-1000/s/057732163716/scratchpad/{name}.png")
    b.close()
