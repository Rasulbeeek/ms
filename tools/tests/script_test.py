import os
import asyncio, sys, json, re
from playwright.async_api import async_playwright
URL=sys.argv[1]; R=[]
def ok(name, cond, info=''): R.append(bool(cond)); print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(info)[:420] if info and not cond else ''))
WORDS={"O‘rgandim":"Ўргандим","Keyingi":"Кейинги","Tinglang va ortidan takrorlang":"Тингланг ва ортидан такрорланг","Qur’onda ko‘ring":"Қуръонда кўринг",
 "O‘zingizni sinang":"Ўзингизни синанг","Xatolarni takrorlash":"Хатоларни такрорлаш","O‘xshash harflar":"Ўхшаш ҳарфлар","e’tibor bering":"эътибор беринг",
 "Ahmad Hodiy Maqsudiy":"Аҳмад Ҳодий Мақсудий","Jahongir qori Ne’matov":"Жаҳонгир қори Неъматов","mus’haf":"мусҳаф","yo‘q":"йўқ","tayyor":"тайёр","Yetti":"Етти",
 "Qur'on o'qishni o'rganamiz":"Қуръон ўқишни ўрганамиз","Idg'om":"Идғом","Idg’om":"Идғом","to'xtash":"тўхташ","Mo’un surasi, 4-oyat":"Моъун сураси, 4-оят","Sharh":"Шарҳ","Ixlos":"Ихлос",
 "G‘oshiya":"Ғошия","Zuho":"Зуҳо","Sa harfi - 10X takror":"Са ҳарфи - 10X такрор","Ta harfi - 10x takror":"Та ҳарфи - 10x такрор","(inglizcha «think» so‘zidagi tovush kabi)":"(инглизча «think» сўзидаги товуш каби)","«this» so‘zidagi":"«this» сўзидаги","YouTube orqali ochiladi":"YouTube орқали очилади","islom.uz dagi elektron nashr":"islom.uz даги электрон нашр",
 "Amiri Quran":"Amiri Quran","cho‘ziq":"чўзиқ","Echki":"Эчки","67-dars: Taşahhud":"67-дарс: Ташаҳҳуд","Yozilsada oʻqilmaydigan":"Ёзилсада ўқилмайдиган","Neʼmatov":"Неъматов","Saba'":"Сабаъ","she’r":"шеър","SHAHAR":"ШАҲАР","Chiroq":"Чироқ","dunyo":"дунё","yangi":"янги"}
