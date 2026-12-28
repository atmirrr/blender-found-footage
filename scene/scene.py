# scene.py: the first test. Inside the taxi, the driver and three passengers, a fare that changes hands. Not in the film any more, but the driver and the people in the pulled-over taxi come from here. Out: a7.blend
import bpy,math,random,os,sys
import numpy as np
from mathutils import Vector,Matrix,Euler,noise
random.seed(7); np.random.seed(7)
HERE=os.getcwd(); FPS=15; DUR=10.5; N=int(FPS*DUR)
bpy.ops.wm.open_mainfile(filepath=HERE+'/../car/Peykan.blend')
S=bpy.context.scene; S.render.fps=FPS; S.frame_start=1; S.frame_end=N
D=bpy.data; upd=lambda:bpy.context.view_layer.update()
F=lambda t:1+t*FPS
# ---- clear studio
for c in list(D.collections):
    if c.name.startswith('STUDIO') or c.name=='CAMERAS':
        for o in list(c.objects): D.objects.remove(o,do_unlink=True)
for o in list(D.objects):
    if o.type in('LIGHT','CAMERA'): D.objects.remove(o,do_unlink=True)
col=D.collections.new('FILM'); S.collection.children.link(col)
def add(name,data,loc=(0,0,0),rot=(0,0,0),parent=None):
    o=D.objects.new(name,data); col.objects.link(o); o.location=loc; o.rotation_euler=rot
    if parent: o.parent=parent
    return o
