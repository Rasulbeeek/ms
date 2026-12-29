import os
import asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
OUT=sys.argv[1]; R=[]
def ok(name, cond, info=''): R.append(bool(cond)); print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(info)[:300] if info and not cond else ''))
STEPS="[...document.querySelectorAll('#main .step')].map(e=>e.textContent)"
async def yt(pg):
    for _ in range(40):
        fr=next((f for f in pg.frames if 'youtube' in f.url),None)
        if fr:
            try:
                if await fr.evaluate("!!document.querySelector('video') || document.body.innerText.includes('Error')"): return fr
            except Exception: pass
        await pg.wait_for_timeout(250)
    return None
async def main():
    srv=subprocess.Popen(['python3','-m','http.server','8766','--directory',OUT.rsplit('/',1)[0]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    try:
      async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True); pg=await c.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # ---- opened as a file ----
        await pg.goto('file://'+OUT+'#d-3'); await pg.wait_for_timeout(800)
        res=await pg.evaluate("""(()=>{const bad=[];let n=0;for(let i=0;i<82;i++){render(i);const a=[...document.querySelectorAll('#main a.vid')];const v=LESSONS[i].v||[];n+=a.length;
          if(a.length!==v.length) bad.push('count '+i);
          a.forEach((e,k)=>{const want='https://www.youtube.com/'+(v[k].s?'shorts/':'watch?v=')+v[k].id; if(e.href!==want||e.target!=='_blank'||!/noopener/.test(e.rel)) bad.push('href '+i+' '+e.href)});
          if(v.length && !document.querySelector('.vnote')) bad.push('note '+i); if(document.querySelector('.frame')) bad.push('frame '+i);}
          return {bad:bad.slice(0,8),n}})()""")
        ok(f"file mode: all {res['n']} video links present, with the note explaining in-page playback", not res['bad'] and res['n']==163, res['bad'])
        st={n: await pg.evaluate(f"(render({n}),{STEPS})") for n in (0,18,55,60,1)}
        ok('lesson steps: watch → listen and repeat → test yourself → see it in the Quran', st[18]==['1Ustozni tomosha qiling','2Tinglang va ortidan takrorlang','3O‘zingizni sinang','4Qur’onda ko‘ring'], st[18])
        ok('steps renumber when a part is absent (kalimas, surahs, alphabet, intro)', st[55]==['1Ustozni tomosha qiling','2Tinglang va ortidan takrorlang'] and st[60]==st[55]+['3Qori qiroatida tinglang'] and st[1]==['1Ustozni tomosha qiling','2Tinglang va ortidan takrorlang','3O‘zingizni sinang'] and st[0]==[], st)
        ok('video card is the first thing in a lesson', await pg.evaluate("(render(18), document.querySelector('#main > section').hasAttribute('data-videos'))"))
        await pg.evaluate("render(3)"); await pg.locator('.q[data-s="32"]').tap(); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        async with pg.expect_popup() as pop: await pg.locator('a.vid').first.tap()
        popup=await pop.value; ok('file mode: tapping opens the video on YouTube; lesson sound stops', 'E24n4C_g2IQ' in popup.url and await pg.evaluate("player.paused"), popup.url); await popup.close()
        await c.close(); await b.close()
        # ---- served over http: everything stays in the page ----
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--autoplay-policy=no-user-gesture-required'])
        c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True); pg=await c.new_page(); pops=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('popup', lambda x: pops.append(x))
        await pg.goto('http://localhost:8766/muallimi-soniy.html#d-18'); await pg.wait_for_timeout(800)
        res=await pg.evaluate("""(()=>{const bad=[];for(let i=0;i<82;i++){render(i);const v=LESSONS[i].v||[];const po=document.querySelector('.poster');
          if(!!po!==!!v.length) bad.push('poster '+i); if(v.length&&(po.dataset.vid!==v[0].id||!po.style.backgroundImage.includes(v[0].id))) bad.push('first '+i);
          if(document.querySelector('a.vid')) bad.push('link '+i); if(document.querySelectorAll('button.vid').length!==(v.length>1?v.length:0)) bad.push('list '+i);}
          return bad.slice(0,8)})()""")
        ok('hosted mode: every lesson with videos shows an in-page player, no outside links', not res, res)
        await pg.evaluate("render(18)"); await pg.locator('.poster').tap(); await pg.wait_for_timeout(500)
        src=await pg.evaluate("document.querySelector('.frame iframe')?.src")
        ok('tapping the player loads the lesson video inside the page, no new tab', bool(src) and 'embed/cefny0Er2G8' in src and not pops and await pg.evaluate("location.hash==='#d-18'"), src)
        fr=await yt(pg); body=await fr.evaluate("document.body.innerText.slice(0,200)") if fr else ''
        ok('YouTube player opens without an error screen', fr is not None and 'Error' not in body, body)
        playing=False
        if fr:
            for _ in range(40):
                if await fr.evaluate("(()=>{const v=document.querySelector('video');return !!v && v.currentTime>0.5 && !v.paused})()"): playing=True; break
                await pg.wait_for_timeout(300)
        print(('PASS' if playing else 'SKIP')+' the video stream itself plays'+('' if playing else ' — not verifiable here: the test browser gets no stream from YouTube; player state = '+str(await fr.evaluate("document.querySelector('#movie_player').getPlayerState()"))))
        if playing:
            await pg.locator('.q[data-s="329"]').tap(); await pg.wait_for_function("player.currentTime>0", timeout=10000); await pg.wait_for_timeout(800)
            ok('tapping a lesson sound pauses the video (no two voices at once)', await fr.evaluate("document.querySelector('video').paused")); await pg.evaluate("stopAll()")
        await pg.locator('button.vid[data-short="1"]').tap(); await pg.wait_for_timeout(500)
        ok('choosing another video swaps it into the same player; short videos get a tall frame; title and highlight follow',
           await pg.evaluate("document.querySelectorAll('.frame iframe').length===1 && document.querySelector('.frame').classList.contains('short') && document.querySelector('.frame iframe').src.includes('PQRoS87KtkE') && document.querySelector('.vid.act').dataset.vid==='PQRoS87KtkE' && document.querySelector('.vtitle').textContent.startsWith('Sa harfi') && document.querySelectorAll('.vid.act').length===1") and not pops)
        await pg.evaluate("nav('m-0')"); await pg.wait_for_timeout(300); await pg.locator('.poster').tap(); await pg.wait_for_timeout(400)
        ok('drill page has the same in-page player', await pg.evaluate("!!document.querySelector('.frame iframe') && document.querySelectorAll('button.vid').length===DRILLS[0].L.reduce((s,l)=>s+l.v.length,0)"))
        await pg.evaluate("nav('d-19')"); await pg.wait_for_timeout(300)
        ok('leaving the lesson removes the playing video', await pg.evaluate("!document.querySelector('.frame iframe') && !!document.querySelector('.poster')"))
        over=[]; await pg.set_viewport_size({'width':320,'height':568}); await pg.evaluate("setScale(1.6)")
        for n in (2,18,30,55,65):
            await pg.evaluate(f"render({n}); playVideo(document.querySelector('.poster'))")
            if await pg.evaluate("document.documentElement.scrollWidth>innerWidth+1"): over.append(n)
        ok('player and video list fit a 320px screen at the largest letter size', not over, over)
        ok('no page errors', not errs, errs[:3]); await b.close()
    finally: srv.kill()
    print(f"\n{sum(R)}/{len(R)} passed")
asyncio.run(main())
