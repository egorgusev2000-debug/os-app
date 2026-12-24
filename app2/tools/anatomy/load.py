import json,numpy as np
A=json.load(open('/home/claude/anat/ha/public/models/atlas.json'))
C=[open('/home/claude/anat/ha/public/models/body-%d.bin'%i,'rb').read() for i in range(15)]
def mesh(p):
    b=C[p['chunk']]
    v=np.frombuffer(b,'<f4',p['vertexCount']*3,p['positions']).reshape(-1,3)
    # index width
    n=p['indexCount']; 
    dt='<u4'
    f=np.frombuffer(b,dt,n,p['indices']).reshape(-1,3)
    return v,f.astype(np.int64)