def mat(name,color=(.5,.5,.5),rough=.6,metal=0,emit=0,ecol=None,sss=0,bump=None,vary=0):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*(ecol or color),1); b.inputs['Emission Strength'].default_value=emit
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.012,.005,.003); b.inputs['Subsurface Scale'].default_value=1
    if bump or vary:
        tc=nt.nodes.new('ShaderNodeTexCoord'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=(bump or (30,.1))[0]; ns.inputs['Detail'].default_value=6
        nt.links.new(tc.outputs['Object'],ns.inputs['Vector'])
        if bump:
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump[1]; bp.inputs['Distance'].default_value=bump[2]
            nt.links.new(ns.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
        if vary:
            mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*[c*(1-vary) for c in color],1); mx.inputs[7].default_value=(*[min(1,c*(1+vary)) for c in color],1)
            nt.links.new(ns.outputs['Fac'],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    return m
# ---- glass: see-through, faint reflection, breath haze
g=[m for m in D.materials if m.name.startswith('12 ')][0]; nt=g.node_tree; nt.nodes.clear()
o_=nt.nodes.new('ShaderNodeOutputMaterial'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.9,.93,.92,1)
gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03
fr=nt.nodes.new('ShaderNodeMixShader'); fr.inputs[0].default_value=.07
df=nt.nodes.new('ShaderNodeBsdfTranslucent'); df.inputs[0].default_value=(.8,.85,.9,1)
hz=nt.nodes.new('ShaderNodeMixShader'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=5; rp=nt.nodes.new('ShaderNodeMapRange'); rp.inputs[1].default_value=.42; rp.inputs[2].default_value=.8; rp.inputs[4].default_value=.22
nt.links.new(ns.outputs['Fac'],rp.inputs[0]); nt.links.new(rp.outputs[0],hz.inputs[0])
nt.links.new(tr.outputs[0],fr.inputs[1]); nt.links.new(gl.outputs[0],fr.inputs[2]); nt.links.new(fr.outputs[0],hz.inputs[1]); nt.links.new(df.outputs[0],hz.inputs[2]); nt.links.new(hz.outputs[0],o_.inputs[0])
for m in D.materials:
    if m.name.startswith('23 ') and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.2,1); b.inputs['Emission Strength'].default_value=1.6
# ---- world
w=S.world or D.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes.clear()
bg=w.node_tree.nodes.new('ShaderNodeBackground'); wo=w.node_tree.nodes.new('ShaderNodeOutputWorld'); bg.inputs[0].default_value=(.25,.4,.7,1); bg.inputs[1].default_value=.004; w.node_tree.links.new(bg.outputs[0],wo.inputs[0])
# ---- fog
fm=D.materials.new('Fog'); fm.use_nodes=True; nt=fm.node_tree; nt.nodes.clear(); oo=nt.nodes.new('ShaderNodeOutputMaterial'); vs=nt.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Color'].default_value=(.95,.97,1,1); vs.inputs['Density'].default_value=.075; vs.inputs['Anisotropy'].default_value=.45; nt.links.new(vs.outputs[0],oo.inputs['Volume'])
def box(name,a,b,m):
    me=D.meshes.new(name); x0,y0,z0=a;x1,y1,z1=b
    me.from_pydata([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(m); return add(name,me)
box('fog front',(-70,-22,-.5),(-.95,22,9),fm); box('fog rear',(1.5,-22,-.5),(25,22,9),fm); box('fog left',(-.949,-22,-.5),(1.499,-.75,9),fm); box('fog right',(-.949,.75,-.5),(1.499,22,9),fm)
# ---- moving road
V=8.0; env=add('ROAD (moves)',None)
env.location=(0,0,0); env.keyframe_insert('location',frame=1); env.location=(V*DUR,0,0); env.keyframe_insert('location',frame=N+1)
def acts(o):
    a=o.animation_data.action
    return [fc for L in a.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]
for fc in acts(env):
    for k in fc.keyframe_points: k.interpolation='LINEAR'
asph=mat('Wet asphalt',(.035,.036,.04),.32,bump=(60,.5,.01),vary=.5); white=mat('Road paint',(.75,.73,.65),.5,vary=.25)
me=D.meshes.new('road'); me.from_pydata([(-170,-6,0),(40,-6,0),(40,5,0),(-170,5,0)],[],[(0,1,2,3)]); me.materials.append(asph); add('road',me,parent=env)
def strip(y,x0,x1,wd): 
    me=D.meshes.new('l'); me.from_pydata([(x0,y-wd,.004),(x1,y-wd,.004),(x1,y+wd,.004),(x0,y+wd,.004)],[],[(0,1,2,3)]); me.materials.append(white); add('line',me,parent=env)
for i in range(34): strip(-1.75,-165+i*6,-162+i*6,.06)
strip(1.95,-170,40,.06); strip(-5.3,-170,40,.06)
# rock wall on the right, guard rail and trees on the left
nx,nz=520,18; vv=[];ff=[]
for i in range(nx):
    for j in range(nz):
        x=-170+i*.4; z=j*.4; p=Vector((x*.35,z*.5,3)); d=noise.fractal(p,1,2,5)*1.0; vv.append((x,3.6+z*.25+d,z-.2))
for i in range(nx-1):
    for j in range(nz-1): a=i*nz+j; ff.append((a,a+nz,a+nz+1,a+1))
me=D.meshes.new('rock'); me.from_pydata(vv,[],ff); me.materials.append(mat('Rock',(.16,.14,.12),.8,bump=(6,.9,.12),vary=.5)); add('rock',me,parent=env)
steel=mat('Rail',(.45,.46,.47),.45,.8,vary=.3); refl=mat('Reflector',(1,.25,.05),.3,emit=1.2)
me=D.meshes.new('rail'); prof=[(-5.7,.45),(-5.63,.52),(-5.7,.6),(-5.63,.68),(-5.7,.75)]
me.from_pydata([(x,y,z) for x in(-170,40) for y,z in prof],[],[(k,k+5,k+6,k+1) for k in range(4)]); me.materials.append(steel); add('rail',me,parent=env)
for i in range(52): 
    b=box('post',(-168+i*4-.05,-5.85,0),(-168+i*4+.05,-5.72,.78),steel); b.parent=env
    if i%2==0: r=box('refl',(-168+i*4-.03,-5.62,.58),(-168+i*4+.03,-5.60,.66),refl); r.parent=env
bark=mat('Bark',(.09,.07,.055),.9,bump=(12,.8,.03))
for i in range(60):
    x=-165+random.random()*200; y=-7-random.random()*7; h=6+random.random()*4; bpts=[(x,y,-.5)]
    cu=D.curves.new('tree','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=2
    def limb(p,d,r,L,n=6):
        s=cu.splines.new('POLY'); s.points.add(n-1); q=Vector(p)
        for k in range(n):
            s.points[k].co=(*q,1); s.points[k].radius=r*(1-k/n*.8); d=(d+Vector((random.gauss(0,.13),random.gauss(0,.13),random.gauss(.03,.05)))).normalized(); q=q+d*L/n
        return q
    limb((x,y,-.5),Vector((0,0,1)),.13+random.random()*.12,h,9)
    for k in range(7): limb((x,y,1.5+k*.7),Vector((random.gauss(0,1),random.gauss(0,1),.7)).normalized(),.035,1.8+random.random())
    cu.materials.append(bark); add('tree',cu,parent=env)
# ---- lights
def spot(name,loc,dirn,col_,p,size,parent=None,r=.05):
    l=D.lights.new(name,'SPOT'); l.color=col_; l.energy=p; l.spot_size=math.radians(size); l.spot_blend=.9; l.shadow_soft_size=r
    o=add(name,l,loc,parent=parent); o.rotation_euler=Vector(dirn).to_track_quat('-Z','Y').to_euler(); return o
for y in(-.6,.6): spot('headlamp',(-2.25,y,.66),(-1,0,-.05),(1,.8,.5),900,62)
for y in(-.53,.53): spot('tail',(2.16,y,.7),(1,0,.02),(1,.03,.01),45,150)
# oncoming car, sweeps the cabin just before the dome light comes on
onc=add('ONCOMING',None); em=mat('oncoming lamp',(1,.95,.8),emit=60)
for t,x in((0,-46),(2.0,-1.5),(3.4,30)): onc.location=(x,-3.7,0); onc.keyframe_insert('location',frame=F(t))
for fc in acts(onc):
    for k in fc.keyframe_points: k.interpolation='LINEAR'
for y in(-.6,.6):
    spot('onc',(0,y,.7),(1,0.03,.03),(1,.93,.78),700,75,onc)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.08,segments=16,ring_count=8); s=bpy.context.object; s.name='onc lamp'; s.data.materials.append(em); s.parent=onc; s.location=(-.1,y,.7)
# dome light
dm=mat('Dome lens',(1,.8,.55),emit=1); dl=None; bpy.ops.mesh.primitive_cylinder_add(radius=.034,depth=.014,vertices=40,location=(.22,0,1.318)); bpy.context.object.data.materials.append(dm); bpy.ops.mesh.primitive_torus_add(major_radius=.037,minor_radius=.004,location=(.22,0,1.316)); bpy.context.object.data.materials.append(steel)
l=D.lights.new('dome','AREA'); l.shape='DISK'; l.size=.1; l.color=(1,.67,.36); dome=add('dome',l,(.22,0,1.302))
es=dm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
TD=2.35
for t,v in((0,0),(TD,0),(TD+1/FPS,1),(DUR,1)):
    l.energy=3.4*v; l.keyframe_insert('energy',frame=round(F(t))); es.default_value=.02+7*v; es.keyframe_insert('default_value',frame=round(F(t)))
dash=D.lights.new('dash glow','AREA'); dash.size=.25; dash.energy=.10; dash.color=(1,.6,.25); add('dash glow',dash,(-.40,-.34,.9),(0,math.radians(-115),0))
# ---- people
with D.libraries.load(HERE+'/person.blend') as (a,b): pass
HAIR=mat('Hair',(.012,.009,.007),.45); GREY=mat('Grey hair',(.055,.05,.046),.5)
EYE=mat('Eye',(.5,.46,.42),.12); nt=EYE.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); nr=nt.nodes.new('ShaderNodeVectorMath'); nr.operation='NORMALIZE'; dt=nt.nodes.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=(0,-1,-.06)
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation='LINEAR'; E_=cr.color_ramp.elements; E_[0].position=.875; E_[0].color=(.46,.41,.37,1); E_[1].position=.9; E_[1].color=(.035,.018,.01,1); q_=E_.new(.968); q_.color=(.06,.03,.015,1); q_=E_.new(.975); q_.color=(.001,.001,.001,1)
nt.links.new(tc.outputs['Object'],nr.inputs[0]); nt.links.new(nr.outputs[0],dt.inputs[0]); nt.links.new(dt.outputs['Value'],cr.inputs[0]); nt.links.new(cr.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def person(name,pel,recl,scale,skin,jacket,neck=False,trouser=(.03,.03,.04),yaw=0,hair='short',grey=False,stache=False,beard=False,beanie=None,fold=.012,blen=.007):
    with D.libraries.load(HERE+'/person.blend') as (a,b): b.objects=['body','eyeL','eyeR','rig']
    body,eL,eR,rig=b.objects
    for o in b.objects: col.objects.link(o); o.name=name+' '+o.name.split('.')[0]
    rig.matrix_world=Matrix.Translation(pel)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(recl),4,'Y')@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation((0,0,-.88))
    rig.hide_render=True; upd()
    vs0=body.data.vertices
    body.data.materials.clear(); body.data.materials.append(skin)
    for p in body.data.polygons: p.use_smooth=True
    for e in(eL,eR):
        e.data.materials.clear(); e.data.materials.append(EYE)
        for p in e.data.polygons: p.use_smooth=True
    if name=='Driver':
        pr=sorted([(round(v.co.z,4),round(v.co.y,4)) for v in vs0 if abs(v.co.x)<.004 and 1.46<v.co.z<1.6 and v.co.y<-.06]); print('PROFILE',pr)
    # clothes = shells cut from the body
    gn={g.index:g.name for g in body.vertex_groups}; vs=body.data.vertices
    for m_ in D.materials:
        if m_.name.startswith('15 ') and 'Principled BSDF' in (m_.node_tree.nodes if m_.node_tree else {}): m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.02,.021,1)
    dom=[gn[max(v.groups,key=lambda q:q.weight).group] if v.groups else '' for v in vs]
    fa=rig.data.bones['farm.L']; 
    def cloth(nm,keep,puff,m,fo,smooth=0,cut=None):
        o=body.copy(); o.data=body.data.copy(); o.name=name+' '+nm; col.objects.link(o)
        for md in list(o.modifiers):
            if md.type=='MULTIRES': o.modifiers.remove(md)
        import bmesh
        bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.normal_update()
        for _ in range(smooth): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.normal_update()
        nrm=[v.normal.copy() for v in bm.verts]
        for v in bm.verts:
            c=v.co.copy(); n1=noise.fractal(c*9+Vector((sum(map(ord,name))%50,0,0)),1,2,3); v.co=c+nrm[v.index]*(puff+puff*.5*n1)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(v.index)],context='VERTS')
        for z_,up in(cut or []): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z_),plane_no=(0,.25*up,up),clear_outer=True)
        bm.to_mesh(o.data); bm.free()
        o.data.materials.clear(); o.data.materials.append(m)
        ss=o.modifiers.new('ss','SUBSURF'); ss.levels=ss.render_levels=2
        tx=D.textures.new(nm,'CLOUDS'); tx.noise_scale=.07; tx.noise_depth=3
        dp=o.modifiers.new('folds','DISPLACE'); dp.texture=tx; dp.strength=fo; dp.mid_level=.5; dp.texture_coords='LOCAL'
        so=o.modifiers.new('thick','SOLIDIFY'); so.thickness=.005; so.offset=1
        return o
    top={'spine','chest','clav.L','clav.R','uarm.L','uarm.R','farm.L','farm.R','pelvis'}
    if neck: top.add('neck')
    def ktop(i):
        z=vs[i].co.z; 
        if dom[i].startswith('farm'): return z>.895
        if dom[i]=='pelvis': return z>.86
        if dom[i] in('neck','head'): return neck and z<1.475
        return (dom[i] in top or dom[i]=='neck') and z<(1.51 if neck else 1.485)
    cloth('jacket',ktop,.030,jacket,fold*1.7,14,[(1.462 if neck else 1.437,1)])
    if not neck:
        cloth('collar',lambda i:dom[i] in('neck','chest','clav.L','clav.R') and 1.37<vs[i].co.z<1.49 and abs(vs[i].co.x)<.10,.026,jacket,.004,3,[(1.446,1),(1.40,-1)])
        cloth('shirt',lambda i:dom[i] in('neck','chest','clav.L','clav.R') and 1.36<vs[i].co.z<1.49 and abs(vs[i].co.x)<.09,.010,mat(name+' shirt',(.42,.40,.36),.8),.001,1,[(1.452,1)])
    cloth('trousers',lambda i:dom[i] in('pelvis','thigh.L','thigh.R','shin.L','shin.R') and vs[i].co.z<1.0,.012,mat(name+' trousers',trouser,.85,bump=(300,.3,.002)),fold*.8)
    if beanie: cloth('beanie',lambda i:dom[i]=='head' and vs[i].co.z>1.612+(.012 if vs[i].co.y<-.05 else -.02 if vs[i].co.y>.02 else 0),.010,beanie,.004)
    # legs
    aim(rig,'thigh.L',(-1,-.12,.05)); aim(rig,'thigh.R',(-1,.12,.05)); aim(rig,'shin.L',(-.25,0,-1)); aim(rig,'shin.R',(-.25,0,-1))
    for s in 'LR':
        for f in('index','middle','ring','pinky'):
            for k in(1,2,3): curl(rig,f'{f}{k}.{s}',18+random.random()*8)
        curl(rig,'thumb2.'+s,12)
    # hair, brows, moustache as real strands, sampled on the rest face and carried to the pose
    def strands(nm,test,n,L,rad,m,down=0,spread=.35):
        rig.data.pose_position='REST'; upd(); dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); mr=ev.to_mesh(); mr.calc_loop_triangles()
        R=np.empty(len(mr.vertices)*3,np.float32); mr.vertices.foreach_get('co',R); R=R.reshape(-1,3).copy(); T=np.array([t.vertices[:] for t in mr.loop_triangles]); ev.to_mesh_clear()
        c=R[T].mean(1); T=T[(c[:,2]>1.44)&(np.abs(c[:,0])<.12)]; want=n; n=max(want*30,400000)
        A=np.linalg.norm(np.cross(R[T[:,1]]-R[T[:,0]],R[T[:,2]]-R[T[:,0]]),axis=1); pick=np.random.choice(len(T),n,p=A/A.sum()); u=np.random.rand(n,2); fl=u.sum(1)>1; u[fl]=1-u[fl]
        a,b_,c_=(R[T[pick,k]] for k in range(3)); P=a+(b_-a)*u[:,:1]+(c_-a)*u[:,1:]; Nn=np.cross(b_-a,c_-a); Nn/=np.linalg.norm(Nn,axis=1)[:,None]+1e-9
        rig.data.pose_position='POSE'; upd()
        k=np.array([test(*q) for q in P.tolist()]); P=P[k][:want]; Nn=Nn[k][:want]; n=len(P); print('STRANDS',name,nm,n)
        d=Nn*(1-down)+np.array([0,.25,-.9])*down+np.random.normal(0,spread,(n,3))*.5; d/=np.linalg.norm(d,axis=1)[:,None]
        ln=L*(.6+.6*np.random.rand(n))[:,None]; pts=np.stack([P-Nn*.001,P+d*ln*.5,P+d*ln+np.array([0,.2,-.6])*ln*.3],1).reshape(-1,3)
        hc=D.hair_curves.new(name+nm); hc.add_curves([3]*n); hc.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
        ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.array([rad,rad*.8,rad*.2],np.float32),n)); hc.materials.append(m)
        o=add(name+' '+nm,hc); hb=rig.pose.bones['head']; o.parent=rig; o.parent_type='BONE'; o.parent_bone='head'
        rest=rig.data.bones['head'].matrix_local; o.matrix_parent_inverse=(Matrix.Translation((0,rig.data.bones['head'].length,0))).inverted()@rest.inverted(); return o
    hm=GREY if grey else HAIR
    scalp=lambda x,y,z: (abs(x)<.0745 or z>1.605) and z>(1.637-.10*max(0,abs(x)-.035) if y<-.085 else 1.637-(y+.085)*1.6 if y<-.045 else 1.545 if y<-.022 else 1.587 if y<.012 else 1.565-(y-.012)*1.6 if y<.04 else 1.515)
    if hair and not beanie: strands('hair',scalp,36000,.017,.00021,hm,.5,.25)
    if beanie: strands('hair',lambda x,y,z:y>.0 and 1.51<z<1.61,4000,.015,.00016,hm,.4)
    strands('brows',lambda x,y,z:y<-.09 and 1.588<z<1.600 and .012<abs(x)<.052,900,.007,.00012,hm,.35,.5)
    if stache: strands('moustache',lambda x,y,z:y<-.085 and 1.5135-.28*max(0,abs(x)-.012)<z<1.5315-.34*max(0,abs(x)-.010) and abs(x)<.041,10000,.011,.00021,hm,.8,.2)
    if beard: strands('beard',lambda x,y,z:y<-.03 and 1.455<z<(1.535 if abs(x)>.03 else 1.507 if z<1.507 else 1.0) and abs(x)<.085,9000,blen,.00013,hm,.4,.5)
    return rig
