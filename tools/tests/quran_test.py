"""Check every ayah used in the page against a second, independent Quran text (quran.com)."""
import json, re, sys
h=open(sys.argv[1],encoding='utf-8').read()
L=json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',h,re.S).group(1).replace('<\\/','</'))
Q={v['verse_key']:v['text_uthmani'] for v in json.load(open(sys.argv[2],encoding='utf-8'))['verses']}
T=str.maketrans({"أ":"ا","إ":"ا","آ":"ا","ٱ":"ا","ؤ":"و","ئ":"ي","ى":"ي","ء":None,"ـ":None})
def bare(s): return re.sub(r'[^\u0621-\u064A\u0671]','',s).translate(T).replace('ا','')  # alif spelling varies between encodings
strip=lambda s: re.sub(r'<[^>]+>','',s)
n=bad=0
QCF=json.load(open(sys.argv[3],encoding='utf-8'))
for l in L:
    for x in l.get('x',[]):
        n+=1; key=f"{x['s']}:{x['a']}"; text=' '.join(w[1] for w in x['w'])
        if bare(text)!=bare(Q[key]): bad+=1; print('EX MISMATCH',l['id'],key,text,'|',Q[key])
        want=[w[4] for w in QCF[key] if w[0]=='word']; end=[w[4] for w in QCF[key] if w[0]=='end']
        if [w[0] for w in x['w']]!=want or [x['e'][0]]!=end or any(w[3]!=q[5] for w,q in zip(x['w'],QCF[key])): bad+=1; print('GLYPH MISMATCH',l['id'],key)
        if l['ar']:
            for w in x['w']:
                has=l['ar'] in re.sub(r'[^\u0621-\u064A\u0671]','',w[1]).translate(str.maketrans({"أ":"ا","إ":"ا","آ":"ا","ٱ":"ا","ؤ":"و","ئ":"ي","ى":"ي"}))
                if bool(w[2])!=has: print('HL WRONG',l['id'],key,w[1],w[2])
            if not any(w[2] for w in x['w']): print('NO HL',l['id'])
SUR={56:1,57:2,**{58+i:91+i for i in range(24)}}
for pid,sn in SUR.items():
    h=L[pid]['h']
    runs=re.findall(r'<span class="qg" data-p="(\d+)" data-g="([^"]*)">([^<]*)</span>',h.split('class="ayat"')[1])
    ay=[t for _,_,t in runs if t.strip()]
    nums=[int(m.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'))) for m in re.findall(r'\u06DD([٠-٩]+)',' '.join(ay))]
    exp=5 if sn==2 else sum(1 for k in Q if k.startswith(f'{sn}:'))
    if nums!=list(range(1,exp+1)): print('AYAH NUMBERING',pid,sn,nums)
    glyphs=' '.join(g for _,g,_ in runs).split(); want=[c for i in range(1,exp+1) for w in QCF[f'{sn}:{i}'] for c in w[4].split()]
    if glyphs!=want: bad+=1; print('SURAH GLYPH ORDER',sn)
    for i,a in enumerate(ay,1):
        n+=1; a=re.sub(r'\s*\u06DD[٠-٩]+\s*','',a)
        if bare(a)!=bare(Q[f'{sn}:{i}']): bad+=1; print('SURAH MISMATCH',sn,i,a,'|',Q[f'{sn}:{i}'])
print('ayahs compared:',n,'mismatches:',bad)