# visible text that is allowed to stay Latin in Cyrillic mode
ALLOW=r"YouTube|Scheherazade New|Amiri Quran|Amiri|https?|think|this|\d+[Xx]|[\w-]+\.(?:uz|com|cloud|net)|Lot"
LEFT_LAT="(()=>{const allow=new RegExp(%s,'g');const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);for(let n;(n=w.nextNode());){const p=n.parentElement;if(!p||p.closest('script,style'))continue;const r=p.getClientRects();if(!r.length&&!p.closest('#toast'))continue;const t=n.nodeValue.replace(allow,'');if(/[A-Za-z]/.test(t))out.push(t.trim().slice(0,50));}return [...new Set(out)].slice(0,6)})()" % json.dumps(ALLOW)
LEFT_CYR="(()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);for(let n;(n=w.nextNode());){const p=n.parentElement;if(!p||p.closest('script,style,[data-keep]'))continue;if(!p.getClientRects().length)continue;if(/[\\u0400-\\u04FF]|[A-Za-z]['ʻʼ`]|[şçğöüı]/.test(n.nodeValue))out.push(n.nodeValue.trim().slice(0,50));}return [...new Set(out)].slice(0,6)})()"
async def sweep(pg, check):
    """Visit every kind of screen; return the leftovers found by `check`."""
    bad=[]; over=[]
    async def look(tag):
        await pg.wait_for_timeout(0)
        r=await pg.evaluate(check)
        if r: bad.append((tag,r))
        if await pg.evaluate("document.documentElement.scrollWidth>innerWidth+1"): over.append(tag)
        cl=await pg.evaluate("[...document.querySelectorAll('.btn,.ib,.li,.vid,.opt,.step,.sec,.lt,.play,.hear')].filter(e=>e.getClientRects().length && e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim().slice(0,24))")
        if cl: over.append((tag,'clipped',cl[:2]))
        hd=await pg.evaluate("(()=>{const s=document.getElementById('sub'),c=getComputedStyle(s);return s.scrollWidth>s.clientWidth+1 && c.textOverflow!=='ellipsis'})()")
        if hd: over.append((tag,'header cut without ellipsis'))
    for n in range(82):
        await pg.evaluate(f"document.getElementById('sheet').classList.remove('open'); render({n})"); await look(f'd{n}')
    for n in (1,5,30,47,51):
        await pg.evaluate(f"quizStart({n})"); await look(f's{n}')
        for mode in ('listen','read'):
            await pg.evaluate(f"lessonQuiz({n},'{mode}'); stopAll()"); await look(f'q{n}{mode}')
            if mode=='listen':
                await pg.evaluate("(()=>{const q=quiz.qs[0];document.querySelector('.opt[data-k=\"'+q.choices.findIndex(c=>c.t!==q.item.t)+'\"]').click()})()"); await look(f'q{n}wrong')
                await pg.evaluate("for(let i=quiz.i,m=quiz.qs.length;i<m;i++){ if(!quiz.done) settle(i%2===0); quizAct('next'); }"); await look(f'q{n}result')
            else:
                await pg.evaluate("quizAct('reveal', document.querySelector('[data-act=reveal]')); stopAll()"); await look(f'q{n}reveal')
    for g in range(7):
        await pg.evaluate(f"renderDrill({g})"); await look(f'm{g}'); await pg.evaluate(f"drillQuiz({g}); stopAll()"); await look(f'mq{g}')
    await pg.evaluate("reviewStart(); stopAll()"); await look('review')
    await pg.evaluate("rev={}; store.set('rev',rev); reviewStart()"); await look('review-empty')
    await pg.evaluate("renderSources()"); await look('sources')
    await pg.evaluate("render(5); document.getElementById('menuBtn').click()"); await look('list')
    await pg.evaluate("document.getElementById('sheet').classList.remove('open'); toast('Tovush yuklanmadi. Internet aloqasini tekshiring.')"); await look('toast')
    await pg.evaluate("document.getElementById('seq').click(); stopAll()"); await look('seq')
    return bad, over
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        for w in (390,320):
            c=await b.new_context(viewport={'width':w,'height':844}); pg=await c.new_page(); errs=[]
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
            await pg.goto(URL+'#d-5'); await pg.wait_for_timeout(1200)
            if w==390:
                got=await pg.evaluate("(w)=>Object.fromEntries(Object.keys(w).map(k=>[k,toCyr(k)]))", WORDS)
                wrong={k:(got[k],v) for k,v in WORDS.items() if got[k]!=v}
                ok(f'Latin → Cyrillic spelling rules ({len(WORDS)} sample phrases)', not wrong, wrong)
                rt=await pg.evaluate("['Ёзилмасада ўқиладиган ҳарфлар','Иймон калималари','«ЖИМ» ҳарфи','Танвинли ташдид','Муқаттоъату қуръониййа'].map(x=>latNorm(lat(x)))")
                ok('Cyrillic → Latin of the book headings', rt==['Yozilmasada o‘qiladigan harflar','Iymon kalimalari','«JIM» harfi','Tanvinli tashdid','Muqatto’atu qur’oniyya'], rt)
            bad,over=await sweep(pg, LEFT_CYR)
            ok(f'Latin mode, {w}px: no Cyrillic left on any screen, nothing overflows or is clipped', not bad and not over, (bad[:4],over[:6]))
            # switch in the middle of a quiz: state survives, screen converts, switching back restores the exact text
            await pg.evaluate("lessonQuiz(11,'listen'); stopAll()"); await pg.wait_for_timeout(50)
            before=await pg.evaluate("[document.getElementById('main').innerText, document.title, quiz.i, quiz.qs.map(q=>q.item.id).join()]")
            await pg.click('#scr'); await pg.wait_for_timeout(50)
            mid=await pg.evaluate("[document.getElementById('main').innerText, document.title, quiz.i, quiz.qs.map(q=>q.item.id).join(), document.getElementById('scr').textContent, script]")
            ok(f'{w}px: switching to Cyrillic in the middle of a quiz converts the screen and title and keeps the quiz', mid[2:4]==before[2:4] and 'Тингланг' in mid[0] and mid[1].startswith('Синов — Муаллими соний') and mid[4]=='Lot' and mid[5]=='cyr', mid[:2])
            await pg.click('#scr'); await pg.wait_for_timeout(50)
            ok(f'{w}px: switching back restores exactly the same text', await pg.evaluate("[document.getElementById('main').innerText, document.title, quiz.i, quiz.qs.map(q=>q.item.id).join()]")==before)
            await pg.click('#scr'); await pg.wait_for_timeout(50)
            bad,over=await sweep(pg, LEFT_LAT)
            ok(f'Cyrillic mode, {w}px: no Latin left on any screen (site and font names aside), nothing overflows or is clipped', not bad and not over, (bad[:4],over[:6]))
            if w==390:
                await pg.evaluate("render(5)"); await pg.wait_for_timeout(50)
                st=await pg.evaluate("({nav:[...document.querySelectorAll('.nav .btn')].map(b=>b.textContent), top:document.getElementById('ttl').textContent+'|'+document.getElementById('sub').textContent, steps:[...document.querySelectorAll('.step')].map(e=>e.textContent), ref:document.querySelector('.ex .ref').textContent, aria:document.getElementById('menuBtn').getAttribute('aria-label'), title:document.title, arabicUntouched:document.querySelector('#body .q').textContent===pool(5)[0].t})")
                ok('Cyrillic mode: buttons, header, steps, ayah reference, labels and tab title are all Cyrillic; Arabic untouched',
                   st['nav']==['← Олдинги','Ўргандим ✓','Кейинги →'] and st['top']=='«МИМ» ҳарфи|5 / 81-дарс' and st['steps']==['1Устозни томоша қилинг','2Тингланг ва ортидан такрорланг','3Ўзингизни синанг','4Қуръонда кўринг'] and st['ref']=='Зухруф сураси, 79-оят' and st['aria']=='Дарслар рўйхати' and st['title']=='«МИМ» ҳарфи — Муаллими соний' and st['arabicUntouched'], st)
                await pg.reload(); await pg.wait_for_timeout(800)
                ok('page language tag follows the script', await pg.evaluate("document.documentElement.lang")=='uz-Cyrl')
                ok('Cyrillic choice survives reload and applies from the first paint', await pg.evaluate("script==='cyr' && document.querySelector('.nav .btn.pri').textContent.includes('Ўргандим') && document.getElementById('scr').textContent==='Lot'"))
                await pg.evaluate("renderSources()"); await pg.wait_for_timeout(50)
                ok('Sources page in Cyrillic keeps site names and links intact', await pg.evaluate("(()=>{const t=document.querySelector('.src').textContent;return t.includes('Аҳмад Ҳодий Мақсудий')&&t.includes('islom.uz')&&t.includes('alquran.cloud')&&t.includes('YouTube')&&t.includes('mp3quran.net')&&document.querySelectorAll('.src a').length===13&&[...document.querySelectorAll('.src a')].every(a=>a.href.startsWith('https://'))})()"))
            sync=await pg.evaluate("(()=>{const bad=[];for(let n=0;n<82;n++){render(n);const t=document.getElementById('ttl').textContent+document.getElementById('sub').textContent+[...document.querySelectorAll('.nav .btn,.step,.hint')].map(e=>e.textContent).join('');if(/[A-Za-z]/.test(t.replace(/YouTube|\\d+[Xx]/g,'')))bad.push(n)}return bad})()")
            ok(f'{w}px: a lesson is fully in Cyrillic the moment it is drawn (no flash of Latin)', not sync, sync[:8])
            ok(f'{w}px: no console/page errors', not errs, errs[:4])
            await c.close()
        await b.close()
    print(f"\n{sum(R)}/{len(R)} passed")
asyncio.run(main())
