import os
"""Live run in Google Chrome with real taps: every drill chip, every drill quiz, a full quiz in every lesson, read mode, review."""
import asyncio, sys, json, time
from playwright.async_api import async_playwright
URL='file://'+sys.argv[1]
PLAYING="(id)=>player.src.endsWith('/'+id+'.aac') && !player.paused && player.currentTime>0 && player.duration>0.15 && !player.error"
RETRIES=[]
RIGHT="(()=>{const q=quiz.qs[quiz.i];return q.choices.findIndex(c=>c.t===q.item.t)})()"
async def ctx(b):
    c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True); pg=await c.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    return c,pg,errs
async def play_quiz(pg, wrong_first=False):
    n=await pg.evaluate("quiz.qs.length"); heard=0
    for i in range(n):
        iid=await pg.evaluate("quiz.qs[quiz.i].item.id")
        try: await pg.wait_for_function(PLAYING, arg=iid, timeout=15000)
        except Exception:   # a slow network answer: do what a learner would, press the speaker again
            RETRIES.append(iid); await pg.locator('.hear').tap(); await pg.wait_for_function(PLAYING, arg=iid, timeout=20000)
        heard+=1
        k=await pg.evaluate(RIGHT)
        if wrong_first and i==0: k=(k+1)%await pg.locator('.opt').count()
        await pg.locator(f'.opt[data-k="{k}"]').tap(); await pg.locator('[data-act="next"]').tap()
    return n, heard, await pg.locator('.score').inner_text()
async def lessons(b, ns, out):
    c,pg,errs=await ctx(b)
    for n in ns:
        r={'n':n}
        try:
            await pg.goto(f'{URL}#d-{n}'); await pg.wait_for_function(f"cur==={n}")
            if not await pg.locator(f'[data-href="s-{n}"]').count(): r['skip']=True; out.append(r); continue
            await pg.locator(f'[data-href="s-{n}"]').tap(); await pg.locator('[data-act="listen"]').tap()
            q,h,score=await play_quiz(pg); r.update(q=q,heard=h,ok=score.startswith(f'{q} / {q}'))
            if n%6==0:   # read-aloud mode, self-marked
                await pg.locator('[data-href="s-%d"]'%n).tap(); await pg.locator('[data-act="read"]').tap()
                m=await pg.evaluate("quiz.qs.length")
                for i in range(m):
                    iid=await pg.evaluate("quiz.qs[quiz.i].item.id"); shown=await pg.locator('.word').inner_text()
                    assert shown.strip()==(await pg.evaluate("quiz.qs[quiz.i].item.t")), 'word mismatch'
                    await pg.locator('[data-act="reveal"]').tap(); await pg.wait_for_function(PLAYING, arg=iid, timeout=15000)
                    await pg.locator('[data-act="self"][data-r="1"]').tap(); await pg.locator('[data-act="next"]').tap()
                r['read']=(await pg.locator('.score').inner_text()).startswith(f'{m} / {m}')
        except Exception as e: r['fail']=str(e)[:200]
        r['errs']=errs[:2]; errs.clear(); out.append(r)
        print(('PROBLEM ' if r.get('fail') or r.get('errs') or r.get('ok') is False else '')+json.dumps(r,ensure_ascii=False)[:200], flush=True)
    await c.close()
async def drills(b, out):
    c,pg,errs=await ctx(b)
    for g in range(7):
        r={'g':g,'chips':0}
        try:
            await pg.goto(f'{URL}#d-1'); await pg.locator('#menuBtn').tap(); await pg.locator(f'#list [data-href="m-{g}"]').tap()
            chips=pg.locator('#main .q'); 
            for i in range(await chips.count()):
                el=chips.nth(i); sid=await el.get_attribute('data-s'); await el.scroll_into_view_if_needed(); await el.tap()
                await pg.wait_for_function(PLAYING, arg=sid, timeout=15000); r['chips']+=1
            await pg.evaluate("stopAll()"); await pg.locator('[data-act="drillquiz"]').tap()
            q,h,score=await play_quiz(pg, wrong_first=True); r.update(q=q,heard=h,score=score.split('\n')[0])
        except Exception as e: r['fail']=str(e)[:200]
        r['errs']=errs[:2]; errs.clear(); out.append(r); print(json.dumps(r,ensure_ascii=False)[:200], flush=True)
    # review of the 7 drill mistakes, straight from the menu
    try:
        await pg.locator('[data-href^="m-"]').last.tap() if False else None
        await pg.goto(f'{URL}#d-1'); await pg.locator('#menuBtn').tap()
        label=await pg.locator('#list [data-href="t"]').inner_text(); await pg.locator('#list [data-href="t"]').tap()
        q,h,score=await play_quiz(pg); left=await pg.evaluate("dueItems().length")
        out.append({'review':label.strip(),'q':q,'heard':h,'score':score.split('\n')[0],'due_after':left}); print(json.dumps(out[-1],ensure_ascii=False), flush=True)
    except Exception as e: out.append({'review_fail':str(e)[:200]}); print(out[-1], flush=True)
    await c.close()
async def main():
    t=time.time()
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome')); L=[]; D=[]
        ns=list(range(1,56)); await asyncio.gather(drills(b,D), *[lessons(b,ns[i::3],L) for i in range(3)])
        await b.close()
    done=[r for r in L if 'q' in r]
    print('SUMMARY', json.dumps({'lesson_quizzes':len(done),'questions_heard':sum(r['heard'] for r in done),'all_scored_full':all(r.get('ok') for r in done),
      'read_mode_runs':sum(1 for r in L if r.get('read')), 'skipped':[r['n'] for r in L if r.get('skip')],
      'drill_chips_played':sum(r.get('chips',0) for r in D if 'g' in r),'drill_scores':[r.get('score') for r in D if 'g' in r],
      'review':[r for r in D if 'review' in r or 'review_fail' in r],
      'replays_needed':RETRIES,'problems':[r for r in L+D if r.get('fail') or r.get('errs')][:8],'secs':round(time.time()-t)}, ensure_ascii=False))
asyncio.run(main())
