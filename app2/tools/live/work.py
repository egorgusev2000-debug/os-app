"""очередь: python3 work.py  (читает jobs.txt: имя ролик t0 t1 fps [x0 y0 x1 y1 в долях кадра])"""
import os,sys,time; from s3 import *
o=ort.SessionOptions(); o.intra_op_num_threads=2; m=S3.__new__(S3); m.s=ort.InferenceSession('/home/claude/sam3d/body_q8.onnx',o,providers=['CPUExecutionProvider']); m.o=[x.name for x in m.s.get_outputs()]
KEEP=('keypoints_3d','keypoints_2d','joint_coords','joint_rotations','cam_t')
while True:
    todo=[l.split() for l in open('jobs.txt') if l.strip() and l[0]!='#']; todo=[j for j in todo if not os.path.exists(f'out/{j[0]}.npz')]
    if not todo:
        if os.path.exists('stop'): break
        time.sleep(3); continue
    j=todo[0]; t0,t1,fps=map(float,j[2:5]); src=j[1] if '/' in j[1] else f'/home/claude/src/dvid/{j[1]}.mp4'
    if not os.path.exists(src): src=f'/home/claude/vid/mp4/{j[1]}.mp4'
    c=cv2.VideoCapture(src); W,H=int(c.get(3)),int(c.get(4)); b=[float(x)*(W if k%2==0 else H) for k,x in enumerate(j[5:9])] if len(j)>5 else [W*.03,H*.03,W*.97,H*.97]
    R={k:[] for k in KEEP}; n=int(round((t1-t0)*fps))+1; T=time.time(); F=c.get(5); cur=int(t0*F); c.set(cv2.CAP_PROP_POS_FRAMES,cur); f=None
    for i in range(n):
        want=int(round((t0+i/fps)*F))
        while cur<=want: ok,g=c.read(); cur+=1; f=g if ok else f
        rgb=cv2.cvtColor(f,cv2.COLOR_BGR2RGB)
        for it in range(3 if i==0 else 1): r=m(rgb,b); b=boxof(r['keypoints_2d'][0],W,H)
        for k in KEEP: R[k].append(r[k][0].astype(np.float32))
    np.savez_compressed(f'out/{j[0]}.npz',fps=fps,t0=t0,W=W,H=H,src=src,**{k:np.array(v) for k,v in R.items()}); print(j[0],n,'кадров',round(time.time()-T),'с',flush=True)
