import subprocess,os,re,json,base64,sys
from png import rd,wr
R='/home/claude/os-app/'; E=dict(os.environ)
def make(env,out='/home/claude/final3/body.png'):
    e=dict(E); e['MH_TARGETS']='/home/claude/body/tg'; e.update(env); r=subprocess.run(['python3',R+'tools/glb-to-engine/convert.py',R+'assets/models/makehuman-male.glb','/home/claude/body/rest.json','/home/claude/body/o.js',R+'assets/models/hair/short02',R+'assets/models/hm08-base.obj'],env=e,capture_output=True,text=True)
    if r.returncode: print(r.stdout[-500:],r.stderr[-1500:]); sys.exit(1)
    src=open('/home/claude/app/index8.html',encoding='utf8').read(); d=rd('/home/claude/body/orig.png'); n=0
    js=''.join(open('/home/claude/body/o'+s+'.js').read() for s in ('','-2','-4')); nv=int(re.search(r'"nv":(\d+)',js).group(1)); assert nv==14517,nv
    heads=[src[src.index('part %d of 4'%k):][:1500000].split('\n')[0] for k in (1,2,4)]; files=['','-2','-4']
    for h,f in zip(heads,files):
        o=open('/home/claude/body/o'+f+'.js').read()
        for k,a,l in re.findall(r'"([A-Z]+)":\{"o":(\d+),"l":(\d+)\}',h):
            m=re.search(r'"%s":"([A-Za-z0-9+/=]+)"'%k,o); x=base64.b64decode(m.group(1)); assert len(x)==int(l),(k,len(x),l); d[int(a):int(a)+int(l)]=x; n+=1
    wr(out,d); feat=re.search(r'"feat":(\{.*?\})\}\)',js); print('частей',n,'байт',len(d),r.stdout.split('\n')[0]); return feat.group(1) if feat else None
BASE="torso-vshape-incr:{v},torso-muscle-pectoral-incr:{p},torso-muscle-dorsi-incr:{d},torso-scale-horiz-incr:{h},neck-scale-horiz-incr:{n},"+",".join(f"{s}-upperarm-muscle-incr:{{a}},{s}-upperarm-shoulder-muscle-incr:{{s}},{s}-lowerarm-muscle-incr:{{f}},{s}-upperleg-muscle-incr:{{l}},{s}-lowerleg-muscle-incr:{{c}}" for s in 'rl')
if __name__=='__main__':
    q=dict(v=.6,p=.8,d=.7,h=.15,n=.5,a=.9,s=.9,f=.7,l=.8,c=.6,mus=1.0,w=.45,g=.9); q.update({a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[1:] if '=' in a}); x=[a[1:] for a in sys.argv[1:] if a[0]=='+']
    ft=make(dict(GLUTE_KEEP=str(q['g']),MH_MUSCLE=str(q['mus']),MH_WEIGHT=str(q['w']),MH_EXTRA=','.join([BASE.format(**q)]+x))); open('/home/claude/body/feat.json','w').write(ft or '')
