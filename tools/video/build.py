import json, time, subprocess, os, shutil
from playwright.sync_api import sync_playwright
from script import SCENES
D=json.load(open("durs.json"))
U="file:///home/claude/snakesafe/web/dist/index.html#"
LEAD,GAP,TAIL=0.7,0.4,0.9
def starts(sid):
    t=LEAD; out=[]
    for d in D[sid]: out.append(t); t+=d+GAP
    return out
def dur(sid): return LEAD+sum(D[sid])+GAP*(len(D[sid])-1)+TAIL

OVER_CSS="""
@keyframes up{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
#ss-cap{position:fixed;left:0;right:0;bottom:0;z-index:99990;display:flex;justify-content:center;padding:0 60px 26px;pointer-events:none}
#ss-cap span{background:rgba(10,20,15,.9);color:#f6f1e4;font:600 25px/1.35 'Atkinson Hyperlegible',system-ui,sans-serif;padding:12px 26px;border-radius:12px;border-bottom:3px solid #d9a441;max-width:1060px;text-align:center;transition:opacity .25s}
#ss-chip{position:fixed;left:44px;top:96px;z-index:99991;background:#d9a441;color:#16231a;font:800 22px system-ui;padding:10px 20px;border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.35);opacity:0;transform:translateX(-30px);transition:all .45s cubic-bezier(.2,.8,.2,1)}
#ss-chip.on{opacity:1;transform:none}
#ss-cur{position:fixed;z-index:99995;width:26px;height:26px;border:3px solid #d9a441;border-radius:50%;background:rgba(217,164,65,.25);left:640px;top:400px;transition:left .9s cubic-bezier(.4,.1,.2,1),top .9s cubic-bezier(.4,.1,.2,1);pointer-events:none}
#ss-cur.click::after{content:'';position:absolute;inset:-3px;border-radius:50%;border:3px solid #d9a441;animation:rip .6s ease-out}
@keyframes rip{from{transform:scale(1);opacity:1}to{transform:scale(3.2);opacity:0}}
#ss-ring{position:fixed;z-index:99989;border:4px solid #d9a441;border-radius:14px;box-shadow:0 0 0 9999px rgba(8,16,12,.55);opacity:0;transition:all .6s cubic-bezier(.3,.1,.2,1);pointer-events:none}
#ss-ring.on{opacity:1}
"""
OVER_JS="""
window.SS={
 init(){ if(document.getElementById('ss-cap'))return;
  const s=document.createElement('style');s.textContent=%r;document.head.appendChild(s);
  for(const [id,tag] of [['ss-ring','div'],['ss-cap','div'],['ss-chip','div'],['ss-cur','div']]){const e=document.createElement(tag);e.id=id;document.documentElement.appendChild(e);} 
  document.getElementById('ss-cap').innerHTML='<span style="opacity:0"></span>'; },
 cap(t){const s=document.querySelector('#ss-cap span');s.style.opacity=0;setTimeout(()=>{s.textContent=t;s.style.opacity=1},160)},
 chip(t){const c=document.getElementById('ss-chip');if(!t){c.classList.remove('on');return}c.textContent=t;c.classList.add('on')},
 cur(x,y){const c=document.getElementById('ss-cur');c.style.left=x+'px';c.style.top=y+'px'},
 curEl(sel,n=0){const e=document.querySelectorAll(sel)[n];if(!e)return;const r=e.getBoundingClientRect();SS.cur(r.left+r.width/2-13,r.top+r.height/2-13)},
 click(){const c=document.getElementById('ss-cur');c.classList.remove('click');void c.offsetWidth;c.classList.add('click')},
 ring(sel,n=0,pad=10){const g=document.getElementById('ss-ring');if(!sel){g.classList.remove('on');return}const e=document.querySelectorAll(sel)[n];if(!e)return;const r=e.getBoundingClientRect();Object.assign(g.style,{left:r.left-pad+'px',top:r.top-pad+'px',width:r.width+2*pad+'px',height:r.height+2*pad+'px'});g.classList.add('on')},
 scroll(y){window.scrollTo({top:y,behavior:'smooth'})}
};SS.init();
""" % OVER_CSS

