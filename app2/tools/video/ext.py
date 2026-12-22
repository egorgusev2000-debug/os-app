"""Человек на видео -> 33 точки тела в объёме на каждый кадр (MediaPipe Pose, тяжёлая модель)."""
import cv2,sys,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision; from mediapipe.tasks.python.core.base_options import BaseOptions
def det(mode): return vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path='pose.task'),running_mode=mode,min_pose_detection_confidence=.4,min_tracking_confidence=.6))
for i in sys.argv[1:]:
    c=cv2.VideoCapture(f'mp4/{i}.mp4'); n=int(c.get(7)); fps=c.get(5); fr=[]
    while 1:
        ok,m=c.read()
        if not ok: break
        fr.append(cv2.cvtColor(m,cv2.COLOR_BGR2RGB))
    H,W=fr[0].shape[:2]; d=det(vision.RunningMode.IMAGE); bb=[]
    for k in range(0,len(fr),15):
        r=d.detect(mp.Image(mp.ImageFormat.SRGB,fr[k]))
        if r.pose_landmarks: p=np.array([[q.x*W,q.y*H] for q in r.pose_landmarks[0]]); bb.append([k,*p.min(0),*p.max(0)])
    bb=np.array(bb); x0,y0=bb[:,1:3].min(0)-45; x1,y1=bb[:,3:5].max(0)+45; x0,y0,x1,y1=[int(v) for v in(max(0,x0),max(0,y0),min(W,x1),min(H,y1))]
    s=720/max(y1-y0,x1-x0); d=det(vision.RunningMode.VIDEO); L=[];P=[];V=[]
    for k,m in enumerate(fr):
        q=cv2.resize(m[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); r=d.detect_for_video(mp.Image(mp.ImageFormat.SRGB,np.ascontiguousarray(q)),int(k*1000/fps))
        if r.pose_world_landmarks: w=r.pose_world_landmarks[0]; a=r.pose_landmarks[0]; L.append([[t.x,-t.y,-t.z] for t in w]); V.append([t.visibility for t in w]); P.append([[t.x*(x1-x0)+x0,t.y*(y1-y0)+y0] for t in a])
        else: L.append(L[-1] if L else np.zeros((33,3))); V.append(np.zeros(33)); P.append(P[-1] if P else np.zeros((33,2)))
    np.savez(f'{i}.npz',L=np.array(L),V=np.array(V),P=np.array(P),fps=fps); print(i,len(L),'видимость',round(float(np.mean(V)),2),(x0,y0,x1,y1),flush=True)