def aim(rig,b,d):
    pb=rig.pose.bones[b]; d=(rig.matrix_world.to_3x3().inverted()@Vector(d)).normalized(); M=pb.matrix.copy(); q=M.col[1].to_3d().normalized().rotation_difference(d); h=M.translation.copy()
    pb.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@M; upd()
def curl(rig,b,a,z=0,frame=None):
    pb=rig.pose.bones[b]; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(a),0,math.radians(z))
    if frame: pb.keyframe_insert('rotation_euler',frame=frame)
def handmat(loc,fd,pn):
    y=Vector(fd).normalized(); z=Vector(pn); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); return Matrix.Translation(loc)@Matrix((x,y,z)).transposed().to_4x4()
def ik(rig,s,keys):
    t=add(rig.name+' hand '+s,None); t.empty_display_size=.03; t.rotation_mode='QUATERNION'; prev=None
    for tm,loc,fd,pn in keys:
        M=handmat(loc,fd,pn); q=M.to_quaternion()
        if prev and prev.dot(q)<0: q.negate()
        prev=q; t.location=loc; t.rotation_quaternion=q; t.keyframe_insert('location',frame=F(tm)); t.keyframe_insert('rotation_quaternion',frame=F(tm))
    c=rig.pose.bones['farm.'+s].constraints.new('IK'); c.target=t; c.chain_count=2; c.iterations=200
    c=rig.pose.bones['hand.'+s].constraints.new('COPY_ROTATION'); c.target=t; return t