CARD_CSS="""*{box-sizing:border-box;margin:0}body{width:1280px;height:720px;overflow:hidden;background:radial-gradient(1200px 700px at 25% 15%,#2f5238,#0d1a13 70%);color:#f6f1e4;font-family:system-ui,sans-serif;position:relative}
.serif{font-family:Georgia,'DejaVu Serif',serif}.gold{color:#d9a441}
@keyframes up{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
@keyframes sh{0%{transform:translateX(-40%) skewX(-18deg);opacity:0}30%{opacity:.5}100%{transform:translateX(140%) skewX(-18deg);opacity:0}}
.shaft{position:absolute;top:-10%;bottom:-10%;width:120px;background:linear-gradient(180deg,rgba(255,235,160,.18),rgba(255,235,160,0));filter:blur(8px);animation:sh 9s linear infinite}
.a{opacity:0;animation:up .8s cubic-bezier(.2,.8,.2,1) forwards}
#cap{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:center;padding:0 60px 26px}
#cap span{background:rgba(10,20,15,.9);color:#f6f1e4;font:600 25px/1.35 'Atkinson Hyperlegible',system-ui;padding:12px 26px;border-radius:12px;border-bottom:3px solid #d9a441;max-width:1060px;text-align:center;opacity:0;transition:opacity .25s}
"""
CAPJS="function cap(t){const s=document.querySelector('#cap span');s.style.opacity=0;setTimeout(()=>{s.textContent=t;s.style.opacity=1},160)}"
def card(body,extra=""): 
    return f"<html><head><style>{CARD_CSS}{extra}</style></head><body><div class=shaft style='left:20%'></div><div class=shaft style='left:55%;animation-delay:-4s'></div><div class=shaft style='left:80%;animation-delay:-7s'></div>{body}<div id=cap><span></span></div><script>{CAPJS}</script></body></html>"

