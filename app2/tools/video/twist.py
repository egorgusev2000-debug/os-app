import sys; sys.path.insert(0,'/home/claude/vid')
from vr import *
F=ground(retarget('14_14',29.6,38.4,30,sm=1.0)); s=F['t'][:,:,0]; print(' '.join(f"{k}:{np.degrees(np.arctan2(-s[k,2],s[k,0])):.0f}" for k in range(0,len(s),5)))
b=None
for st in range(25,110,2):
    X=crop(F,st,len(F['r'])); 
    if len(X['r'])<75: break
    e,m=best(X,45,min(140,len(X['r'])-9),8)
    if b is None or e<b[0]: b=(e,m,st)
e,m,st=b; print(b); G=loop(crop(F,st,st+m+8),8); ms=m/30*1000; G=rs(G,max(24,int(ms/1000*11))); check('twist',G); M=json.load(open('clips.json')); M['twist']=pack(G,ms); json.dump(M,open('clips.json','w')); print(ms); stick('v5',[G],yaw=-.3)
