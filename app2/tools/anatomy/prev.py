import sys; sys.path.insert(0,'/home/claude/anat'); from view import *; from shape import *
import colorsys
R=load(); P,H,hi=surface(R); ID,EX,t,c,a,ao,N,cav=paint(R,P); print(EX,R["G"]); np.save('/home/claude/anat/P.npy',P.astype(np.float32)); s=scene(); s.render.resolution_x=760; lights(); 
F=R['Ff']; me=bpy.data.meshes.new('m'); V=np.stack([P[:,0],-P[:,2],P[:,1]],1)/100; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3); me.update(); me.shade_smooth()
lab=ID; C=np.ones((len(P),4),np.float32); pal={0:(.45,.5,.6),60:(.75,.72,.65),61:(.7,.7,.72)}
for i in range(1,40): pal[i]=colorsys.hsv_to_rgb((i*.381)%1,.55,.75)
grey='grey' in sys.argv
for k in np.unique(lab): C[lab==k,:3]=(.42,.5,.62) if grey else pal[int(k)]
C[:,:3]=C[:,:3]*(1-t[:,None])+np.array([.8,.77,.7],np.float32)*t[:,None]; C[:,:3]*=ao[:,None]
at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',C.ravel())
m=mat('m',(1,1,1),.45); nt=m.node_tree; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='c'; nt.links.new(a.outputs[0],nt.nodes['Principled BSDF'].inputs[0]); me.materials.append(m)
o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o)
import cv2; im=[]
for y in([0,40,180,130] if "z" not in sys.argv else [200,25]): shot(s,"/home/claude/walk/q.png",y,scale=1.95 if "z" not in sys.argv else 1.0,cen=(0,0,.88 if "z" not in sys.argv else 1.25)); im.append(cv2.imread("/home/claude/walk/q.png"))
cv2.imwrite('/home/claude/walk/bp.png',np.hstack(im))