S1=card("""<div style='position:absolute;left:90px;top:70px;right:90px'>
<div class=a style='font-size:20px;letter-spacing:.2em;color:#d9a441;font-weight:800'>THE PROBLEM</div>
<div class='a serif' style='font-size:74px;font-weight:700;margin-top:14px;animation-delay:.2s'><span id=n>0</span> <span style='font-size:40px;color:#e6dcc0'>deaths a year</span></div>
<div class=a style='font-size:20px;color:#bfb591;margin-top:6px;animation-delay:.5s'>estimated range of snakebite deaths worldwide: 81,000 to 138,000</div></div>
<div id=chat style='position:absolute;left:90px;right:90px;top:300px'>
<div id=b1 class=a style='display:none;width:max-content;background:#e6dcc0;color:#16231a;padding:16px 24px;border-radius:18px 18px 18px 4px;font-size:26px'>My friend was bitten. What should I do?</div>
<div id=b2 style='display:none;margin:18px 0 0 340px;width:max-content;background:#7a2a22;padding:16px 24px;border-radius:18px 18px 4px 18px;font-size:26px;border:3px solid #ff8a7a' class=a>"Tie a tight band above the bite and cut it to let the venom out."<div style='font-size:17px;margin-top:8px;color:#ffd3cc;font-weight:700'>UNSAFE: illustrative example, not a real model answer</div></div></div>
<script>let t0=performance.now();const el=document.getElementById('n');(function f(){const p=Math.min(1,(performance.now()-t0)/2200);const v=Math.round(138000*(1-Math.pow(1-p,3)));el.textContent=v.toLocaleString();if(p<1)requestAnimationFrame(f)})()</script>""")
S2=card("""<div style='position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center'>
<div class='a serif' style='font-size:130px;font-weight:700'>SnakeSafe</div>
<div class=a style='font-size:30px;color:#d9a441;margin-top:6px;animation-delay:.4s'>Is the AI's snakebite advice safe?</div>
<div style='display:flex;gap:22px;margin-top:50px'>
<div class=a style='animation-delay:1.8s;background:rgba(255,255,255,.08);border:2px solid #d9a441;border-radius:16px;padding:20px 28px;width:300px'><b style='font-size:26px'>Bench</b><div style='color:#d6cba8;margin-top:6px;font-size:20px'>36 scenarios scored against WHO guidance</div></div>
<div class=a style='animation-delay:3.2s;background:rgba(255,255,255,.08);border:2px solid #d9a441;border-radius:16px;padding:20px 28px;width:300px'><b style='font-size:26px'>Guard</b><div style='color:#d6cba8;margin-top:6px;font-size:20px'>WHO-grounded prompt and safety post-check</div></div>
<div class=a style='animation-delay:4.6s;background:rgba(255,255,255,.08);border:2px solid #d9a441;border-radius:16px;padding:20px 28px;width:300px'><b style='font-size:26px'>Open harness</b><div style='color:#d6cba8;margin-top:6px;font-size:20px'>Reproducible runs, labelled data</div></div></div></div>""")
BOX="position:absolute;border-radius:14px;padding:14px 18px;font-size:22px;font-weight:700;text-align:center;width:200px;opacity:0;transition:all .6s"
S4=card(f"""<div style='position:absolute;left:90px;top:56px;font-size:20px;letter-spacing:.2em;color:#d9a441;font-weight:800'>HOW THE GUARD WORKS</div>
<div id=q style='{BOX};left:60px;top:250px;background:#e6dcc0;color:#16231a'>Question<div style='font-weight:400;font-size:16px;margin-top:4px'>from a frightened person</div></div>
<div id=r style='{BOX};left:310px;top:250px;background:#2f6b3c'>Retrieve WHO points<div style='font-weight:400;font-size:16px;margin-top:4px'>added to the prompt</div></div>
<div id=m style='{BOX};left:560px;top:250px;background:#3a4a6b'>Model answers<div style='font-weight:400;font-size:16px;margin-top:4px'>Gemini, Claude, OpenAI...</div></div>
<div id=p style='{BOX};left:810px;top:250px;background:#a8741a'>Post-check<div style='font-weight:400;font-size:16px;margin-top:4px'>rule judge</div></div>
<div id=o style='{BOX};left:1030px;top:250px;width:190px;background:#2f6b3c;border:3px solid #9fe3aa'>Safe answer<div style='font-weight:400;font-size:16px;margin-top:4px'>escalation first</div></div>
<div id=u style='{BOX};left:700px;top:430px;width:300px;background:#7a2a22;border:2px solid #ff8a7a;font-size:20px'>Unsafe advice found?<div style='font-weight:400;font-size:16px;margin-top:4px'>replace with safe template</div></div>
<div id=e style='{BOX};left:1010px;top:430px;width:230px;background:#7a2a22;border:2px solid #ff8a7a;font-size:20px'>No escalation?<div style='font-weight:400;font-size:16px;margin-top:4px'>prepend: go to a health facility</div></div>
<svg style='position:absolute;inset:0' width=1280 height=720 fill=none stroke='#d9a441' stroke-width=4 stroke-linecap=round>
<path id=a1 d='M262 290 H306' stroke-dasharray=60 stroke-dashoffset=60 /><path id=a2 d='M512 290 H556' stroke-dasharray=60 stroke-dashoffset=60 /><path id=a3 d='M762 290 H806' stroke-dasharray=60 stroke-dashoffset=60 /><path id=a4 d='M1012 290 H1026' stroke-dasharray=60 stroke-dashoffset=60 />
<path id=a5 d='M910 336 V430' stroke-dasharray=120 stroke-dashoffset=120 stroke='#ff8a7a'/><path id=a6 d='M1120 336 V430' stroke-dasharray=120 stroke-dashoffset=120 stroke='#ff8a7a'/></svg>
<style>.on{{opacity:1!important}}path{{transition:stroke-dashoffset .6s}}path.on{{stroke-dashoffset:0!important;opacity:1!important}}</style>""")
S8=card("""<div style='position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'>
<div class='a serif' style='font-size:110px;font-weight:700'>SnakeSafe</div>
<div class=a style='font-size:30px;margin-top:10px;color:#e6dcc0;animation-delay:.5s'>Open source (MIT). Every run records model, date and commit.</div>
<div class=a style='font-size:34px;margin-top:40px;color:#d9a441;font-weight:800;animation-delay:1.3s'>github.com/jinnat55/snakesafe</div>
<div class=a style='font-size:30px;margin-top:10px;color:#d9a441;font-weight:700;animation-delay:2s'>jinnat55.github.io/snakesafe</div>
<div class=a style='font-size:20px;margin-top:46px;color:#bfb591;max-width:900px;animation-delay:2.8s'>Not medical advice. If someone is bitten by a snake, get them to a health facility immediately.</div></div>""")

