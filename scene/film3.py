# film3.py «جاده چالوس»: one silent take, only the car radio. South side (dam, Ashkadeh Kandovan), tunnel no. 11, fog side (the man, the wreck, the shrine), empty seat.
# Out: film3.blend. Reuses pieces of film2.py (helpers, the man, wipers, shrine) by slicing them out of that file.
import bpy,bmesh,math,random,os,sys
import numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler,noise
random.seed(11); np.random.seed(11)
HERE=os.getcwd(); FPS=15; TX=HERE+'/tx/'
bpy.ops.wm.open_mainfile(filepath=HERE+'/r2_base.blend')
S=bpy.context.scene; D=bpy.data; col=D.collections['FILM']; env=D.objects['ROAD (moves)']; I4=Matrix(); root=D.objects['Peykan | Move car']
upd=lambda:bpy.context.view_layer.update()
F=lambda t:1+t*FPS
SRC=open(HERE+'/film2.py').read()
def piece(a,b): i=SRC.index(a); return SRC[i:SRC.index(b,i)]
exec(piece('def smooth(u)','# ================= timing'))
# ================= the clock. Song: «مرا ببوس» 12.5, second one 19.5; «آتش‌ها در کوهستان‌ها» 29-35.5; «شب سیه سفر کنم» 39.6; «ز تیره‌راه» 46-51; «که می‌روم به سوی سرنوشت» 67-70.7; «بهار ما گذشته» 75-78; «گذشته‌ها گذشته» 80.3-83.3
T_SIGN,T_ASH,T_PORT,T_EXIT,T_SIGN2,T_MAN,T_CR,T_SH,END=14.35,32.0,39.6,52.4,55.4,61.6,69.2,76.6,88.4
N=int(round(END*FPS)); S.frame_start=1; S.frame_end=N
VK=[(0,10.2),(12,10.4),(15,10.0),(21,10.0),(26,9.0),(28.6,6.3),(30.2,4.7),(33.2,4.7),(35.6,8.6),(37,9.5),(39.6,10.2),(50,10.0),(53,8.2),(57,6.8),(61,6.4),(65,6.3),(67.2,4.4),(68.3,3.3),(70.4,3.3),(72.2,5.6),(73.6,5.6),(75.3,3.0),(77.4,3.0),(79.4,5.6),(82,6.3),(95,6.3)]
dist=[0.0]
for f in range(1,int((END+6)*FPS)): dist.append(dist[-1]+interp(VK,f/FPS)/FPS)
def sn(t): q=min(len(dist)-1.001,max(0,t*FPS)); i=int(q); return dist[i]+(dist[i+1]-dist[i])*(q-i)
at=lambda t: sn(t)+.3                                          # road position that goes past the phone at time t
KT=[(0,0),(3,1/260),(6.5,1/260),(8.5,-1/230),(12.5,-1/230),(14.5,-1/200),(21.5,-1/200),(23,1/95),(26,1/95),(27.6,0),(34.8,0),(35.8,-1/120),(37.6,-1/120),(38.6,0),(53.6,0),(54.6,1/60),(58,1/60),(59.2,0),(63,0),(63.8,1/46),(65.8,1/46),(66.8,0),(71.2,0),(72.2,1/42),(77.4,1/42),(78.6,-1/44),(82.2,-1/44),(83.4,1/52),(88,1/52),(90,0)]
KK=[(sn(t),k) for t,k in KT]; DS=.1; S0=-60.0; SE=sn(END)+170; nS=int((SE+30-S0)/DS); cx=np.zeros(nS+1); cy=np.zeros(nS+1); ph=np.zeros(nS+1); cx[0]=-S0
for i in range(nS):
    s=S0+i*DS; k=interp(KK,s) if s>0 else 0; ph[i+1]=ph[i]+k*DS; a=(ph[i]+ph[i+1])/2; cx[i+1]=cx[i]-math.cos(a)*DS; cy[i+1]=cy[i]-math.sin(a)*DS
exec(piece('def CP(s):','LAT=['))
sg_,sA,sp,se,sman,sc,sh=[at(t) for t in(T_SIGN,T_ASH,T_PORT,T_EXIT,T_MAN,T_CR,T_SH)]; yc=3.05; sp+=1
LATK=[(T_CR-4.6,0),(T_CR-1.7,-.62),(T_CR+1.7,-.62),(T_CR+3.6,0),(T_SH-2.6,0),(T_SH-.6,-.35),(T_SH+.7,-.35),(T_SH+3,0)]
npos=[]; steer=[]
for f in range(1,N+3):
    t=(f-1)/FPS; s=sn(t); la=interp(LATK,t); dl=(interp(LATK,t+.05)-interp(LATK,t-.05))/.1; v=max(.3,interp(VK,t))
    npos.append(Matrix.Translation(W(s,la))@Matrix.Rotation(CP(s)[2]-math.atan2(dl,v),4,'Z')); steer.append(interp(KK,s+1.5))
