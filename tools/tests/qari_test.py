"""Reciter choice for the ayah examples. Usage: python3 qari_test.py <url> [all [rate]]
Default: a few lessons at normal speed. With "all": every example ayah of every lesson for the two added reciters
(live; `rate` plays faster so the run fits in minutes, start and stop points are checked all the same)."""
import asyncio, sys, os, json
from playwright.async_api import async_playwright
URL = sys.argv[1]; ALL = len(sys.argv) > 2 and sys.argv[2] == 'all'; RATE = float(sys.argv[3]) if len(sys.argv) > 3 else 1; R = []
def ok(name, cond, info=''): R.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name + (' — ' + str(info)[:300] if info and not cond else ''))
HOST = {'husary': 'everyayah.com/data/Husary_Muallim_128kbps/', 'afasy': 'everyayah.com/data/Alafasy_128kbps/', 'turki': 'cdn.mp3quran.net/audio/badr-turki/r1/'}
async def play_one(pg, i, k):
    """Tap example i; return what was heard: file, where sound started, where it stopped."""
    b = pg.locator('.play').nth(i); a = await b.get_attribute('data-a'); t = [int(x) for x in (await b.get_attribute('data-t')).split(',')]
    await b.scroll_into_view_if_needed(); await b.tap()
    await pg.wait_for_function("started && !player.paused && player.currentTime>0", timeout=25000)
    first = await pg.evaluate("player.currentTime*1000"); src = await pg.evaluate("player.src")
    await pg.wait_for_function("player.paused && !document.querySelector('.play.on')", timeout=40000)
    last = await pg.evaluate("player.currentTime*1000"); dur = await pg.evaluate("player.duration*1000")
    bad = []
    if HOST[k] not in src: bad.append('host ' + src)
    if k == 'turki':
        if f'/{a[:3]}.mp3' not in src: bad.append('surah file ' + src)
        if not (t[0] - 60 <= first <= t[0] + 700): bad.append(f'started at {first:.0f}, ayah starts {t[0]}')
        if not (t[1] <= last <= t[1] + 260 * max(RATE, 1)): bad.append(f'stopped at {last:.0f}, ayah ends {t[1]}')
    else:
        if not src.endswith(f'/{a}.mp3'): bad.append('ayah file ' + src)
        if abs(last - dur) > 400: bad.append(f'stopped at {last:.0f} of {dur:.0f}')
    return a, bad
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        c = await b.new_context(viewport={'width': 375, 'height': 812}, is_mobile=True, has_touch=True)
        pg = await c.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto(URL + '#d-5'); await pg.wait_for_selector('.qb')
        st = await pg.evaluate("[...document.querySelectorAll('.qb')].map(b=>[b.dataset.qari,b.textContent,b.getAttribute('aria-checked'),Math.round(b.getBoundingClientRect().height)])")
        ok('three reciters offered, Husary chosen by default', [s[0] for s in st] == ['husary', 'afasy', 'turki'] and [s[2] for s in st] == ['true', 'false', 'false'], st)
        ok('chooser buttons are tall enough to tap and fit the screen', all(s[3] >= 40 for s in st) and await pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), st)
        lessons = [n for n in range(82)] if ALL else [5, 46, 79]
        counts = {}
        for k in ('husary', 'afasy', 'turki'):
            if ALL and k == 'husary': continue        # live_all.py already plays every ayah with the default reciter
            fails = []; n_played = 0
            for n in lessons:
                await pg.goto(f'{URL}#d-{n}'); await pg.evaluate(f"render({n})")
                await pg.evaluate(f"player.defaultPlaybackRate={RATE}")
                cnt = await pg.locator('.play').count()
                if not cnt: continue
                await pg.locator(f'.qb[data-qari="{k}"]').tap()
                for i in range(cnt):
                    try:
                        a, bad = await play_one(pg, i, k); n_played += 1
                        if bad: fails.append((n, a, bad))
                    except Exception as e: fails.append((n, i, str(e)[:90]))
            counts[k] = n_played
            ok(f'{k}: every example ayah plays from the right file and stops at its end ({n_played} played)', not fails and n_played > 0, fails[:6])
        # ---- whole surahs (lessons 56-81) ----
        SURAH_OF = {56: 1, 57: 2, **{58 + i: 91 + i for i in range(24)}}
        await pg.evaluate("window.__log=[]; (function(){const o=play; play=function(src,el,part){window.__log.push({src:player.src&&0||src,part:part||null,mark:(document.querySelector('.now')||{}).className||'',a:(document.querySelector('.av.now')||{dataset:{}}).dataset.a||(document.querySelector('.bsm.now')?'0':null)}); return o(src,el,part)}})()")
        for k in ('husary', 'afasy', 'turki'):
            fails = []; n_s = 0
            for n in (sorted(SURAH_OF) if ALL else [56, 57, 79]):
                sn = SURAH_OF[n]
                await pg.evaluate(f"render({n}); player.defaultPlaybackRate={RATE if ALL else 2}; window.__log.length=0; window.__marks=[]")
                await pg.locator(f'.qb[data-qari="{k}"]').tap()
                sa = await pg.evaluate("LESSONS[cur].sa"); btn = pg.locator('#sur')
                shown = await pg.evaluate("[...document.querySelectorAll('#body .av')].map(e=>+e.dataset.a)")
                if shown != list(range(1, sa['n'] + 1)): fails.append((n, 'ayah spans', shown)); continue
                await pg.evaluate("window.__mt=setInterval(()=>{const e=document.querySelector('.av.now'),b=document.querySelector('.bsm.now');const a=e?+e.dataset.a:(b?0:null);const m=window.__marks;if(a!==null&&m[m.length-1]!==a)m.push(a)},10)")
                await btn.tap()
                try:
                    await pg.wait_for_function("sur && started && !player.paused", timeout=25000)
                    pressed = await btn.get_attribute('aria-pressed')
                    await pg.wait_for_function("!sur && player.paused", timeout=240000)
                except Exception as e:
                    fails.append((n, str(e)[:80])); continue
                finally:
                    await pg.evaluate("clearInterval(window.__mt)")
                log = await pg.evaluate("window.__log"); marks = await pg.evaluate("window.__marks"); last = await pg.evaluate("player.currentTime*1000")
                want_marks = ([] if sn == 1 else [0]) + list(range(1, sa['n'] + 1))
                bad = []
                if pressed != 'true' or await btn.get_attribute('aria-pressed') != 'false': bad.append('button state')
                if marks != want_marks: bad.append(f'marks {marks}')
                if await pg.evaluate("!!document.querySelector('.now')"): bad.append('mark left behind')
                if k == 'turki':
                    t = sa['t']; first = t[0] or t[1]
                    if len(log) != 1 or f'badr-turki/r1/{sn:03d}.mp3' not in log[0]['src'] or log[0]['part'] != [first[0], t[sa['n']][1] + 80]: bad.append(f'file/part {log}')
                    if not (t[sa['n']][1] <= last <= t[sa['n']][1] + 260 * max(RATE, 2)): bad.append(f'stopped at {last:.0f}, surah part ends {t[sa["n"]][1]}')
                else:
                    want = ([] if sn == 1 else ['001001']) + [f'{sn:03d}{a:03d}' for a in range(1, sa['n'] + 1)]
                    got = [x['src'].rsplit('/', 1)[1][:-4] for x in log]
                    if got != want or any(HOST[k] not in x['src'] or x['part'] for x in log): bad.append(f'files {got}')
                if bad: fails.append((n, bad))
                n_s += 1
            counts['surah_' + k] = n_s
            ok(f'{k}: surah is read from start to end, ayah by ayah, each ayah marked in turn ({n_s} surahs)', not fails and n_s > 0, fails[:5])
        await pg.evaluate("render(79); player.defaultPlaybackRate=1")
        await pg.locator('.qb[data-qari="husary"]').tap(); await pg.locator('#sur').tap(); await pg.wait_for_function("sur && started && !player.paused")
        await pg.locator('#sur').tap(); await pg.wait_for_timeout(500)
        ok('second tap stops the surah and clears the mark', await pg.evaluate("!sur && player.paused && !document.querySelector('.now') && document.getElementById('sur').textContent.includes('Surani tinglash')"))
        await pg.locator('#sur').tap(); await pg.wait_for_function("sur && started && !player.paused"); await pg.locator('#body .q').first.tap()
        await pg.wait_for_function("started && !player.paused && player.src.includes('/soniy/')"); await pg.wait_for_function("player.paused", timeout=30000); await pg.wait_for_timeout(600)
        ok('tapping the text while the surah plays switches to the teacher sound and the surah does not resume', await pg.evaluate("!sur && player.paused && !document.querySelector('.now') && player.src.includes('/soniy/')"))
        await pg.locator('#sur').tap(); await pg.wait_for_function("sur && started && !player.paused"); await pg.locator('#next').tap(); await pg.wait_for_timeout(500)
        ok('leaving the lesson stops the surah', await pg.evaluate("!sur && player.paused"))
        await pg.locator('.qb[data-qari="turki"]').tap()
        # choice is remembered, shown on every lesson, and survives a reload
        await pg.goto(URL + '#d-9'); await pg.evaluate('render(9)'); await pg.reload(); await pg.wait_for_selector('.qb')
        ok('choice survives a reload and applies to other lessons', await pg.evaluate("qari==='turki' && document.querySelector('.qb[aria-checked=\"true\"]').dataset.qari==='turki'"))
        # tapping the playing ayah stops it; switching reciter while playing stops the sound
        await pg.locator('.play').first.tap(); await pg.wait_for_function("started && !player.paused"); await pg.locator('.play').first.tap(); await pg.wait_for_timeout(300)
        ok('second tap stops a part-played ayah', await pg.evaluate("player.paused && clip===null && !document.querySelector('.play.on')"))
        await pg.locator('.play').first.tap(); await pg.wait_for_function("started && !player.paused"); await pg.locator('.qb[data-qari="afasy"]').tap(); await pg.wait_for_timeout(300)
        ok('changing reciter stops the sound', await pg.evaluate("player.paused && clip===null && qari==='afasy'"))
        # after a part-played ayah, an ordinary letter sound plays whole (no leftover end point)
        await pg.locator('.qb[data-qari="turki"]').tap(); await pg.locator('.play').first.tap(); await pg.wait_for_function("started && !player.paused")
        await pg.locator('.q').first.tap(); await pg.wait_for_function("started && !player.paused && player.src.includes('/soniy/')")
        await pg.wait_for_function("player.paused && !document.querySelector('.q.on')", timeout=20000)
        ok('letter sound after a part-played ayah plays to its own end', await pg.evaluate("clip===null && Math.abs(player.currentTime-player.duration)<0.4"))
        # an unknown saved value falls back to the default
        await pg.evaluate("localStorage.setItem('ms2.qari','\"nobody\"')"); await pg.reload(); await pg.wait_for_selector('.qb')
        ok('unknown saved reciter falls back to Husary', await pg.evaluate("qari==='husary' && document.querySelector('.qb[aria-checked=\"true\"]').dataset.qari==='husary'"))
        # Cyrillic
        await pg.evaluate("localStorage.setItem('ms2.script','\"cyr\"')"); await pg.reload(); await pg.wait_for_selector('.qb')
        names = await pg.evaluate("[document.querySelector('.qari span').textContent, ...[...document.querySelectorAll('.qb')].map(b=>b.textContent)]")
        ok('chooser is in Cyrillic when Cyrillic is chosen', names == ['Қори:', 'Ҳусарий', 'Афасий', 'Бадр ат-Туркий'], names)
        ok('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(R)}/{len(R)} passed', json.dumps(counts))
asyncio.run(main())
