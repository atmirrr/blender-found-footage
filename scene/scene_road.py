# scene_road.py: the second test. The taxi on a foggy road and a man at the side of it. Every film*.py starts from this file. Out: r2_base.blend
import bpy,math,random,os,sys
import numpy as np
from mathutils import Vector,Matrix,Euler,noise
random.seed(7); np.random.seed(7)
HERE=os.getcwd(); FPS=15; DUR=10.0; N=int(FPS*DUR)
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
        b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.2,1); b.inputs['Emission Strength'].default_value=.35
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
env=add('ROAD (moves)',None)
sp=lambda t: 7.5 if t<4.6 else 7.5-(7.5-1.1)*min(1,(t-4.6)/3.6)**.8
dist=[0]
for f in range(1,N+3): dist.append(dist[-1]+sp(f/FPS)/FPS)
for f in range(1,N+2): env.location=(dist[f-1],0,0); env.keyframe_insert('location',frame=f)
TOT=dist[N]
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
for y in(-.6,.6): spot('headlamp',(-2.25,y,.66),(-1,0,-.05),(1,.8,.5),900,56)
for y in(-.53,.53): spot('tail',(2.16,y,.7),(1,0,.02),(1,.03,.01),45,150)
# oncoming car, sweeps the cabin just before the dome light comes on
onc=add('ONCOMING',None); em=mat('oncoming lamp',(1,.95,.8),emit=60)
for t,x in((0,-52),(2.7,-1.5),(4.2,34)): onc.location=(x,-3.7,0); onc.keyframe_insert('location',frame=F(t))
for fc in acts(onc):
    for k in fc.keyframe_points: k.interpolation='LINEAR'
for y in(-.6,.6):
    spot('onc',(0,y,.7),(1,0.03,.03),(1,.93,.78),700,75,onc)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.08,segments=16,ring_count=8); s=bpy.context.object; s.name='onc lamp'; s.data.materials.append(em); s.parent=onc; s.location=(-.1,y,.7)