snew=dist
env.animation_data_clear(); env.rotation_mode='XYZ'
sky=add('SKY',None); sky.rotation_mode='XYZ'
for f in range(1,N+2):
    E=npos[f-1].inverted(); env.location=E.translation; env.rotation_euler=E.to_euler('XYZ',env.rotation_euler); env.keyframe_insert('location',frame=f); env.keyframe_insert('rotation_euler',frame=f); sky.rotation_euler=env.rotation_euler; sky.keyframe_insert('rotation_euler',frame=f)
lin(env); lin(sky)
print('S: length %.0f'%sn(END),'sign %.0f ash %.0f portal %.0f exit %.0f man %.0f crash %.0f shrine %.0f'%(sg_,sA,sp,se,sman,sc,sh))
def only(objs,t0,t1):          # show things only while they can be seen: faster frames, and the join step groups them
    a=max(1,round(F(t0))); b=round(F(t1))
    for o in objs:
        if o.hide_render and not o.animation_data: continue
        for f,h in ((1,a>1),(a,False),(b,True)):
            if f<=N+2: o.hide_render=h; o.keyframe_insert('hide_render',frame=max(1,f))
def fam(o): return [o]+list(o.children_recursive)
def keyval(sock,K,path='default_value'):
    for t,v in K: setattr(sock,path,v); sock.keyframe_insert(path,frame=F(t))
def tex(name,file,emit=0,rough=.6,base=1,alpha=False):      # picture on a plate; emit = how much it glows
    m=mat(name,(.8,.8,.8),rough); nt=m.node_tree; b=nt.nodes['Principled BSDF']; ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=D.images.load(TX+file,check_existing=True); ti.image.pack(); uv_=nt.nodes.new('ShaderNodeUVMap'); uv_.uv_map='UVMap'; nt.links.new(uv_.outputs[0],ti.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[0].default_value=1; mx.blend_type='MULTIPLY'; mx.inputs[7].default_value=(base,base,base,1); nt.links.new(ti.outputs[0],mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    nt.links.new(ti.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit; return m
def quadx(name,y0,y1,z0,z1,m,x=0,uv=True):   # plate that looks to +x (towards us as we drive up to it)
    me=mesh(name,[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)],[(0,1,2,3)],m); u=me.uv_layers.new(name='UVMap')
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=q
    return me
def quady(name,x0,x1,z0,z1,m,y=0):            # plate that looks to -y (towards the road from the right side)
    me=mesh(name,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],m); u=me.uv_layers.new(name='UVMap')
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=q
    return me
def cyl(name,r,z0,z1,m,n=24,r2=None):
    r2=r if r2 is None else r2; v=[(r*math.cos(k/n*2*math.pi),r*math.sin(k/n*2*math.pi),z0) for k in range(n)]+[(r2*math.cos(k/n*2*math.pi),r2*math.sin(k/n*2*math.pi),z1) for k in range(n)]
    me=mesh(name,v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],m); [setattr(p,'use_smooth',len(p.vertices)==4) for p in me.polygons]; return me
def lathe_(name,rings,m,n=40,jit=0):
    v=[];f=[]
    for z,r in rings:
        for k in range(n): a=k/n*2*math.pi; q=1+jit*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,z*4))); v.append((r*q*math.cos(a),r*q*math.sin(a),z))
    for i in range(len(rings)-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    return mesh(name,v,f,m,True)
def area(name,loc,dirn,colr,p,size,parent=None,sy=None):
    l=D.lights.new(name,'AREA'); l.color=colr; l.energy=p; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    return add(name,l,parent,Matrix.Translation(loc)@Vector(dirn).to_track_quat('-Z','Y').to_matrix().to_4x4())
def bevel(o,w,seg=2): b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; return o
nz_=lambda t,s,f:noise.noise(Vector((t*f,s*11.3,4.2)))
PARTS=os.environ.get('PARTS','road,cabin,south,tunnel,north,camera').split(',')
for p_ in('road','cabin','south','tunnel','north','camera'):
    if p_ in PARTS: exec(compile(open(HERE+'/f3_%s.py'%p_).read(),'f3_%s.py'%p_,'exec')); print('PART',p_,'objects',len(D.objects))
for m in D.materials:      # skin glow is invisible here and crashes Cycles on the far people
    b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if b: b.inputs['Subsurface Weight'].default_value=0
S.cycles.samples=16; S.cycles.use_denoising=True; S.cycles.denoising_use_gpu=True; S.render.use_persistent_data=True; S.render.resolution_percentage=60
S.frame_set(1); bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/'+os.environ.get('OUT','film3.blend'),compress=True); print('SAVED',N,'frames, objects',len(D.objects))
