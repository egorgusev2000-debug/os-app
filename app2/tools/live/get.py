import re,subprocess,os,sys,json
from concurrent.futures import ThreadPoolExecutor
T='/home/claude/src/dvid/'
def g(i):
    f=T+i+'.mp4'
    if os.path.exists(f) and os.path.getsize(f)>1e5: return i,'есть'
    h=subprocess.run(['curl','-s','-m','40','-L','https://www.dvidshub.net/video/'+i],capture_output=True,text=True).stdout
    m=sorted(set(re.findall(r'https?://[^"\s]*\.mp4',h))); pd='PUBLIC DOMAIN' in h.upper()
    if not m or not pd: return i,'нет ссылки' if pd else 'не общественное достояние'
    m1=[x for x in m if '1024x576' in x] or m
    subprocess.run(['curl','-s','-m','280','-o',f,m1[0]]); return i,round(os.path.getsize(f)/1e6,1)
with ThreadPoolExecutor(3) as p: print(list(p.map(g,sys.argv[1:])))
