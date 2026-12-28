import os
import asyncio, sys, json
from playwright.async_api import async_playwright
URL=sys.argv[1]; R=[]
def ok(name, cond, info=''): R.append((bool(cond), name, info)); print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(info) if info and not cond else ''))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        pg=await c.new_page(); errs=[]; media=[]
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        pg.on('request', lambda r: media.append(r.url) if r.resource_type=='media' else None)
        ev=pg.evaluate
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        ok('first open shows lesson 1', await ev("cur")==1)
        ok('fonts loaded', await ev("document.fonts.check('30px Amiri','بِسْمِ')"))
        # every lesson renders, has a title, no leftover Cyrillic in Latin mode, tap targets big enough
        bad=[]; small=[]; cyr=[]
        for n in range(82):
            await ev(f"render({n})")
            if not await ev("document.getElementById('body').textContent.trim().length>0 && document.getElementById('ttl').textContent.length>0"): bad.append(n)
            if await ev("/[\\u0400-\\u04FF]/.test(document.getElementById('main').textContent+document.getElementById('ttl').textContent)"): cyr.append(n)
            s=await ev("[...document.querySelectorAll('#body .q:not(.ay), .play, .btn, .ib')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.width<44||r.height<44)}).length")
            if s: small.append((n,s))
        ok('all 82 screens render', not bad, bad); ok('no Cyrillic left in Latin mode', not cyr, cyr); ok('tap targets >= 44px', not small, small)
        # tap a letter: sound plays, item highlighted, ends, highlight removed
        await pg.goto(URL+'#d-2'); await pg.wait_for_timeout(500)
        await pg.tap('.q[data-s="29"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        st=await ev("({on:document.querySelector('.q.on')?.dataset.s, t:player.currentTime, src:player.src})")
        ok('tap plays the right file and highlights', st['on']=='29' and st['t']>0 and st['src'].endswith('/soniy/29.aac'), st)
        await pg.wait_for_function("player.ended", timeout=15000); await pg.wait_for_timeout(100)
        ok('highlight cleared when sound ends', await ev("!document.querySelector('.q.on')"))
        # tapping the playing item stops it
        await pg.tap('.q[data-s="30"]'); await pg.wait_for_timeout(300); await pg.tap('.q[data-s="30"]'); await pg.wait_for_timeout(200)
        ok('second tap stops', await ev("player.paused && !document.querySelector('.q.on')"))
        # sequence: plays 29,30,31 in reading order then stops
        await ev("window.__pl=[]; player.addEventListener('playing',()=>__pl.push(player.src.split('/').pop()))"); await pg.tap('#seq')
        ok('sequence button shows stop', 'To' in await ev("document.getElementById('seq').textContent"))
        await pg.wait_for_function("document.getElementById('seq').getAttribute('aria-pressed')==='false'", timeout=40000)
        seq=await ev('__pl'); ok('sequence order 29,30,31', seq==['29.aac','30.aac','31.aac'], seq)
        # sequence can be stopped midway
        await pg.tap('#seq'); await pg.wait_for_timeout(600); await pg.tap('#seq'); await pg.wait_for_timeout(1500)
        ok('sequence stops on demand', await ev("player.paused && queue===null && !document.querySelector('.q.on')"))
        # lesson recording pauses item sound and vice versa
        await pg.tap('.q[data-s="29"]'); await pg.wait_for_timeout(200)
        await ev("document.querySelector('#main audio').play()"); await pg.wait_for_timeout(1500)
        ok('lesson recording stops item sound', await ev("player.paused && !document.querySelector('#main audio').paused"))
        await pg.tap('.q[data-s="29"]'); await pg.wait_for_timeout(500)
        ok('item tap pauses lesson recording', await ev("document.querySelector('#main audio').paused"))
        # ayah example
        await pg.goto(URL+'#d-9'); await pg.wait_for_timeout(500); await pg.tap('.play'); await pg.wait_for_timeout(1500)
        st=await ev("({on:!!document.querySelector('.play.on'), t:player.currentTime, src:player.src})")
        ok('ayah example plays', st['on'] and st['t']>0 and 'everyayah.com' in st['src'], st)
        await ev("stopAll()")
        # navigation + hash + back
        await pg.tap('#next'); await pg.wait_for_timeout(200); ok('next -> #d-10', await ev("location.hash")=='#d-10' and await ev("cur")==10)
        await pg.go_back(); await pg.wait_for_timeout(200); ok('browser back returns to lesson 9', await ev("cur")==9)
        await pg.goto(URL+'#d-999'); await pg.wait_for_timeout(200); ok('out-of-range hash clamps to last lesson', await ev("cur")==81 and await ev("document.getElementById('next').disabled"))
        await pg.goto(URL+'#d-0'); await pg.wait_for_timeout(200); ok('intro: prev disabled', await ev("document.getElementById('prev').disabled"))
        # done + progress + persistence
        await pg.goto(URL+'#d-3'); await pg.wait_for_timeout(200); await pg.tap('#doneBtn'); await pg.wait_for_timeout(200)
        ok('done marks and advances', await ev("done.has(3) && cur===4"))
        await pg.reload(); await pg.wait_for_timeout(500)
        ok('done + last lesson survive reload', await ev("done.has(3)") and await ev("cur")==4)
        await pg.goto(URL); await pg.wait_for_timeout(400); ok('reopen without hash restores last lesson', await ev("cur")==4)
        await pg.tap('#menuBtn'); await pg.wait_for_timeout(200)
        ok('list: done tick + current outlined', await ev("document.querySelector('[data-go=\"3\"]').classList.contains('done') && document.querySelector('[data-go=\"4\"]').classList.contains('cur')"))
        ok('list has all 82 entries', await ev("document.querySelectorAll('#list [data-go]').length")==82)
        await pg.tap('[data-go="79"]'); await pg.wait_for_timeout(200); ok('list opens chosen lesson and closes', await ev("cur===79 && !document.getElementById('sheet').classList.contains('open')"))
        await pg.tap('.q.ay'); await pg.wait_for_timeout(1200); ok('surah ayah tap plays', await ev("player.currentTime>0 && player.src.endsWith('/soniy/1737.aac')")); await ev("stopAll()")
        await pg.goto(URL+'#d-3'); await pg.wait_for_timeout(200); await pg.tap('#doneBtn'); await pg.wait_for_timeout(100)
        ok('done can be undone', await ev("!done.has(3) && cur===3"))
        # script toggle + font scale
        await pg.goto(URL+'#d-46'); await pg.wait_for_timeout(200); await pg.tap('#scr'); await pg.wait_for_timeout(200)
        ok('Cyrillic mode shows original text', 'АЛИФ МУҚАДДАРА' in await ev("document.getElementById('body').textContent"))
        await pg.reload(); await pg.wait_for_timeout(300); ok('script choice survives reload', await ev("script")=='cyr'); await pg.tap('#scr')
        for _ in range(12): await pg.tap('#fsUp')
        ok('font scale capped at 1.6', await ev("scale")==1.6)
        over=[]
        for n in range(82):
            await ev(f"render({n})")
            if await ev("document.documentElement.scrollWidth>innerWidth+1"): over.append(n)
        ok('no sideways scroll at largest letters (390px)', not over, over)
        for _ in range(15): await pg.tap('#fsDown')
        ok('font scale floor 0.7', await ev("scale")==0.7); await ev("setScale(1)")
        await pg.set_viewport_size({'width':320,'height':568}); over=[]
        for n in range(82):
            await ev(f"render({n})")
            if await ev("document.documentElement.scrollWidth>innerWidth+1"): over.append(n)
        ok('no sideways scroll on 320px phone', not over, over)
        ok('no console/page errors so far', not errs, errs[:5]); errs.clear()
        # failure path: sound host unreachable -> message, red outline, no crash
        await pg.route('**/mp3/soniy/**', lambda r: r.abort())
        await pg.goto(URL+'#d-2'); await pg.wait_for_timeout(300); await pg.tap('.q[data-s="29"]'); await pg.wait_for_timeout(1500)
        ok('blocked sound shows message + marks item', await ev("document.getElementById('toast').classList.contains('show') && document.querySelector('.q[data-s=\"29\"]').classList.contains('err') && !document.querySelector('.q.on')"))
        await pg.tap('#seq'); await pg.wait_for_timeout(1500); ok('blocked sound ends sequence cleanly', await ev("queue===null && document.getElementById('seq').getAttribute('aria-pressed')==='false'"))
        await c.close()
        # storage unavailable
        c=await b.new_context(viewport={'width':390,'height':844}); pg=await c.new_page(); e2=[]
        pg.on('pageerror', lambda e: e2.append(str(e)))
        await pg.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('denied')}})")
        await pg.goto(URL+'#d-5'); await pg.wait_for_timeout(400); await pg.click('#doneBtn'); await pg.wait_for_timeout(200)
        ok('works with storage blocked', await pg.evaluate("cur")==6 and not e2, e2)
        await c.close()
        # dark scheme + JS-disabled sanity + screenshot
        c=await b.new_context(viewport={'width':390,'height':844}, color_scheme='dark', device_scale_factor=2); pg=await c.new_page()
        await pg.goto(URL+'#d-9'); await pg.wait_for_timeout(1200); await pg.screenshot(path='shots/dark9.png')
        bg=await pg.evaluate("getComputedStyle(document.body).backgroundColor"); ok('dark theme applied', bg=='rgb(15, 21, 19)', bg)
        await b.close()
    print(f"\n{sum(r[0] for r in R)}/{len(R)} passed")
asyncio.run(main())
