import sys, concurrent.futures as cf, subprocess, collections
urls=[f'https://new.islom.uz/mp3/soniy/{i}.aac' for i in open(sys.argv[1]).read().split()]+open(sys.argv[2]).read().split()+['https://new.islom.uz/mp3/soniy/330.aac']
def head(u):
    for _ in range(3):
        r=subprocess.run(['curl','-s','-m','25','-o','/dev/null','-I','-w','%{http_code} %{content_type} %{size_download} %header{content-length}',u],capture_output=True,text=True).stdout.split()
        if r and r[0] not in ('000','429','502','503'): break
    return u,r
res=list(cf.ThreadPoolExecutor(12).map(head,urls))
c=collections.Counter(r[0] if r else 'none' for _,r in res); print('checked',len(res),dict(c))
print('types',dict(collections.Counter(r[1] for _,r in res if r and len(r)>1)))
bad=[(u,r) for u,r in res if not r or r[0]!='200' or int(r[-1] or 0)<500]; print('BAD:',bad[:20])
print('330:',[r for u,r in res if u.endswith('/330.aac')])
