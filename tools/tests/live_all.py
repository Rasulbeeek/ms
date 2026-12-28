import os
"""Live run in Google Chrome with real taps: every tappable sound in every lesson really starts playing."""
import asyncio, sys, json, time
from playwright.async_api import async_playwright
URL='file://'+sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 4
PLAYING="(id)=>player.src.endsWith('/'+id) && !player.paused && player.currentTime>0 && isFinite(player.duration) && player.duration>0.15 && !player.error"
async def worker(b, lessons, out):
    c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    pg=await c.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    for n in lessons:
        await pg.goto(f'{URL}#d-{n}'); await pg.wait_for_function(f"cur==={n} && !!document.getElementById('body')")
        r={'n':n,'items':0,'ayahs':0,'fail':[],'dur':[]}
        qs=pg.locator('#body .q'); cnt=await qs.count()
        for i in range(cnt):
            el=qs.nth(i); sid=await el.get_attribute('data-s')
            for attempt in range(2):
                try:
                    await el.scroll_into_view_if_needed(); await el.tap()
                    await pg.wait_for_function(PLAYING, arg=sid+'.aac', timeout=12000)
                    if not await el.evaluate("e=>e.classList.contains('on')"): r['fail'].append((sid,'not highlighted'))
                    r['dur'].append(round(await pg.evaluate("player.duration"),2)); r['items']+=1; break
                except Exception as e:
                    if attempt==1: r['fail'].append((sid, await pg.evaluate("({err:player.error&&player.error.code,t:player.currentTime,src:player.src.split('/').pop(),toast:document.getElementById('toast').textContent})")))
                    else: await pg.evaluate("stopAll()"); await pg.wait_for_timeout(1500)
        await pg.evaluate("stopAll()")
        ps=pg.locator('.play'); pc=await ps.count()
        for i in range(pc):
            el=ps.nth(i); a=await el.get_attribute('data-a')
            try:
                await el.scroll_into_view_if_needed(); await el.tap(); await pg.wait_for_function(PLAYING, arg=a+'.mp3', timeout=20000); r['ayahs']+=1
            except Exception as e: r['fail'].append(('ayah '+a, str(e)[:80]))
        await pg.evaluate("stopAll()")
        if await pg.locator('#main audio').count():
            try:
                await pg.evaluate("document.querySelector('#main audio').play()")
                await pg.wait_for_function("(()=>{const a=document.querySelector('#main audio');return a.currentTime>0 && a.duration>1 && !a.error})()", timeout=25000)
                r['lesson_audio']=round(await pg.evaluate("document.querySelector('#main audio').duration"),1)
                await pg.evaluate("document.querySelector('#main audio').pause()")
            except Exception as e: r['fail'].append(('lesson audio', str(e)[:80]))
        r['errs']=errs[:3]; errs.clear(); out.append(r)
        print(json.dumps(r, ensure_ascii=False)[:160] if r['fail'] or r['errs'] else f"lesson {n}: {r['items']} items, {r['ayahs']} ayahs ok", flush=True)
    await c.close()
async def main():
    t=time.time()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome')); out=[]
        order=sorted(range(82), key=lambda n:-n); slices=[order[i::W] for i in range(W)]
        await asyncio.gather(*[worker(b,s,out) for s in slices])
        ver=await b.version() if hasattr(b,'version') and callable(b.version) else b.version
        await b.close()
    durs=[d for r in out for d in r['dur']]
    print('SUMMARY', json.dumps({'chrome':ver,'lessons':len(out),'items_played':sum(r['items'] for r in out),'ayahs_played':sum(r['ayahs'] for r in out),'lesson_recordings':sum('lesson_audio' in r for r in out),
      'failures':[(r['n'],f) for r in out for f in r['fail']][:20],'n_fail':sum(len(r['fail']) for r in out),'page_errors':[e for r in out for e in r['errs']][:5],
      'shortest_clip':min(durs),'longest_clip':max(durs),'secs':round(time.time()-t)}, ensure_ascii=False))
asyncio.run(main())