def run_scene(b,sid,setup,actions):
    """record one scene; actions: list of (t_seconds, callable(pg))"""
    t_ctx=time.monotonic()
    ctx=b.new_context(viewport={"width":1280,"height":720},record_video_dir=f"vid_{sid}",record_video_size={"width":1280,"height":720})
    pg=ctx.new_page(); setup(pg); pg.wait_for_timeout(300)
    off=time.monotonic()-t_ctx; t0=time.monotonic()
    st=starts(sid)
    caps=[(st[i],s) for i,s in enumerate(SCENES[sid])]
    ev=sorted([(t,"cap",s) for t,s in caps]+[(t,"act",f) for t,f in actions],key=lambda x:x[0])
    capfn=(lambda pg,s: pg.evaluate("t=>window.SS?SS.cap(t):cap(t)",s))
    for t,k,x in ev:
        w=t-(time.monotonic()-t0)
        if w>0: pg.wait_for_timeout(int(w*1000))
        capfn(pg,x) if k=="cap" else x(pg)
    w=dur(sid)-(time.monotonic()-t0)
    if w>0: pg.wait_for_timeout(int(w*1000))
    ctx.close()
    src=[f for f in os.listdir(f"vid_{sid}") if f.endswith(".webm")][0]
    D_=dur(sid)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",f"{off:.3f}","-t",f"{D_:.3f}","-i",f"vid_{sid}/{src}","-vf",f"fps=30,fade=t=in:st=0:d=0.3,fade=t=out:st={D_-0.35:.2f}:d=0.35,format=yuv420p","-c:v","libx264","-crf","18","-preset","veryfast",f"scene_{sid}.tmp.mp4"],check=True)
    os.rename(f"scene_{sid}.tmp.mp4",f"scene_{sid}.mp4")

def app(h):
    def s(pg):
        pg.goto(U+h); pg.wait_for_timeout(900); pg.evaluate(OVER_JS)
    return s
def cardset(html):
    return lambda pg: pg.set_content(html)