def path(*K):
    def f(t):
        for a,b in zip(K,K[1:]):
            if t<=b[0]: break
        u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); u=u*u*(3-2*u); return [p+(q-p)*u for p,q in zip(a[1],b[1])]
    return f
def bob(rig,seed,k=1,base=None):
    pb=rig.pose.bones
    for b,a in(('head',2.2),('neck',1.4),('chest',.7)):
        pb[b].rotation_mode='XYZ'
        for f in range(1,N+2,2):
            t=f/FPS; pb[b].rotation_euler=[math.radians((base(t)[i] if b!='chest' else 0)*.5+a*k*noise.noise(Vector((t*1.3,seed*7+i*3,ord(b[0]))))) for i in range(3)]; pb[b].keyframe_insert('rotation_euler',frame=f)
sk=lambda n,c:mat(n,c,.5,sss=.15,bump=(900,.12,.0006),vary=.14)
leather=mat('Brown leather',(.028,.017,.012),.52,bump=(260,.5,.003),vary=.4); wool=mat('Green jumper',(.05,.075,.05),.95,bump=(420,.8,.003),vary=.3); nyl=mat('Navy anorak',(.02,.028,.06),.5,bump=(60,.3,.003)); grey=mat('Grey overcoat',(.10,.095,.09),.9,bump=(500,.6,.002),vary=.25); knit=mat('Black beanie',(.015,.015,.017),.95,bump=(350,1,.004))
drv=person('Driver',(-.0,-.36,.535),9,.95,sk('skin d',(.42,.24,.155)),leather,neck=False,grey=True,stache=True,beard=True,blen=.003)
p1=person('Left',(.68,-.41,.545),16,.93,sk('skin 1',(.50,.30,.20)),grey,neck=True,beanie=knit,beard=True)
p2=person('Middle',(.62,.0,.55),-6,.93,sk('skin 2',(.47,.28,.185)),wool,neck=True,beard=True,blen=.004)
p3=person('Right',(.69,.41,.545),18,.95,sk('skin 3',(.52,.33,.23)),nyl,neck=True,beard=True)
bob(drv,1,1,path((0,(4,0,0)),(3.7,(4,0,0)),(4.4,(8,-26,0)),(5.2,(10,-24,0)),(5.7,(24,-20,0)),(8.6,(24,-20,0)),(9.2,(14,-34,0)),(9.45,(14,-34,0)),(9.95,(0,-78,-6)),(10.6,(0,-80,-6))))
bob(p1,2,1.2,path((0,(10,-14,0)),(11,(6,-20,0)))); bob(p2,3,1.1,path((0,(4,4,0)),(3.2,(10,8,0)),(5.5,(-4,10,0)),(8.8,(-4,10,0)),(9.7,(2,34,0)))); bob(p3,4,1.3,path((0,(16,-10,6)),(11,(16,-6,6))))
rim=D.objects['Bakelite steering rim']; upd(); bb=[rim.matrix_world@Vector(c) for c in rim.bound_box]; rc=sum(bb,Vector())/8; print('RIM',rc,[round(max(v[i] for v in bb)-min(v[i] for v in bb),3) for i in range(3)])
# arms pre-aim then IK
for r,s,sg in((drv,'L',-1),(drv,'R',1),(p2,'R',1),(p2,'L',-1)):
    aim(r,'uarm.'+s,(-.35,.35*sg,-.9)); aim(r,'farm.'+s,(-.9,-.15*sg,.25))
