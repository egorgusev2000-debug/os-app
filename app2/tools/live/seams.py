import json,base64,numpy as np,sys
from scipy.spatial.transform import Rotation as Ro
from specs import SPEC
C=json.load(open('/home/claude/fit/clips_live.json'))
for k in C:
    if k not in SPEC: continue
    c=C[k]; n=c['n']; v=np.frombuffer(base64.b64decode(c['d']),'<i2').reshape(n,-1).astype(float); q=v[:,:68].reshape(n,17,4)/32000; r=v[:,68:71]/100
    A=np.array([(Ro.from_quat(q[:,j]).inv()*Ro.from_quat(np.roll(q[:,j],-1,0))).magnitude()*57.3 for j in range(17)]); dr=np.linalg.norm(np.roll(r,-1,0)-r,axis=1); jr=np.abs(np.roll(A,-1,1)-A).max()
    fl='  <<<' if jr>6 or A[:,-1].max()>1.5*np.percentile(A.max(0),90)+1 else ''
    print(f"{k:20s} {c['ms']/1000:5.1f}с макс {A.max():5.1f} шов {A[:,-1].max():4.1f} рывок {jr:4.1f} корень {dr.max():4.1f}/{dr[-1]:.1f}{fl}")