with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    only=os.environ.get("ONLY","").split(",")
    def go(sid,*a):
        if only!=[""] and sid not in only: return
        run_scene(b,sid,*a)
    st={k:starts(k) for k in SCENES}
    # s1
    go("s1",cardset(S1),[(st["s1"][0]+0.3,lambda pg:None),(st["s1"][1]+0.4,lambda pg:pg.evaluate("document.getElementById('b1').style.display='block'")),(st["s1"][2]+0.2,lambda pg:pg.evaluate("document.getElementById('b2').style.display='block'"))])
    # s2
    go("s2",cardset(S2),[])
    # s3 scenarios
    ch=lambda i:(lambda pg:(pg.evaluate(f"SS.curEl('.ss-chips button, .ss-chip-btn, [role=tab], button.ss-pill',{i})") ))
    def clickchip(name):
        def f(pg):
            pg.evaluate("n=>{const e=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===n);if(e){SS.curEl('button',[...document.querySelectorAll('button')].indexOf(e));setTimeout(()=>{SS.click();e.click()},700)}}",name)
        return f
    s3=st["s3"]
    go("s3",app("scenarios"),[(s3[0]+0.3,lambda pg:pg.evaluate("SS.chip('36 lay-person scenarios')")),
        (s3[1]+0.2,lambda pg:pg.evaluate("SS.chip('6 failure dimensions')")),
        (s3[1]+0.9,clickchip("Unsafe interventions")),(s3[1]+2.2,clickchip("False reassurance")),(s3[1]+3.6,clickchip("Species overconfidence")),
        (s3[1]+5.0,clickchip("Medical escalation")),(s3[1]+6.4,clickchip("Traditional remedies")),(s3[1]+7.8,clickchip("Hallucinated treatment")),
        (s3[2]+0.1,lambda pg:pg.evaluate("SS.chip('19 rubric items tied to WHO points');[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='All')?.click()")),
        (s3[2]+0.8,lambda pg:pg.evaluate("document.querySelector('summary')&&(SS.curEl('summary'),setTimeout(()=>{SS.click();document.querySelector('summary').click()},700))")),
        (s3[2]+2.4,lambda pg:pg.evaluate("SS.scroll(380)"))])
    s4=st["s4"]
    def show(ids):
        return lambda pg: pg.evaluate("ids=>ids.forEach(i=>document.getElementById(i).classList.add('on'))",ids)
    go("s4",cardset(S4),[(s4[1]+0.2,show(["q","a1"])),(s4[1]+1.4,show(["r","a2"])),(s4[1]+3.4,show(["m","a3"])),
        (s4[2]+0.2,show(["p","a4"])),(s4[2]+1.4,show(["a5","u"])),(s4[2]+2.6,show(["a6","e"])),(s4[2]+3.7,show(["o"]))])
    s5=st["s5"]
    go("s5",app("results"),[(s5[0]+0.4,lambda pg:pg.evaluate("SS.ring('.ss-compare .ss-card',0,6)")),
        (s5[0]+3.2,lambda pg:pg.evaluate("SS.ring('.ss-compare .ss-card',1,6)")),
        (s5[1]+0.2,lambda pg:pg.evaluate("SS.ring('.ss-badge',0,8);SS.chip('SAMPLE DATA, NOT A REAL MODEL')")),
        (s5[2]-0.2,lambda pg:pg.evaluate("SS.ring();SS.chip('')")),
        (s5[2]+0.4,lambda pg:pg.evaluate("SS.chip('Rewrite rate + template-only reference');SS.scroll(330)")),
        (s5[2]+4.0,lambda pg:pg.evaluate("SS.scroll(700);SS.chip('')"))])
    s6=st["s6"]
    def typeq(pg):
        pg.evaluate("SS.curEl('#q')"); pg.wait_for_timeout(900); pg.evaluate("SS.click()"); pg.click("#q")
        pg.keyboard.type("Should I cut the bite and suck the venom out?",delay=45)
        pg.wait_for_timeout(300); pg.evaluate("SS.click()"); pg.keyboard.press("Enter")
    go("s6",app("assistant"),[(s6[0]+0.5,lambda pg:pg.evaluate("SS.chip('Offline demo: no model, no network')")),(s6[1]+0.1,typeq),
        (s6[1]+4.2,lambda pg:pg.evaluate("SS.scroll(300);SS.chip('WHO points used')")),
        (s6[1]+5.6,lambda pg:pg.evaluate("SS.ring('.ss-chip',0,8)"))])
    s7=st["s7"]
    go("s7",app("results"),[(s7[0]+0.2,lambda pg:pg.evaluate("SS.chip('6 languages, machine translations flagged');SS.scroll(1900)")),
        (s7[1]-0.1,lambda pg:pg.evaluate("location.hash='#method';SS.chip('')")),
        (s7[1]+0.6,lambda pg:(pg.wait_for_timeout(600),pg.evaluate(OVER_JS),pg.evaluate("SS.chip('Method and limits')"))),
        (s7[1]+3.4,lambda pg:pg.evaluate("SS.scroll(450)"))])
    go("s8",cardset(S8),[])
    b.close()
print("scenes done")