for r in(p1,p3):
    for s,sg in(('L',-1),('R',1)): aim(r,'uarm.'+s,(-.25,.12*sg,-.97)); aim(r,'farm.'+s,(-.85,-.45*sg,-.15))
wl=(rc.x+.05,rc.y-.17,rc.z+.03)
ik(drv,'L',[(0,wl,(-.55,.35,.75),(-.8,.2,-.5))])
TG,TX=3.7,4.75   # hand arrives, notes change hands
wr=(rc.x+.05,rc.y+.17,rc.z+.05)
ik(drv,'R',[(0,wr,(-.55,-.35,.75),(-.8,-.2,-.5)),(3.6,wr,(-.55,-.35,.75),(-.8,-.2,-.5)),(4.45,(.0,-.09,1.075),(.35,.9,.12),(-.15,0,1)),(TX+.15,(.0,-.085,1.075),(.35,.9,.12),(-.15,0,1)),(5.7,(-.15,-.13,1.03),(-.30,.80,.45),(.75,.1,.65)),(9.4,(-.155,-.125,1.035),(-.30,.80,.45),(.75,.1,.65)),(DUR,(-.14,-.12,1.0),(-.25,.85,.3),(.75,.1,.65))])
gd,gp=(-.93,-.28,-.1),(.0,-.25,-1)
ik(p2,'R',[(0,(.40,.12,.95),gd,gp),(2.9,(.40,.12,.95),gd,gp),(TG,(.20,.08,1.125),gd,gp),(4.2,(.185,.075,1.13),gd,gp),(TX,(.165,.07,1.125),gd,gp),(TX+.25,(.18,.075,1.13),gd,gp),(5.8,(.42,.13,1.0),gd,gp),(DUR,(.42,.13,.95),gd,gp)])
ik(p2,'L',[(0,(.33,-.13,.80),(-.9,.3,-.2),(0,.2,-1))])
for f in('index','middle','ring','pinky'):
    for k,a in((1,30),(2,26),(3,10)): curl(p2,f'{f}{k}.R',a+(6 if f in('ring','pinky') else 0))
