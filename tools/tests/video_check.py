"""Every linked video must exist on YouTube, belong to the qori's channel, be embeddable, and carry the title we show."""
import sys, json, subprocess, concurrent.futures as cf, urllib.parse
rows=[l.rstrip('\n').split('\t') for l in open(sys.argv[1],encoding='utf-8')]
def chk(r):
    vid,short,title=r
    u='https://www.youtube.com/oembed?format=json&url='+urllib.parse.quote(f'https://www.youtube.com/watch?v={vid}')
    for _ in range(3):
        out=subprocess.run(['curl','-s','-m','25','-w','\n%{http_code}',u],capture_output=True,text=True).stdout
        body,code=out.rsplit('\n',1)
        if code=='200': break
    if code!='200': return (vid,title,'HTTP '+code)
    j=json.loads(body)
    if 'jahongir' not in j.get('author_url','').lower(): return (vid,title,'other channel: '+j.get('author_name',''))
    if 'iframe' not in j.get('html',''): return (vid,title,'no embed code')
    core=title.split(' harfi')[0].split('|')[0].strip()[:12]
    if core.lower() not in j['title'].lower().replace('ʼ',"'"): return (vid,title,'title now: '+j['title'])
    return None
res=list(cf.ThreadPoolExecutor(8).map(chk,rows)); bad=[r for r in res if r]
print('videos checked on YouTube:',len(rows),'| problems:',len(bad)); [print('  ',b) for b in bad[:10]]
