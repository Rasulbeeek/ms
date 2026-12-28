"""Reading-direction review. Usage: python3 -I order_test.py book.json out.html"""
import json, re, sys, unicodedata, collections
from bs4 import BeautifulSoup
book=json.load(open(sys.argv[1],encoding='utf-8'))['data']
h=open(sys.argv[2],encoding='utf-8').read()
L=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',h,re.S).group(1).replace('<\\/','</'))
def clusters(t):
    out=[]
    for ch in t:
        if unicodedata.combining(ch) and out: out[-1]+=ch
        else: out.append(ch)
    return out
SUK='\u0652'; TAN='\u064b\u064c\u064d'
def words(t): return [w for w in re.split(r'[\s\-–=().,]+',t) if w]
before=collections.Counter(); after=collections.Counter(); changed=collections.Counter(); bad=[]
for p in book['pages'][:55]:
    src=BeautifulSoup(p['description'],'html.parser'); out=BeautifulSoup(L[p['id']]['h'],'html.parser')
    S={int(e['id']):(e.get_text(), e.find_parent(class_='right_to_arabic') is not None) for e in src.find_all(class_='qplay') if e.get('id')}
    for e in out.find_all(class_='q'):
        i=int(e['data-s']); t=e.get_text().replace('\xa0',' ').strip()
        if i in S:
            st,rta=S[i]; st=st.replace('\xa0',' ').strip()
            exp=st if rta else ''.join(reversed(clusters(st)))
            exp=exp.translate(str.maketrans('()',')(')) if not rta else exp
            exp=re.sub(r'^(ا[\u064B-\u0652]*) (?=[^\s\-–]+$)',r'\1',exp)
            if i in (1362,1363,1340):   # madda / small alif written onto their letter instead of floating beside the word
                strip=lambda x: re.sub('[\u06E4\u0656\\s]','',x)
                if strip(exp)!=strip(t) or not re.search('\u0670\u06E4|\u0639\u0656',t): bad.append((p['id'],i,st,t))
                continue
            nf=lambda x: re.sub(r'\s+',' ',unicodedata.normalize('NFKC',x).replace('\u200d',''))   # letter shapes: fixed-form characters in the source, joiners in the page
            if not re.search('[\u0400-\u04FF]',t) and nf(exp)!=nf(t): bad.append((p['id'],i,st,t))
            if not rta and len(clusters(st))>1: changed[p['id']]+=1
            for w in words(st):
                c=clusters(w)
                if len(c)>1 and SUK in c[0]: before[p['id']]+=1
        for w in words(t):
            c=clusters(w)
            if len(c)>1 and SUK in c[0]: after[p['id']]+=1; print('  starts with sukun:',p['id'],i,t)
            if len(c)>1 and any(x in ''.join(c[:-2]) for x in TAN): print('  tanwin not at word end:',p['id'],i,t)
print('items differing from expected reading order:',len(bad),bad[:5])
print('multi-letter items put into reading order, per lesson:',dict(changed))
print('words starting with sukun — in source order:',sum(before.values()),'| in the page now:',sum(after.values()))
for n in (2,3,4,5,6,7,8,10,12,17):
    out=BeautifulSoup(L[n]['h'],'html.parser')
    print(n, ' | '.join(' '.join(e.get_text() for e in r.find_all(['span'])) for r in out.find_all(class_='row'))[:330])