dash=D.lights.new('dash glow','AREA'); dash.size=.25; dash.energy=.02; dash.color=(1,.6,.25); add('dash glow',dash,(-.40,-.34,.9),(0,math.radians(-115),0))
# ---- people
with D.libraries.load(HERE+'/person.blend') as (a,b): pass
HAIR=mat('Hair',(.012,.009,.007),.45); GREY=mat('Grey hair',(.055,.05,.046),.5)
EYE=mat('Eye',(.5,.46,.42),.12); nt=EYE.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); nr=nt.nodes.new('ShaderNodeVectorMath'); nr.operation='NORMALIZE'; dt=nt.nodes.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; dt.inputs[1].default_value=(0,-1,-.06)
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation='LINEAR'; E_=cr.color_ramp.elements; E_[0].position=.875; E_[0].color=(.46,.41,.37,1); E_[1].position=.9; E_[1].color=(.035,.018,.01,1); q_=E_.new(.968); q_.color=(.06,.03,.015,1); q_=E_.new(.975); q_.color=(.001,.001,.001,1)
nt.links.new(tc.outputs['Object'],nr.inputs[0]); nt.links.new(nr.outputs[0],dt.inputs[0]); nt.links.new(dt.outputs['Value'],cr.inputs[0]); nt.links.new(cr.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def person(name,pel,recl,scale,skin,jacket,neck=False,trouser=(.03,.03,.04),yaw=0,hair='short',grey=False,stand=False,stache=False,beard=False,beanie=None,fold=.012,blen=.007):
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
    if not stand: aim(rig,'thigh.L',(-1,-.12,.05)); aim(rig,'thigh.R',(-1,.12,.05)); aim(rig,'shin.L',(-.25,0,-1)); aim(rig,'shin.R',(-.25,0,-1))
    else: aim(rig,'thigh.L',(-.03,-.03,-1)); aim(rig,'thigh.R',(.02,.03,-1)); aim(rig,'shin.L',(.03,0,-1)); aim(rig,'shin.R',(.05,0,-1))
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
coat=mat('Dark overcoat',(.045,.042,.04),.95,bump=(420,.6,.003),vary=.3)
FX=-6.9-TOT
man=person('Man',(FX,2.35,.84),-3,.99,sk('skin m',(.36,.22,.15)),coat,neck=True,trouser=(.02,.02,.022),yaw=172,beanie=knit,stand=True,beard=True,fold=.018)
aim(man,'uarm.L',(.10,.28,-1)); aim(man,'farm.L',(.12,.10,-1))
aim(man,'uarm.R',(.62,-.42,-.62)); aim(man,'farm.R',(.80,-.45,-.05)); aim(man,'hand.R',(.75,-.45,-.45))
man.pose.bones['head'].rotation_mode='XYZ'; man.pose.bones['head'].rotation_euler=(math.radians(16),0,math.radians(5))
# long coat skirt + a white shop bag that catches the headlights
def lathe(nm,rings,m,cx,cy,jit):
    vv=[];ff=[];n=48
    for z,rx,ry in rings:
        for k in range(n):
            a=k/n*2*math.pi; q=1+jit*noise.noise(Vector((math.cos(a)*2.2,math.sin(a)*2.2,z*2.5+cx)))+jit*.6*math.sin(a*7+z*3); vv.append((cx+rx*q*math.cos(a),cy+ry*q*math.sin(a),z))
    for i in range(len(rings)-1):
        for k in range(n): ff.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    me=D.meshes.new(nm); me.from_pydata(vv,[],ff); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; return add(nm,me)
skirt=lathe('coat skirt',[(1.12,.155,.215),(.95,.17,.235),(.75,.185,.25),(.55,.20,.265),(.44,.205,.27)],coat,FX,2.35,.10)
upd(); hb=man.matrix_world@man.pose.bones['hand.L'].tail
bagm=mat('Nylon bag',(.75,.76,.78),.4,bump=(25,.6,.01)); bagm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.25
bag=lathe('nylon bag',[(hb.z-.02,.006,.012),(hb.z-.10,.02,.05),(hb.z-.17,.055,.10),(hb.z-.28,.075,.125),(hb.z-.36,.06,.11),(hb.z-.385,.01,.02)],bagm,hb.x,hb.y,.22)
for o in(skirt,bag,man): 
    w_=o.matrix_world.copy(); o.parent=env; o.matrix_parent_inverse=Matrix(); o.matrix_world=w_ if False else w_
    o.matrix_basis=w_
for f in range(1,N+2,3):   # he barely moves: only the waving hand and a slight sway
    t=f/FPS; pb=man.pose.bones['chest']; pb.rotation_mode='XYZ'; pb.rotation_euler=(math.radians(1.2*math.sin(t*1.1)),math.radians(1.5*math.sin(t*.8)),0); pb.keyframe_insert('rotation_euler',frame=f)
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
cd=D.cameras.new('phone'); cd.sensor_width=36; cd.lens=33; cd.clip_start=.01; cam=add('phone',cd); S.camera=cam; cam.rotation_mode='XYZ'
cd.dof.use_dof=False
KEYS=[(0,(-.27,.34,1.15),194,2.5),(2.0,(-.27,.34,1.15),199,2),(3.6,(-.27,.345,1.155),190,2),(5.0,(-.28,.35,1.155),184,2),(6.6,(-.29,.35,1.16),173,1.5),(8.4,(-.31,.35,1.165),168,1),(10,(-.31,.35,1.16),166.5,.5)]
def ev(t):
    for a,b in zip(KEYS,KEYS[1:]):
        if t<=b[0]: break
    u=min(1,max(0,(t-a[0])/(b[0]-a[0]))); u=u*u*(3-2*u); return Vector(a[1]).lerp(Vector(b[1]),u),a[2]+(b[2]-a[2])*u,a[3]+(b[3]-a[3])*u
nz=lambda t,s,f:noise.noise(Vector((t*f,s*11.3,4.2)))
for f in range(1,N+2):
    t=(f-1)/FPS; p,y,pt=ev(t); p=p+Vector((nz(t,1,1.1)*.010,nz(t,2,1.3)*.012,nz(t,3,1.7)*.010+nz(t,4,6)*.004))
    bmp=nz(t,21,2.2); p.z+=bmp*.012; y+=nz(t,5,.9)*3.2+nz(t,6,4.2)*1.1; pt+=nz(t,7,1.1)*2.4+nz(t,8,5)*1.2; r=nz(t,9,.7)*3+nz(t,10,3.5)*.8+2
    cam.location=p; cam.rotation_euler=(math.radians(90+pt),math.radians(r),math.radians(y-90)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
# ---- render
S.render.engine='CYCLES'; c=S.cycles; c.samples=64; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=7; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=12; c.volume_bounces=2; c.sample_clamp_indirect=4; c.device='GPU'
try: S.render.use_persistent_data=True
except: pass
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.6
S.render.resolution_x=960; S.render.resolution_y=720; S.render.resolution_percentage=100; S.render.film_transparent=False
S.view_settings.view_transform='AgX'; S.view_settings.look='None'; S.view_settings.exposure=1.0; S.view_settings.gamma=1
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
if S.use_nodes if hasattr(S,'use_nodes') else False: pass
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/r2_base.blend',compress=True); print('SAVED',N)