curl(p2,'thumb1.R',12); curl(p2,'thumb2.R',14); curl(p2,'thumb3.R',10)
for f in('index','middle','ring','pinky'):
    for k in(1,2,3):
        for t,a in((0,42),(3.6,42),(4.3,10),(TX,12),(TX+.35,(50,56,30)[k-1]),(DUR,(50,56,30)[k-1])): curl(drv,f'{f}{k}.R',a,frame=F(t))
        curl(drv,f'{f}{k}.L',44)
for t,a in((0,10),(4.3,-5),(TX,-5),(TX+.3,26),(5.95,26),(6.1,8),(6.3,28),(6.55,8),(6.75,28),(7.1,8),(7.3,28),(7.75,8),(7.95,28),(8.9,4),(9.15,28),(DUR,28)): curl(drv,'thumb2.R',a,frame=F(t))
# ---- banknotes
def note_img(name,base,ink,seed):
    W,H=512,248; y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.random.RandomState(seed); im=np.ones((H,W,3),np.float32)*np.array(base)
    gu=sum(np.sin(x*.05*(k+1)+np.sin(y*.04*(k+1)+k)*3) for k in range(4))/4; k=.5+.5*gu; im=im*(1-.18*k[...,None])+np.array(ink)*.18*k[...,None]
    def ink_(mask,a=1): im[:]=im*(1-a*mask[...,None])+np.array(ink)*a*mask[...,None]
    e=((x-390)/62)**2+((y-128)/84)**2; ink_((e<1)*(.35+.25*np.sin(y*.9)*np.sin(x*.12)),.9)
    ink_((((x-390)/26)**2+((y-150)/34)**2<1)*.55); ink_((((x-390)/48)**2+((y-78)/40)**2<1)*.6); ink_(((x-160)**2/110**2+(y-120)**2/60**2<1)*(.25+.25*np.sin(x*.35+y*.2)),.9)
    fr=((x<14)|(x>W-14)|(y<14)|(y>H-14)); im[fr]=np.array(base)*1.08
    for a,b in((40,200),(40,40),(250,205)): ink_(((abs(x-a)<34)&(abs(y-b)<11))*(r.rand(H,W)>.3)*.8)
    im*=1-.10*np.abs(np.sin(x/W*math.pi*3))[...,None]**30
    img=D.images.new(name,W,H); px=np.ones((H,W,4),np.float32); px[...,:3]=np.clip(im,0,1); img.pixels.foreach_set(px.ravel()); img.pack(); return img
