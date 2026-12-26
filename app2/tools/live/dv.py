import sys,re,subprocess,urllib.parse,html,json,os
DB='dv.json'; db=json.load(open(DB)) if os.path.exists(DB) else {}
for q in sys.argv[1:]:
    e=urllib.parse.quote_plus(q); u=f'https://www.dvidshub.net/rss/{e}/?q={e}&filter%5Btype%5D=video'
    x=subprocess.run(['curl','-s','-m','40','-L',u],capture_output=True,text=True).stdout
    its=re.findall(r'<item>(.*?)</item>',x,re.S); print('==',q,len(its))
    for it in its:
        t=html.unescape(re.sub(r'<!\[CDATA\[|\]\]>','',(re.search(r'<title>(.*?)</title>',it,re.S) or [0,''])[1])).strip(); l=(re.search(r'<link>(.*?)</link>',it,re.S) or [0,''])[1]; n=(re.search(r'/video/(\d+)',l) or [0,'?'])[1]
        new=n not in db; db[n]={'t':t,'q':q,'m':re.findall(r'https?://[^"<\s]+\.mp4',it)[:6],'d':(re.search(r'duration="(\d+)"',it) or [0,''])[1]}
        if new: print('  ',n,t[:75],db[n]['d'],len(db[n]['m']))
json.dump(db,open(DB,'w'))
