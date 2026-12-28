import os
import asyncio, sys, json, re, unicodedata
from playwright.async_api import async_playwright
OUT=sys.argv[1]; URL='file://'+OUT; R=[]
IDS=set(open(OUT+'.ids.txt').read().split())
def ok(name, cond, info=''): R.append(bool(cond)); print(('PASS ' if cond else 'FAIL ')+name+(' — '+str(info)[:300] if info and not cond else ''))
ANS_RIGHT="(()=>{const q=quiz.qs[quiz.i];const k=q.choices.findIndex(c=>c.t===q.item.t);document.querySelector('.opt[data-k=\"'+k+'\"]').click()})()"
ANS_WRONG="(()=>{const q=quiz.qs[quiz.i];const k=q.choices.findIndex(c=>c.t!==q.item.t);document.querySelector('.opt[data-k=\"'+k+'\"]').click()})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'))
        c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        pg=await c.new_page(); errs=[]
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        ev=pg.evaluate
        await pg.goto(URL+'#d-5'); await pg.wait_for_timeout(1000)
        # ---- exhaustive structure checks ----
        res=await ev("""(()=>{const bad=[];let items=0,lessons=0;const ids=[];
          for(let n=1;n<=55;n++){ if(!canQuiz(n)){ if(n!==55) bad.push('no quiz '+n); continue }  /* 55 = whole kalima sentences, no quiz by design */ lessons++; const P=pool(n);
            if(new Set(P.map(o=>o.t)).size!==P.length) bad.push('dup text in pool '+n);
            for(const it of P){ items++; ids.push(it.id);
              for(let r=0;r<5;r++){ const ch=lessonChoices(it,n); const ts=ch.map(c=>c.t);
                if(ts.filter(t=>t===it.t).length!==1) bad.push('correct count '+n+' '+it.id);
                if(new Set(ts).size!==ts.length) bad.push('dup choice '+n+' '+it.id);
                if(ch.length!==Math.min(4,P.length)) bad.push('choice count '+n+' '+it.id+' '+ch.length); } } }
          for(let n=56;n<=81;n++) if(canQuiz(n)) bad.push('quiz on surah '+n);
          return {bad:bad.slice(0,10),nbad:bad.length,items,lessons,ids}})()""")
        ok(f"lesson quizzes: {res['lessons']} lessons, {res['items']} items × 5 draws valid", res['nbad']==0, res['bad'])
        ok('every quiz item has a sound file that was verified to exist', all(i in IDS for i in res['ids']))
        dr=await ev("""DRILLS.map((d,g)=>({n:d.n,fs:d.fs,L:d.L.map((l,li)=>({ch:l.ch,forms:d.fs.map(f=>drillItem(g,li,f))})),ch:d.fs.map(f=>choicesFor(drillItem(g,0,f)).map(c=>c.t)),P:d.P}))""")
        MK={'a':'\u064e','i':'\u0650','u':'\u064f','A':'\u0670','I':'\u0650','U':'\u064f'}
        bad=[]
        for d in dr:
            for l in d['L']:
                for it in l['forms']:
                    t=unicodedata.normalize('NFKC',it['t'])
                    if it['id'] not in IDS: bad.append(('id',it))
                    if t[0]!=l['ch'] or MK[it['f']] not in t: bad.append(('text',l['ch'],it))
                    if it['f'] in 'AIU' and len(re.sub('[\u064b-\u0652\u0670]','',t))<1: bad.append(('long',it))
            for ch in d['ch']:
                if len(set(ch))!=len(d['L']): bad.append(('choices',d['n'],ch))
            for pr in d['P']:
                if str(pr['id']) not in IDS: bad.append(('pair id',pr))
        ok('7 drills: every letter/vowel form has the right letter, mark and a verified sound', len(dr)==7 and not bad, bad[:5])
        # ---- lesson quiz, all right ----
        await pg.tap('[data-href="s-5"]'); await pg.wait_for_timeout(200)
        ok('Sinov button opens quiz start, bottom bar hidden', await ev("location.hash==='#s-5' && document.body.classList.contains('aux') && getComputedStyle(document.querySelector('.nav')).display==='none'"))
        await pg.tap('[data-act="listen"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        ok('question sound starts by itself and is the asked item', await ev("player.src.endsWith('/'+quiz.qs[0].item.id+'.aac') && document.querySelector('.hear').classList.contains('on')"))
        ok('10 questions, 4 options each', await ev("quiz.qs.length===10 && document.querySelectorAll('.opt').length===4"))
        for i in range(10):
            await ev(ANS_RIGHT); await pg.wait_for_timeout(50)
            if i==0:
                ok('right answer: green, verdict shown', await ev("document.querySelectorAll('.opt.ok').length===1 && !document.querySelector('.opt.no') && document.getElementById('verdict').textContent.includes('✓')"))
                before=await ev("[quiz.right, quiz.wrong.length, quiz.i]"); other=await ev("quiz.qs[0].choices.findIndex(c=>c.t!==quiz.qs[0].item.t)")
                await pg.locator(f'.opt[data-k="{other}"]').tap(); await pg.wait_for_function("player.currentTime>0 && !player.paused", timeout=10000)
                ok('after answering, tapping another option only plays that option for comparison', await ev(f"player.src.endsWith('/'+quiz.qs[0].choices[{other}].id+'.aac') && document.querySelector('.opt[data-k=\"{other}\"]').classList.contains('on') && !document.querySelector('.opt.no') && document.querySelectorAll('[data-act=next]').length===1") and await ev("[quiz.right, quiz.wrong.length, quiz.i]")==before)
                await ev("stopAll()")
            await pg.tap('[data-act="next"]'); await pg.wait_for_timeout(80)
        ok('result 10/10, saved, nothing queued for review', await ev("document.querySelector('.score').textContent.startsWith('10 / 10') && best.L5[0]===10 && best.L5[1]===10 && Object.keys(rev).length===0"))
        await pg.tap('[data-href="d-5"]'); await pg.wait_for_timeout(200)
        ok('back to lesson: bar visible, last result on button', await ev("!document.body.classList.contains('aux') && cur===5 && document.querySelector('[data-href=\"s-5\"]').textContent.includes('(10/10)')"))
        # ---- wrong answer path ----
        await pg.tap('[data-href="s-5"]'); await pg.tap('[data-act="listen"]'); await pg.wait_for_timeout(300)
        wid=await ev("quiz.qs[0].item.id"); await ev(ANS_WRONG); await pg.wait_for_timeout(50)
        ok('wrong answer: red on pick, green on right one, verdict', await ev("document.querySelectorAll('.opt.no').length===1 && document.querySelectorAll('.opt.ok').length===1 && document.getElementById('verdict').textContent.includes('✗')"))
        ok('mistake queued for review today', await ev(f"rev['L5:{wid}'] && rev['L5:{wid}'].box===0 && rev['L5:{wid}'].due===today()"))
        await pg.tap('[data-act="next"]')
        for i in range(9): await ev(ANS_RIGHT); await pg.tap('[data-act="next"]'); await pg.wait_for_timeout(50)
        ok('result 9/10 with the missed word listed', await ev(f"document.querySelector('.score').textContent.startsWith('9 / 10') && document.querySelector('#main .q[data-s=\"{wid}\"]')!==null"))
        await pg.tap(f'#main .q[data-s="{wid}"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        ok('missed word plays on tap', await ev(f"player.src.endsWith('/{wid}.aac')")); await ev("stopAll()")
        await pg.tap('[data-href="s-5"]'); await pg.tap('[data-act="listen"]'); await pg.wait_for_timeout(200)
        ok('earlier mistake is asked again in the next quiz', await ev(f"quiz.qs.some(q=>q.item.id==='{wid}')"))
        # ---- review / spacing ----
        await pg.tap('#menuBtn'); await pg.wait_for_timeout(200)
        ok('menu: exercises listed, due count shown', await ev("document.querySelectorAll('#list [data-href^=\"m-\"]').length===7 && document.querySelector('#list [data-href=\"t\"]').textContent.includes('(1)')"))
        await pg.tap('#list [data-href="t"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        ok('review asks the missed word and plays it straight from the menu tap', await ev(f"quiz.review && quiz.qs.length===1 && quiz.qs[0].item.id==='{wid}' && player.src.endsWith('/{wid}.aac')"))
        await ev(ANS_RIGHT); ok('right in review: moved one day ahead', await ev(f"rev['L5:{wid}'].box===1 && rev['L5:{wid}'].due===today()+1 && dueItems().length===0"))
        await pg.tap('[data-act="next"]'); await pg.wait_for_timeout(100)
        await ev("nav('t')"); await pg.wait_for_timeout(100)
        ok('nothing due today: message, no quiz', await ev("quiz===null && document.getElementById('main').textContent.includes('rejalashtirilgan')"))
        await pg.reload(); await pg.wait_for_timeout(400)
        ok('review list and results survive reload', await ev(f"rev['L5:{wid}'].box===1 && best.L5[0]===9"))
        for step,(shift,box) in enumerate([(1,2),(4,3)]):
            await ev(f"(()=>{{const real=Date.now.bind(Date); window.__n=window.__n||real; Date.now=()=>window.__n()+{shift}*864e5}})()")
            await ev("nav('t')"); await pg.wait_for_timeout(150); await ev(ANS_RIGHT)
            ok(f'day +{shift}: due again, right answer → box {box}', await ev(f"rev['L5:{wid}'] && rev['L5:{wid}'].box==={box}"))
        await ev("Date.now=()=>window.__n()+11*864e5"); await ev("nav('t')"); await pg.wait_for_timeout(150); await ev(ANS_WRONG)
        ok('wrong in review: back to the start', await ev(f"rev['L5:{wid}'].box===0 && rev['L5:{wid}'].due===today()"))
        await ev("nav('d-5')"); await ev("nav('t')"); await pg.wait_for_timeout(150)
        for _ in range(4):
            await ev(ANS_RIGHT); await ev("Date.now=(o=>()=>o()+8*864e5)(Date.now)"); await ev("nav('d-5')"); await ev("nav('t')"); await pg.wait_for_timeout(100)
            if not await ev("!!quiz"): break
        ok('learned word leaves the review list after 4 right answers in a row', await ev(f"!rev['L5:{wid}']"))
        await ev("Date.now=window.__n")
        # ---- read mode ----
        await ev("nav('s-9')"); await pg.wait_for_timeout(100); await pg.tap('[data-act="read"]'); await pg.wait_for_timeout(200)
        ok('read mode: word shown, no sound until asked, no options', await ev("document.querySelector('.word').textContent===quiz.qs[0].item.t && player.paused && !document.querySelector('.opt') && !document.querySelector('[data-act=self]')"))
        await pg.tap('[data-act="reveal"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        ok('Tekshirish plays the word and offers self-marking', await ev("player.src.endsWith('/'+quiz.qs[0].item.id+'.aac') && document.querySelectorAll('[data-act=self]').length===2"))
        rid=await ev("quiz.qs[0].item.id"); await pg.tap('[data-act="self"][data-r="0"]'); await pg.wait_for_timeout(50)
        ok('"Xato qildim" queues the word', await ev(f"!!rev['L9:{rid}'] && quiz.right===0"))
        await pg.tap('[data-act="next"]'); await pg.tap('[data-act="reveal"]'); await pg.wait_for_timeout(100); await pg.tap('[data-act="self"][data-r="1"]')
        ok('"To‘g‘ri o‘qidim" counts as right', await ev("quiz.right===1"))
        # ---- drills ----
        await ev("stopAll()"); await ev("nav('m-0')"); await pg.wait_for_timeout(200)
        ok('drill page: 6 rows × 3 letters + book pairs + tips', await ev("document.querySelectorAll('.frow').length===6 && document.querySelectorAll('.frow .q').length===18 && document.querySelectorAll('.row.sxm .q').length===6 && document.querySelectorAll('.tips li').length===3"))
        await pg.tap('.frow .q[data-s="356"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        ok('drill chip plays its sound', await ev("player.src.endsWith('/356.aac')")); await ev("stopAll()")
        await pg.tap('[data-act="drillquiz"]'); await pg.wait_for_function("player.currentTime>0", timeout=10000)
        ok('drill quiz: 10 questions, options = the 3 letters in the same vowel form', await ev("quiz.qs.length===10 && quiz.qs.every(q=>q.choices.length===3 && q.choices.every(c=>c.f===q.item.f) && new Set(q.choices.map(c=>c.t)).size===3)"))
        ok('drill quiz covers all three letters', await ev("new Set(quiz.qs.map(q=>q.item.t.normalize('NFKC')[0])).size===3"))
        await ev(ANS_WRONG); did=await ev("quiz.qs[0].item"); await pg.tap('[data-act="next"]')
        for i in range(9): await ev(ANS_RIGHT); await pg.tap('[data-act="next"]'); await pg.wait_for_timeout(40)
        ok('drill result 9/10 saved; mistake queued with its vowel form', await ev(f"best.G0[0]===9 && rev['G0:{did['id']}'].f==='{did['f']}'"))
        await ev("nav('t')"); await pg.wait_for_timeout(200)
        ok('review of a drill mistake offers the three letters again', await ev(f"quiz.qs.some(q=>q.item.c==='G0' && q.choices.length===3)"))
        for g in range(7):
            await ev(f"nav('m-{g}')"); await pg.wait_for_timeout(60)
            if not await ev("document.querySelectorAll('.frow .q').length===DRILLS["+str(g)+"].L.length*DRILLS["+str(g)+"].fs.length"): ok(f'drill {g} renders', False)
        ok('all 7 drill pages render', True)
        # ---- navigation ----
        await ev("nav('d-7')"); await pg.wait_for_timeout(100); await pg.tap('[data-href="s-7"]'); await pg.tap('[data-act="listen"]'); await pg.wait_for_timeout(200)
        await pg.go_back(); await pg.wait_for_timeout(200)
        ok('browser back from a quiz returns to the lesson and clears it', await ev("cur===7 && quiz===null && !document.body.classList.contains('aux') && location.hash==='#d-7'"))
        await pg.goto(URL+'#s-70'); await pg.wait_for_timeout(200); ok('quiz link for a surah falls back to a lesson', await ev("!document.body.classList.contains('aux')"))
        await pg.goto(URL+'#m-99'); await pg.wait_for_timeout(200); ok('unknown drill link falls back to a lesson', await ev("!document.body.classList.contains('aux')"))
        await pg.goto(URL+'#s-3'); await pg.wait_for_timeout(300); ok('opening a quiz link directly shows its start screen', await ev("document.body.classList.contains('aux') && !!document.querySelector('[data-act=listen]')"))
        # ---- layout: every lesson's first question in both modes, drills, results; 320px and largest letters ----
        await pg.set_viewport_size({'width':320,'height':568}); await ev("setScale(1.6)"); over=[]
        for n in range(1,56):
            for mode in ('listen','read'):
                if not await ev(f"canQuiz({n})"): continue
                await ev(f"lessonQuiz({n},'{mode}')"); await ev("stopAll()")
                if await ev("document.documentElement.scrollWidth>innerWidth+1"): over.append((n,mode))
        for g in range(7):
            await ev(f"renderDrill({g})")
            if await ev("document.documentElement.scrollWidth>innerWidth+1"): over.append(('drill',g))
            await ev(f"drillQuiz({g})"); await ev("stopAll()")
            if await ev("document.documentElement.scrollWidth>innerWidth+1"): over.append(('drillquiz',g))
        await ev("nav('d-55')"); await pg.wait_for_timeout(100)
        ok('lesson 55 (whole sentences) offers no quiz button; a forced start returns to the lesson', await ev("!document.querySelector('[data-href=\"s-55\"]') && (lessonQuiz(55,'listen'), quiz===null && !document.body.classList.contains('aux'))"))
        ok('no sideways scroll in any quiz or drill (320px, largest letters)', not over, over)
        small=await ev("(()=>{lessonQuiz(30,'listen');stopAll();setScale(1);return [...document.querySelectorAll('.opt,.hear,.btn')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.width<44||r.height<44)}).length})()")
        ok('quiz buttons are big enough to tap', small==0, small)
        # ---- saved review list from an older version of the page ----
        await pg.set_viewport_size({'width':390,'height':844})
        await pg.evaluate("localStorage.setItem('ms2.rev', JSON.stringify({'L5:54':{id:'54',c:'L5',t:'ESKI-YOZUV',box:1,due:1},'L5:99999':{id:'99999',c:'L5',t:'x',box:0,due:1},'L77:1':{id:'1',c:'L77',t:'x',box:0,due:1},'G0:356':{id:'356',c:'G0',t:'old',f:'a',box:0,due:1},'G9:1':{id:'1',c:'G9',t:'x',f:'a',box:0,due:1},'bad':{}}))")
        await pg.reload(); await pg.wait_for_timeout(500)
        st=await pg.evaluate("({keys:Object.keys(rev).sort(), t:rev['L5:54'].t, want:pool(5).find(o=>o.id==='54').t, g:rev['G0:356'].t})")
        ok('saved mistakes from an older version: spelling refreshed, unknown entries dropped', st['keys']==['G0:356','L5:54'] and st['t']==st['want'] and st['g']=='صَ', st)
        await pg.evaluate("nav('t')"); await pg.wait_for_timeout(200)
        ok('such a refreshed mistake can be answered correctly', await pg.evaluate("quiz.qs.every(q=>q.choices.filter(c=>c.t===q.item.t).length===1)"))
        await pg.evaluate("stopAll(); localStorage.removeItem('ms2.rev')")
        # ---- rows: nothing left alone on a line; long answers use the compact size ----
        orphans=[]
        for w in (390,375,320):
            await pg.set_viewport_size({'width':w,'height':800}); await pg.wait_for_timeout(250)
            for n in range(82):
                await pg.evaluate(f"render({n})")
                r=await pg.evaluate("[...document.querySelectorAll('#body .row')].filter(r=>{const c={};[...r.children].filter(e=>!e.classList.contains('br')).forEach(e=>{const y=Math.round(e.getBoundingClientRect().top);c[y]=(c[y]||0)+1});const v=Object.values(c);return v.length>1&&v[v.length-1]===1&&v[0]>2}).length")
                if r: orphans.append((w,n,r))
        ok('no row leaves a single item alone on its last line (390/375/320px)', not orphans, orphans[:8])
        await pg.set_viewport_size({'width':390,'height':844})
        ok('reading order survives the line balancing', await pg.evaluate("(render(5),[...document.querySelectorAll('#body .row')].every(r=>{const ids=[...r.querySelectorAll('.q')].map(e=>+e.dataset.s);const pos=[...r.querySelectorAll('.q')].map(e=>{const b=e.getBoundingClientRect();return [Math.round(b.top),-b.left]});return ids.every((x,i)=>!i||ids[i-1]<x)&&pos.every((p,i)=>!i||pos[i-1][0]<p[0]||(pos[i-1][0]===p[0]&&pos[i-1][1]<p[1]))}))"))
        ok('long answer options use the compact size; short ones do not', await pg.evaluate("(lessonQuiz(51,'listen'),stopAll(),document.querySelectorAll('.opt.long').length>0) && (lessonQuiz(5,'listen'),stopAll(),document.querySelectorAll('.opt.long').length===0)"))
        mk=await pg.evaluate("[46,47].map(n=>{render(n);const m=[...document.querySelectorAll('#body .mk')];return [m.length, m.every(e=>/margin-top/.test(e.getAttribute('style'))&&getComputedStyle(e).position==='absolute'&&e.parentElement.classList.contains('tx')), m.every(e=>{const c=e.closest('.q').getBoundingClientRect(),b=e.getBoundingClientRect();return b.left>c.left-14&&b.right<c.right+14&&b.top>c.top-30&&b.bottom<c.bottom+30})]})")
        ok('small silent-letter marks (lessons 46-47) keep the source placement and stay on their word', mk==[[15,True,True],[6,True,True]], mk)
        await pg.evaluate("nav('d-5')"); await pg.locator('.foot [data-href="manbalar"]').tap(); await pg.wait_for_timeout(150)
        src=await pg.evaluate("({hash:location.hash, aux:document.body.classList.contains('aux'), h:[...document.querySelectorAll('.src h3')].map(e=>e.textContent), links:[...document.querySelectorAll('.src a')].map(a=>a.href), ok:[...document.querySelectorAll('.src a')].every(a=>a.target==='_blank'&&/noopener/.test(a.rel)&&a.href.startsWith('https://')), author:document.querySelector('.src').textContent.includes('Ahmad Hodiy Maqsudiy')})")
        ok('sources page opens from the lesson footer: 6 sections, author named, 12 outside links', src['hash']=='#manbalar' and src['aux'] and len(src['h'])==6 and len(src['links'])==12 and src['ok'] and src['author'], src)
        open(OUT+'.sources.txt','w').write('\n'.join(src['links']))
        await pg.locator('.src [data-href="d-5"]').tap(); await pg.wait_for_timeout(100)
        await pg.locator('#menuBtn').tap(); await pg.locator('#list [data-href="manbalar"]').tap(); await pg.wait_for_timeout(100)
        ok('sources page opens from the menu and returns to the lesson', await pg.evaluate("location.hash==='#manbalar' && !!document.querySelector('.src')") and await pg.evaluate("(document.querySelector('.src [data-href]').click(), cur===5 && !document.body.classList.contains('aux'))"))
        await pg.set_viewport_size({'width':320,'height':568}); await pg.evaluate("nav('manbalar')")
        ok('sources page fits a 320px screen', await pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1")); await pg.set_viewport_size({'width':390,'height':844}); await pg.evaluate("nav('d-5')")
        # ---- Madinah mushaf glyphs ----
        bad=[]; total=0
        for n in range(82):
            await pg.evaluate(f"render({n})")
            cnt=await pg.evaluate("document.querySelectorAll('.qg').length")
            if not cnt: continue
            total+=cnt
            try: await pg.wait_for_function("document.querySelectorAll('.qg:not(.qcf)').length===0", timeout=20000)
            except Exception: bad.append((n,'not switched')); continue
            r=await pg.evaluate("[...document.querySelectorAll('.qg')].filter(e=>e.textContent.replace(/\\u00A0/g,' ')!==e.dataset.g || e.style.fontFamily!=='qcf'+e.dataset.p || !document.fonts.check('20px qcf'+e.dataset.p, e.dataset.g) || e.getBoundingClientRect().width<8).length")
            hl=await pg.evaluate(f"[document.querySelectorAll('.ex .qg.hl').length, (LESSONS[{n}].x||[]).reduce((s,x)=>s+x.w.filter(w=>w[2]).length,0), document.documentElement.scrollWidth>innerWidth+1]")
            if r or hl[0]!=hl[1] or hl[2]: bad.append((n,r,hl))
        ok(f'surahs and ayah examples switch to the Madinah mushaf page glyphs in every lesson ({total} pieces), highlights kept, nothing overflows', not bad and total>900, bad[:6])
        await pg.evaluate("render(79)"); await pg.wait_for_function("document.querySelectorAll('.qg:not(.qcf)').length===0"); await pg.locator('.q.ay').first.tap(); await pg.wait_for_function("player.currentTime>0 && !player.paused", timeout=10000)
        ok('an ayah shown in mushaf glyphs still plays on tap', await pg.evaluate("player.src.endsWith('/soniy/1737.aac') && document.querySelector('.q.ay.on')!==null")); await pg.evaluate("stopAll()")
        ok('the ayah-end sign never starts a line alone', await pg.evaluate("[56,57,60,79].every(n=>{render(n);return [...document.querySelectorAll('.ayat .qg')].every(e=>/\\u00A0\\S+$/.test(e.textContent)||!/ /.test(e.dataset.g))})"))
        c2=await b.new_context(viewport={'width':390,'height':844}); p2=await c2.new_page(); e3=[]
        p2.on('pageerror', lambda e: e3.append(str(e)))
        await p2.route('**/fonts/quran/**', lambda r: r.abort())
        await p2.goto(URL+'#d-79'); await p2.wait_for_timeout(1500)
        st=await p2.evaluate("({qcf:document.querySelectorAll('.qcf').length, text:document.querySelector('.q.ay .qg').textContent})")
        await p2.evaluate("render(9)"); await p2.wait_for_timeout(500)
        ok('mushaf fonts unreachable: ordinary Uthmani text stays readable, no errors', st['qcf']==0 and 'قُلْ هُوَ' in st['text'] and await p2.evaluate("document.querySelectorAll('.ex .qg.hl').length>0 && document.querySelectorAll('.qcf').length===0") and not e3, (st,e3))
        await c2.close()
        ok('native controls follow dark mode', await pg.evaluate("getComputedStyle(document.documentElement).colorScheme.includes('dark')"))
        ok('no console/page errors', not errs, errs[:5])
        await c.close()
        # ---- sound blocked / storage blocked ----
        c=await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True); pg=await c.new_page(); e2=[]
        pg.on('pageerror', lambda e: e2.append(str(e)))
        await pg.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('denied')}})")
        await pg.route('**/mp3/soniy/**', lambda r: r.abort())
        await pg.goto(URL+'#s-6'); await pg.wait_for_timeout(300); await pg.tap('[data-act="listen"]'); await pg.wait_for_timeout(1500)
        ok('sound unreachable: message shown, quiz still usable', await pg.evaluate("document.getElementById('toast').classList.contains('show') && document.querySelectorAll('.opt').length===4"))
        await pg.evaluate(ANS_WRONG); await pg.tap('[data-act="next"]'); await pg.wait_for_timeout(100)
        ok('storage blocked: quiz and review keep working in memory', await pg.evaluate("quiz.i===1 && Object.keys(rev).length===1") and not e2, e2)
        await b.close()
    print(f"\n{sum(R)}/{len(R)} passed")
asyncio.run(main())