def note_mat(n,*a):
    m=mat(n,(.8,.8,.8),.75); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=note_img(n,*a); m.node_tree.links.new(t.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); return m
nm=[note_mat('note 500t',(.72,.62,.66),(.36,.14,.24),1),note_mat('note 1000t',(.62,.74,.66),(.10,.30,.22),2),note_mat('note 200t',(.72,.70,.56),(.30,.28,.12),3)]
def notes(rig,s,name,vis):
    hb=rig.pose.bones['hand.'+s]; L=rig.data.bones['hand.'+s].length
    for i in range(5):
        nx,ny=16,8; W_,H_=.158,.078; vv=[];ff=[];uv=[]
        for a in range(nx+1):
            for b in range(ny+1):
                u,v=a/nx,b/ny; q=(u-.5)*2; vv.append(((v-.5)*H_,u*W_,.010*math.sin(u*math.pi*1.1+i)+.012*(v-.5)**2*4*(1 if i%2 else .6)+.0016*i)); uv.append((u,v))
        for a in range(nx):
            for b in range(ny): k=a*(ny+1)+b; ff.append((k,k+ny+1,k+ny+2,k+1))
        me=D.meshes.new(name); me.from_pydata(vv,[],ff); ul=me.uv_layers.new()
        for lp in me.loops: ul.data[lp.index].uv=uv[lp.vertex_index]
        me.materials.append(nm[(i*2+1)%3]); [setattr(p,'use_smooth',True) for p in me.polygons]
        o=add(f'{name} {i}',me); o.parent=rig; o.parent_type='BONE'; o.parent_bone='hand.'+s
        o.location=((-.012 if s=='R' else .012)+.004*i,.035,.024); o.rotation_euler=(math.radians(-14),math.radians(random.uniform(-6,6)),math.radians(-9+i*6))
        if s=='R' and rig is drv:
            b0=o.rotation_euler.copy(); l0=o.location.copy(); t0=(8.95,7.8,7.15,6.6,6.0)[i]
            for tt,q in((0,0),(t0,0),(t0+.2,1),(DUR,1)):
                o.rotation_euler=(b0.x,b0.y,b0.z+math.radians(q*(20+3*i))); o.location=l0+Vector((.012*q,.012*q,0)); o.keyframe_insert('rotation_euler',frame=F(tt)); o.keyframe_insert('location',frame=F(tt))
        for f,h in vis: o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
