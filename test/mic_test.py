"""End-to-end mic check: Chrome's fake microphone plays test/fake_mic.wav (Ode to Joy opening);
tap Start listening like a user and check the song moves on and the level bar moves."""
import sys, os
from playwright.sync_api import sync_playwright
wav=os.path.abspath("test/fake_mic.wav")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/chromium",args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream",
        f"--use-file-for-fake-audio-capture={wav}%noloop","--autoplay-policy=no-user-gesture-required"])
    ctx=b.new_context(permissions=["microphone"]); pg=ctx.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/"); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.click("#micBtn"); bars=[]
    for i in range(14):
        pg.wait_for_timeout(500); bars.append(pg.evaluate("document.getElementById('meterFill').style.width"))
    st=pg.evaluate("({step, btn:document.getElementById('micBtn').textContent, ctx:actx.state})")
    print("level bar:", bars); print(st, "errors:", errs)
    b.close(); sys.exit(0 if st["step"]>=6 and not errs else 1)
