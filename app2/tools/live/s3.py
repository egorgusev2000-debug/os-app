"""Видео -> объёмный скелет человека на каждом кадре (SAM 3D Body, ONNX, процессор). python3 s3.py ролик.mp4 t0 t1 fps выход.npz [x0 y0 x1 y1]"""
import cv2,sys,time,numpy as np,onnxruntime as ort
def crop(b):
    x0,y0,x1,y1=b; c=np.array([(x0+x1)/2,(y0+y1)/2],float); w,h=(x1-x0)*1.25,(y1-y0)*1.25
    if w>h*.75: h=w/.75
    else: w=h*.75
    return c,max(w,h)
class S3:
    def __init__(s,th=2):
        o=ort.SessionOptions(); o.intra_op_num_threads=th; o.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        s.s=ort.InferenceSession('/home/claude/sam3d/body.onnx',o,providers=['CPUExecutionProvider']); s.o=[x.name for x in s.s.get_outputs()]
    def __call__(s,rgb,box):
        H,W=rgb.shape[:2]; c,z=crop(box); k=512/z; A=np.array([[k,0,256-k*c[0]],[0,k,256-k*c[1]]],np.float32); im=cv2.warpAffine(rgb,A,(512,512),flags=cv2.INTER_LINEAR if k>.6 else cv2.INTER_AREA)
        f=float(np.hypot(W,H)); K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1]],np.float32)
        r=s.s.run(None,{'image':(im.transpose(2,0,1)[None]/255).astype(np.float32),'bbox_center':c[None].astype(np.float32),'bbox_scale':np.array([[z,z]],np.float32),'affine':A[None],'image_size':np.array([[W,H]],np.float32),'camera':K})
        return dict(zip(s.o,r))
def boxof(k2,W,H,m=.06):
    a,b=k2.min(0),k2.max(0); d=(b-a).max()*m; return [max(0,a[0]-d),max(0,a[1]-d),min(W,b[0]+d),min(H,b[1]+d)]