fx=round(F(TX))
notes(p2,'R','fare from the back',[(1,False),(fx,True)]); notes(drv,'R','fare in driver hand',[(1,True),(fx,False)])
# ---- tasbih on the mirror
piv=add('tasbih pivot',None,(-.395,.0,1.215)); amber=mat('Tasbih beads',(.32,.07,.02),.25); tass=mat('Tassel',(.02,.12,.06),.9)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0045,segments=12,ring_count=8); bead=bpy.context.object; bead.data.materials.append(amber); bm_=bead.data; [setattr(p,'use_smooth',True) for p in bm_.polygons]; D.objects.remove(bead)
for i in range(33):
    a=i/33*2*math.pi; add('bead',bm_,(0,.022*math.sin(a)*(1-.35*math.cos(a)),-.065+.065*math.cos(a)),parent=piv)
cu=D.curves.new('tassel','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0007
for i in range(40):
    s=cu.splines.new('POLY'); s.points.add(1); s.points[0].co=(0,0,-.132,1); s.points[1].co=(random.gauss(0,.005),random.gauss(0,.005),-.175+random.random()*.006,1)
cu.materials.append(tass); add('tassel',cu,parent=piv)
for f in range(1,N+2):
    t=f/FPS; piv.rotation_euler=(math.radians(9*math.sin(t*7.4)*(.6+.4*math.sin(t*1.1))),math.radians(6*math.sin(t*6.9+1)),math.radians(12*math.sin(t*1.7))); piv.keyframe_insert('rotation_euler',frame=f)
# ---- phone camera
cd=D.cameras.new('phone'); cd.sensor_width=36; cd.lens=27; cd.clip_start=.01; cam=add('phone',cd); S.camera=cam; cam.rotation_mode='XYZ'
cd.dof.use_dof=False
KEYS=[(0,(-.08,.38,1.13),200,0),(1.2,(-.08,.38,1.13),203,-1),(2.4,(-.10,.39,1.135),213,-3),(3.25,(-.24,.43,1.16),292,-8),(3.9,(-.27,.44,1.165),316,-9),(4.8,(-.25,.43,1.17),311,-11),(5.8,(-.22,.42,1.175),285,-13),(8.3,(-.20,.39,1.17),283,-13),(9.3,(-.19,.375,1.165),283,-12),(10.0,(-.20,.40,1.19),278,-3),(10.6,(-.20,.40,1.19),279,-2)]
def ev(t):
    for a,b in zip(KEYS,KEYS[1:]):
        if t<=b[0]: break
    u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); u=u*u*(3-2*u); return Vector(a[1]).lerp(Vector(b[1]),u),a[2]+(b[2]-a[2])*u,a[3]+(b[3]-a[3])*u
nz=lambda t,s,f:noise.noise(Vector((t*f,s*11.3,4.2)))
for f in range(1,N+2):
    t=(f-1)/FPS; p,y,pt=ev(t); p=p+Vector((nz(t,1,1.1)*.010,nz(t,2,1.3)*.012,nz(t,3,1.7)*.010+nz(t,4,6)*.004))
    y+=nz(t,5,.9)*3.2+nz(t,6,4.2)*1.1; pt+=nz(t,7,1.1)*2.4+nz(t,8,5)*1.2; r=nz(t,9,.7)*3+nz(t,10,3.5)*.8+2
    cam.location=p; cam.rotation_euler=(math.radians(90+pt),math.radians(r),math.radians(y-90)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
# ---- render
S.render.engine='CYCLES'; c=S.cycles; c.samples=64; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=12; c.volume_bounces=1; c.sample_clamp_indirect=4; c.device='GPU'
try: S.render.use_persistent_data=True
except: pass
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.6
S.render.resolution_x=960; S.render.resolution_y=720; S.render.resolution_percentage=100; S.render.film_transparent=False
S.view_settings.view_transform='AgX'; S.view_settings.look='None'; S.view_settings.exposure=.5; S.view_settings.gamma=1
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
if S.use_nodes if hasattr(S,'use_nodes') else False: pass
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/a7.blend',compress=True); print('SAVED',N)
