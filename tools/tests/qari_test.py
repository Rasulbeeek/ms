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
        # choice is remembered, shown on every lesson, and survives a reload
        await pg.goto(URL + '#d-9'); await pg.reload(); await pg.wait_for_selector('.qb')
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
