"""Compare the built page with the source dump. Usage: python3 -I data_test.py book.json out.html"""
import json, re, sys, collections
from bs4 import BeautifulSoup
book=json.load(open(sys.argv[1],encoding='utf-8'))['data']
h=open(sys.argv[2],encoding='utf-8').read()
L=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',h,re.S).group(1).replace('<\\/','</'))
norm=lambda s: re.sub(r'\s+',' ',s.replace('\xa0',' ')).strip()
fails=[]; allids=[]; order_exc=[]; nq=0
for p in book['pages']:
    src=BeautifulSoup(p['description'],'html.parser'); out=BeautifulSoup(L[p['id']]['h'],'html.parser')
    s_q=sorted((int(e['id']),norm(e.get_text())) for e in src.find_all(class_='qplay') if e.get('id'))
    o_q=sorted((int(e['data-s']),norm(e.get_text())) for e in out.find_all(class_='q'))
    nq+=len(o_q); allids+= [i for i,_ in o_q]
    if p['id']==18: s_q=sorted(s_q+[(330,'ﺜِ')])  # typed without its span in the source; restored on purpose
    if [i for i,_ in s_q]!=[i for i,_ in o_q]: fails.append((p['id'],'ids differ'))
    if p['id']<56:
        # item wording and reading order are checked by order_test.py
        for e in src.find_all(class_='m_soniy_b'): e.decompose()
        cyr=lambda t: collections.Counter(w for w in norm(t).split() if re.search('[\u0400-\u04FF]',w)); a=cyr(src.get_text(' ')); b=cyr(out.get_text(' '))
        if a!=b: fails.append((p['id'],'text tokens differ',list((a-b).items())[:5],list((b-a).items())[:5]))
        for r in out.find_all(class_='row'):
            ids=[int(e['data-s']) for e in r.find_all(class_='q')]
            if ids!=sorted(ids): order_exc.append((p['id'],ids[:6]))
    if (p.get('audio') or None)!=L[p['id']].get('au'): fails.append((p['id'],'lesson audio differs'))
    if p['title'].strip()!=L[p['id']]['t']: fails.append((p['id'],'title'))
dup=[i for i,c in collections.Counter(allids).items() if c>1]
print('tappable items:',nq,'unique ids:',len(set(allids)),'duplicate ids:',dup)
print('rows not in ascending order:',order_exc)
print('FAILS:',len(fails)); [print('  ',f) for f in fails[:20]]
open(sys.argv[2]+'.ids.txt','w').write('\n'.join(map(str,sorted(set(allids)))))
open(sys.argv[2]+'.pages.txt','w').write('\n'.join(l['au'] for l in L if l.get('au')))
