"""Headless check of the listening logic: fake piano strikes are fed into the page's analyser.
Run: ~/.local/share/claude-webtools/bin/python test/listen_test.py  (needs the page served on :8765)"""
import json, sys
from playwright.sync_api import sync_playwright
JS = r"""
async () => {
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
ensureCtx(); await actx.resume();
analyser=actx.createAnalyser(); analyser.fftSize=8192; analyser.smoothingTimeConstant=0;
spec=new Float32Array(analyser.frequencyBinCount); binHz=actx.sampleRate/analyser.fftSize;
wave=new Float32Array(analyser.fftSize); quietSince=performance.now();
const nb=actx.createBuffer(1,actx.sampleRate*2,actx.sampleRate); const chd=nb.getChannelData(0); for(let i=0;i<chd.length;i++)chd[i]=(Math.random()*2-1)*0.003;
const ns=actx.createBufferSource(); ns.buffer=nb; ns.loop=true; ns.connect(analyser); ns.start();
const strike=(notes,dur=1.5)=>{const t=actx.currentTime;for(const n of notes){for(let h=1;h<=6;h++){const o=actx.createOscillator(),v=actx.createGain();o.frequency.value=hz(n)*h*(1+0.0004*h*h);const amp=(n<48&&h===1?0.03:0.15/h);v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(amp,t+0.005);v.gain.exponentialRampToValueAtTime(0.0005,t+dur);o.connect(v);v.connect(analyser);o.start(t);o.stop(t+dur)}}};
listening=true; clearInterval(timer); timer=setInterval(listen,20);
const P=s=>s.split('+').map(parseNote);
const res=[];let fails=0;
async function hold(label,notes){await sleep(400);done.clear();const b=step;strike(P(notes));await sleep(550);const ok=step===b;if(!ok){fails++;goto(b)};res.push((ok?'ok   ':'FAIL ')+label)}
async function move(label,notes){await sleep(300);const b=step;strike(P(notes));await sleep(550);const ok=step===b+1;if(!ok)fails++;res.push((ok?'ok   ':'FAIL ')+label+(ok?'':' ('+b+'->'+step+')'))}
for(let round=0;round<2;round++){
 pickSong('b-ode',0); await sleep(600);
 for(const n of ['E4','E4','F4','G4','G4','F4']) await move('ode '+n,n);
 await hold('wrong D#4 for E4','D#4'); await hold('wrong F4 for E4','F4'); await hold('wrong E5 for E4','E5'); await hold('wrong E3 for E4','E3'); await hold('wrong A4 for E4','A4');
 await move('right E4','E4');
 pickSong('b-chords',0); await sleep(600);
 await hold('C+E only (G missing)','C4+E4');
 await move('chord C E G','C4+E4+G4');
 await hold('C E G when F A C5 wanted','C4+E4+G4');
 await move('chord F A C5','F4+A4+C5');
 await move('chord G B D5','G4+B4+D5');
 await move('chord C E G again','C4+E4+G4');
 await move('low A3 C4 E4','A3+C4+E4');
 await move('low F3 A3 C4','F3+A3+C4');
}
// --- low rumble (fridge/fan/phone-mic noise): left-hand notes must not play themselves ---
const rb=actx.createBuffer(1,actx.sampleRate*4,actx.sampleRate); const rd=rb.getChannelData(0); let last=0;
for(let i=0;i<rd.length;i++){last=(last+0.02*(Math.random()*2-1))/1.02; rd[i]=last*0.1}   // brown noise, loud in the bass (~20 dB under the notes)
const rs=actx.createBufferSource(); rs.buffer=rb; rs.loop=true; const hum=actx.createOscillator(); hum.frequency.value=100; const hg=actx.createGain(); hg.gain.value=0.02;
hum.connect(hg); hg.connect(analyser); rs.connect(analyser); hum.start(); rs.start(); await sleep(2500);
song={id:'t',name:'t',steps:parseText('G2 C3 E2 A2+E3 C3+E4 G2')}; computeKeys(); goto(0); await sleep(500);
const b0=step; await sleep(4000); res.push((step===b0?'ok   ':'FAIL ')+'rumble + 100 Hz hum for 4 s: nothing plays itself'); if(step!==b0)fails++;
await move('G2 played over the rumble','G2');
await move('C3 played over the rumble','C3');
await move('E2 played over the rumble','E2');
await move('A2+E3 over the rumble','A2+E3');
await hold('C4+E4 when C3+E4 wanted (octave echo)','C4+E4');
rs.stop(); hum.stop();
// --- noisy room with the phone's auto-volume pumping up and down: nothing may play itself ---
song={id:'t2',name:'t2',steps:parseText('C4 E4 G4 A3 F2 C5+E5 D3 B4 G2 E5')}; computeKeys(); goto(0);
const pb=actx.createBuffer(1,actx.sampleRate*3,actx.sampleRate); const pd=pb.getChannelData(0); let b0_=0,b1_=0,b2_=0;
for(let i=0;i<pd.length;i++){const w=Math.random()*2-1; b0_=0.997*b0_+w*0.029591; b1_=0.985*b1_+w*0.032534; b2_=0.95*b2_+w*0.048056; pd[i]=(b0_+b1_+b2_+w*0.1848)*0.05}  // pink noise
const ps=actx.createBufferSource(); ps.buffer=pb; ps.loop=true; const pg2=actx.createGain(); pg2.gain.value=1;
const lfo=actx.createOscillator(); lfo.frequency.value=0.7; const lg=actx.createGain(); lg.gain.value=0.8; lfo.connect(lg); lg.connect(pg2.gain);
ps.connect(pg2); pg2.connect(analyser); ps.start(); lfo.start();
// plus a few random little bursts (voices / clatter): short noise blips
const t0=actx.currentTime; for(let k=0;k<6;k++){const bs=actx.createBufferSource(); bs.buffer=pb; const bg=actx.createGain(); bg.gain.value=0; const at=t0+1+k*1.1;
  bg.gain.setValueAtTime(0,at); bg.gain.linearRampToValueAtTime(1.5,at+0.01); bg.gain.exponentialRampToValueAtTime(0.001,at+0.3); bs.connect(bg); bg.connect(analyser); bs.start(at,Math.random()); bs.stop(at+0.4)}
await sleep(500); const s0=step; await sleep(8000);
res.push((step===s0?'ok   ':'FAIL ')+'noisy pumping room for 8 s: nothing plays itself ('+s0+'->'+step+')'); if(step!==s0)fails++;
await move('C4 played in the noisy room','C4'); await move('E4 played in the noisy room','E4');
ps.stop(); lfo.stop();
return {fails,res};
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--autoplay-policy=no-user-gesture-required"])
    pg = b.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:8765/")
    pg.evaluate("localStorage.clear()"); pg.reload()
    r = pg.evaluate(JS)
    # MIDI loading: open the generated test file, pick parts, add song
    pg.click("#songBtn"); pg.set_input_files("#midiIn", "test/sample.mid")
    pg.wait_for_selector("#tracks button.primary")
    labels = pg.locator("#tracks label.chk").all_inner_texts()
    pg.click("#tracks button.primary")
    midi = pg.evaluate("({name:song.name, steps:song.steps.map(s=>s.notes.map(nameOf).join('+')+':'+s.beats)})")
    print("\n".join(r["res"])); print("fails:", r["fails"])
    print("tracks:", labels); print("midi song:", json.dumps(midi)); print("page errors:", errs)
    b.close()
    sys.exit(1 if r["fails"] or errs else 0)
