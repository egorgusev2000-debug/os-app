import bpy,pickle,re,sys,numpy as np,math
P=pickle.load(open('/home/claude/anat/all.pkl','rb'))
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=12; s.cycles.use_denoising=False; s.render.resolution_x=640; s.render.resolution_y=1100; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.13,.15,1); return s
def mat(n,c,r=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
def add(n,v,f,m,smooth=True):
    v=np.asarray(v); me=bpy.data.meshes.new(n); me.from_pydata(np.stack([v[:,0],-v[:,2],v[:,1]],1).tolist(),[],np.asarray(f).tolist()); me.materials.append(m)
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); return o
def lights():
    for e,rot in((3.5,(50,0,35)),(1.6,(60,0,-60)),(3.0,(50,0,150)),(1.6,(60,0,-110))):
        l=bpy.data.lights.new('l','SUN'); l.energy=e; l.angle=.3; o=bpy.data.objects.new('l',l); o.rotation_euler=[math.radians(a) for a in rot]; bpy.context.collection.objects.link(o)
def shot(s,path,yaw,cen=(0,0,.88),scale=1.85,pitch=0):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=scale; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); a=math.radians(yaw)
    o.location=(cen[0]+5*math.sin(a),cen[1]-5*math.cos(a),cen[2]); o.rotation_euler=(math.pi/2,0,a); s.camera=o; s.render.filepath=path; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    s=scene(); lights(); red=mat('r',(.42,.09,.07)); wh=mat('w',(.75,.7,.62)); sk=mat('s',(.55,.4,.33)); 
    for k,(v,f) in P.items():
        if re.search('Hair|hair|Eyebrow|Lip#',k) or k.startswith('Skin'): continue
        bone='FJ3' in k or re.search('ligament|tract|tendon|alba|retinac|membrane|raphe|tarsal|Trochlea|ring',k)
        add(k,v,f,wh if bone else red)
    for y in(0,40,180,130): shot(s,'/home/claude/walk/bp%d.png'%y,y)
