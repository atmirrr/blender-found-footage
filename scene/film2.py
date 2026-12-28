# film2.py (made from film.py): new opening (never slows to a stop, no row of men) and new ending (drives past the shrine).
# New time = old time - 13.0 in the kept middle: new frames 217-509 are old frames 412-704.
# film.py: continues the road test (r2_base.blend, frames 1-150) as ONE take: they pass the man, then the row of him,
# the crashed twin taxi, the hejleh with the driver's photo. Out: film.blend
import bpy,bmesh,math,random,os
import numpy as np
from mathutils import Vector,Matrix,Quaternion,noise
random.seed(11); np.random.seed(11)
HERE=os.getcwd(); FPS=15; END=float(os.environ.get('END','59.0')); H=.7; DOOR=42.7; SLAM=43.75; N=int(END*FPS)
bpy.ops.wm.open_mainfile(filepath=HERE+'/r2_base.blend')
S=bpy.context.scene; D=bpy.data; col=D.collections['FILM']; JO=13.0; SHIFT=195; NEND=55.0; N2=int(NEND*FPS); S.frame_end=N2
upd=lambda:bpy.context.view_layer.update()
F=lambda t:1+t*FPS
env=D.objects['ROAD (moves)']; I4=Matrix()
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def interp(K,t):
    if t<=K[0][0]: return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            u=smooth((t-a[0])/(b[0]-a[0])); return a[1]+(b[1]-a[1])*u
    return K[-1][1]
def link(o,parent=None,M=None):
    col.objects.link(o)
    if parent: o.parent=parent; o.matrix_parent_inverse=I4.copy()
    if M is not None: o.matrix_basis=M
    return o
def add(name,data,parent=None,M=None): return link(D.objects.new(name,data),parent,M)
def inst(name,coll,parent,M): 
    e=D.objects.new(name,None); e.instance_type='COLLECTION'; e.instance_collection=coll; e.empty_display_size=.1; return link(e,parent,M)
def fcs(o):
    a=o.animation_data.action; return [fc for L in a.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]
def lin(o,mode='LINEAR'):
    for fc in fcs(o):
        for k in fc.keyframe_points: k.interpolation=mode
def mat(name,color=(.5,.5,.5),rough=.6,metal=0,emit=0,ecol=None,bump=None,vary=0,trans=0):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Transmission Weight'].default_value=trans
    if emit: b.inputs['Emission Color'].default_value=(*(ecol or color),1); b.inputs['Emission Strength'].default_value=emit
    if bump or vary:
        tc=nt.nodes.new('ShaderNodeTexCoord'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=(bump or (30,.1))[0]; ns.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],ns.inputs['Vector'])
        if bump:
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump[1]; bp.inputs['Distance'].default_value=bump[2]; nt.links.new(ns.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
        if vary:
            mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*[c*(1-vary) for c in color],1); mx.inputs[7].default_value=(*[min(1,c*(1+vary)) for c in color],1); nt.links.new(ns.outputs['Fac'],mx.inputs[0]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    return m
def mesh(name,v,f,m,smooth_=False):
    me=D.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f)
    for q in (m if isinstance(m,list) else [m]): me.materials.append(q)
    if smooth_: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return me
def boxm(name,a,b,m):
    x0,y0,z0=a;x1,y1,z1=b
    return mesh(name,[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
def spot(name,loc,dirn,colr,p,size,parent=None,r=.05,blend=.9):
    l=D.lights.new(name,'SPOT'); l.color=colr; l.energy=p; l.spot_size=math.radians(size); l.spot_blend=blend; l.shadow_soft_size=r
    o=add(name,l,parent,Matrix.Translation(loc)@Vector(dirn).to_track_quat('-Z','Y').to_matrix().to_4x4()); return o
def point(name,loc,colr,p,parent=None,r=.04):
    l=D.lights.new(name,'POINT'); l.color=colr; l.energy=p; l.shadow_soft_size=r; return add(name,l,parent,Matrix.Translation(loc))
# ================= timing: how fast the taxi drives
old=lambda t: 7.5 if t<4.6 else 7.5-(7.5-1.1)*min(1,(t-4.6)/3.6)**.8
VK=[(10,1.1),(10.9,1.5),(12.4,2.5),(13.5,3.4),(15.8,6.4),(29.2,6.4),(33.0,5.9),(35.7,3.3),(39.5,3.1),(42.3,6.3),(47.0,6.3),(51.3,1.3),(53.3,.35),(58,.10)]
dist=[0.0]
for f in range(1,N+3): t=f/FPS; dist.append(dist[-1]+(old(t) if t<=10.0001 else interp(VK,t))/FPS)
sa=lambda t: dist[min(len(dist)-1,int(round(t*FPS)))]      # road position of the car at time t
CAMX=.31; FX0=sa(10)+6.9                                    # man no. 1 stands here (same place as in the test)
sc=sa(36.7+H)+CAMX+.2; yc=3.05                                # crashed twin
send=sa(END)
# ================= the road: straight as in the test, then bends
KK=[(sa(20.3+H),0),(sa(22.3+H),-1/58),(sa(26.6+H),-1/58),(sa(28.2+H),0),(sa(28.8+H),1/46),(sa(31.2+H),1/46),(sa(32.4+H),0),(sa(39.6+H),0),(sa(40.8+H),-1/40),(sa(43+H),-1/40),(sa(44.0+H),1/44),(sa(46.2+H),1/44),(sa(47.4+H),0),(send+.8,0),(send+2.2,1/12.5),(send+22,1/12.5),(send+23,0),(send+34,0),(send+46,-1/45),(send+66,-1/45),(send+78,0)]
DS=.1; S0=-60.0; nS=int((send+175-S0)/DS); cx=np.zeros(nS+1); cy=np.zeros(nS+1); ph=np.zeros(nS+1); cx[0]=-S0
for i in range(nS):
    s=S0+i*DS; k=interp(KK,s) if s>KK[0][0] else 0; ph[i+1]=ph[i]+k*DS; a=(ph[i]+ph[i+1])/2; cx[i+1]=cx[i]-math.cos(a)*DS; cy[i+1]=cy[i]-math.sin(a)*DS
def CP(s):
    q=(s-S0)/DS; i=int(min(nS-1,max(0,q))); u=q-i; return cx[i]+(cx[i+1]-cx[i])*u, cy[i]+(cy[i+1]-cy[i])*u, ph[i]+(ph[i+1]-ph[i])*u
def W(s,y,z=0): x,yy,p=CP(s); return Vector((x-math.sin(p)*y, yy+math.cos(p)*y, z))
def PL(s,y,z=0,turn=0): return Matrix.Translation(W(s,y,z))@Matrix.Rotation(CP(s)[2]+math.radians(turn),4,'Z')
LAT=[(a+H,b) for a,b in((31.6,0),(34.6,-.62),(38.6,-.62),(41.2,0))]
poses=[]
for f in range(1,N+2):
    t=(f-1)/FPS; s=dist[f-1]; la=interp(LAT,t); dl=(interp(LAT,t+.05)-interp(LAT,t-.05))/.1; v=max(.3,(dist[f]-dist[f-1])*FPS)
    P=Matrix.Translation(W(s,la))@Matrix.Rotation(CP(s)[2]-math.atan2(dl,v),4,'Z'); poses.append(P)
olat=[interp(LAT,(f-1)/FPS) for f in range(1,N+2)]
# ---- the NEW timeline
T1=14.4; T2=33.8667
goal=sa(14.0+JO); VO=[(0,7.3),(7.6,7.1),(9.7,5.2),(11.7,5.2),(13.4,6.4)]          # steady speed from the first frame, no stop, no slow-down for the man
snew=[0.0]
while (len(snew)-1)/FPS<14.0-1e-6: snew.append(snew[-1]+interp(VO,len(snew)/FPS)/FPS)
off=goal-snew[-1]; snew=[q+off for q in snew]; print('opening starts at s=%.1f'%off,'speeds',[round((snew[i+15]-snew[i]),2) for i in range(0,150,15)])
while len(snew)-1<int(round(T2*FPS)): snew.append(dist[len(snew)+SHIFT])
VE=[(T2,6.3),(34.6,6.3),(37.2,2.9),(40.8,2.8),(43.8,5.7),(46.0,6.3)]
while len(snew)<N2+4: snew.append(snew[-1]+interp(VE,len(snew)/FPS)/FPS)
sn=lambda t: snew[min(len(snew)-1,max(0,int(round(t*FPS))))]
LATE=[(35.4,0),(39.0,-1.0),(40.6,-1.0),(43.4,0)]
npos=[]
for f in range(1,N2+3):
    t=(f-1)/FPS; s=snew[f-1]
    lt=(lambda q: interp(LATE,q)) if t>T2 else (lambda q: interp(LAT,q+JO)) if t>=T1 else (lambda q:0)
    la=lt(t); dl=(lt(t+.05)-lt(t-.05))/.1; v=max(.3,(snew[f]-snew[f-1])*FPS)
    P=Matrix.Translation(W(s,la))@Matrix.Rotation(CP(s)[2]-math.atan2(dl,v),4,'Z'); npos.append(P)
env.animation_data_clear(); env.rotation_mode='XYZ'
for f in range(1,N2+2):
    E=npos[f-1].inverted(); env.location=E.translation; env.rotation_euler=E.to_euler('XYZ',env.rotation_euler); env.keyframe_insert('location',frame=f); env.keyframe_insert('rotation_euler',frame=f)
lin(env)
print('S: start',round(sa(10),1),'crash',round(sc,1),'end',round(send,1))
# ================= rebuild road furniture along the bends
trees=[]
for o in list(env.children):
    n=o.name
    if n.startswith(('line','road','rock','rail')): D.objects.remove(o,do_unlink=True); continue
    if n.startswith(('post','refl')):
        if min(v.co.x for v in o.data.vertices)<-95.5: D.objects.remove(o,do_unlink=True)
    elif n.startswith('tree'):
        b=o.data.splines[0].points[0].co; trees.append((o.data,Vector((b.x,b.y,0))))
        if b.x<-94: D.objects.remove(o,do_unlink=True)
asph=D.materials['Wet asphalt']; paint=D.materials['Road paint']; rockm=D.materials['Rock']; steel=D.materials['Rail']; refl=D.materials['Reflector']
SE_OLD=send+55; SE=send+160
def ribbon(name,y0,y1,s0,s1,z,m,step=1.0):
    n=max(1,int(round((s1-s0)/step))); v=[];f=[]
    for i in range(n+1): s=s0+(s1-s0)*i/n; v+= [W(s,y0,z),W(s,y1,z)]
    for i in range(n): f.append((2*i,2*i+2,2*i+3,2*i+1))
    return add(name,mesh(name,v,f,m),env)
ribbon('road',-6,9,-40,SE,0,asph); ribbon('line R',1.89,2.01,-40,SE,.004,paint); ribbon('line L',-5.36,-5.24,-40,SE,.004,paint)
for k in range(-6,int(SE/6)): ribbon('dash',-1.81,-1.69,6*k,6*k+3,.004,paint)
hump=lambda s,a,b,r: smooth((s-a+r)/r)*smooth((b+r-s)/r)
def wall_y(s): return .35*hump(s,FX0+20,sa(27+H),8)+1.45*hump(s,sc-5,sc+2.5,4)+.5*hump(s,send-4,send+22,6)
v=[];f=[];nz=22; ss=[.4*m for m in range(-100,240)]; ss=[s for s in ss if s<=95.95]; s=ss[-1]
while s<SE: s+=.24; ss.append(s)
for s in ss:
    fine=smooth((s-96)/6)
    for j in range(nz):
        z=j*.4 if j<18 else 6.8+(j-17)*.4; x=-s; d=noise.fractal(Vector((x*.35,z*.5,3)),1,2,5)*1.0+fine*.16*noise.fractal(Vector((x*2.1,z*2.3,9)),1,2,4)
        v.append(W(s,3.6+z*.25+d+wall_y(s),z-.2))
for i in range(len(ss)-1):
    for j in range(nz-1): a=i*nz+j; f.append((a,a+nz,a+nz+1,a+1))
add('rock',mesh('rock',v,f,rockm,True),env)
prof=[(-5.7,.45),(-5.63,.52),(-5.7,.6),(-5.63,.68),(-5.7,.75)]; v=[];f=[]; n=int(SE+40)
for i in range(n+1): v+=[W(-40+i,y,z) for y,z in prof]
for i in range(n): f+=[(5*i+k,5*i+5+k,5*i+6+k,5*i+1+k) for k in range(4)]
add('rail',mesh('rail',v,f,steel),env)
pm=boxm('post',(-.05,-.065,0),(.05,.065,.78),steel); rm=boxm('refl',(-.03,-.01,0),(.03,.01,.08),refl)
s=96
while s<SE:
    add('post',pm,env,PL(s,-5.785)); 
    if s%8==0: add('refl',rm,env,PL(s,-5.61,.58))
    s+=4
for i in range(95):
    da,b=random.choice(trees); s=94+random.random()*(SE_OLD-94); add('tree',da,env,PL(s,-7-random.random()*7)@Matrix.Rotation(random.random()*6.28,4,'Z')@Matrix.Scale(.85+random.random()*.4,4)@Matrix.Translation(-b))
R2=random.Random(77)
for i in range(60):
    da,b=R2.choice(trees); s=SE_OLD+R2.random()*(SE-SE_OLD); add('tree',da,env,PL(s,-7-R2.random()*7)@Matrix.Rotation(R2.random()*6.28,4,'Z')@Matrix.Scale(.85+R2.random()*.4,4)@Matrix.Translation(-b))
# ================= the man with the white bag, baked once, then stood wherever he is needed
S.frame_set(151); upd(); dg=bpy.context.evaluated_depsgraph_get()
rig=D.objects['Man rig']; L0=Matrix.Translation((FX0,-2.35,0))@env.matrix_world.inverted()
parts=[o for o in D.objects if (o.name.startswith('Man ') and o.type in('MESH','CURVES')) or o.name in('coat skirt','nylon bag')]
MB=D.collections.new('MAN BODY'); MH=D.collections.new('MAN HEAD'); BAG=D.collections.new('BAG')
hb=rig.pose.bones['head']; NP=L0@(rig.matrix_world@rig.pose.bones['neck'].head)
face=(L0.to_3x3()@(rig.matrix_world.to_3x3()@hb.matrix.to_3x3()@Vector((0,0,1)))).normalized(); print('NECK',NP,'FACE',face)
bagC=None
for o in parts:
    e=o.evaluated_get(dg); M=L0@e.matrix_world
    if o.type=='CURVES':
        c=o.copy(); c.parent=None; c.animation_data_clear(); c.matrix_parent_inverse=I4.copy(); c.matrix_basis=M; c.name='B '+o.name; MH.objects.link(c); continue
    me=D.meshes.new_from_object(e,depsgraph=dg); me.transform(M); n_=o.name
    def cut(me,keep):
        m2=me.copy(); bm=bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm,geom=[q for q in bm.faces if not keep(q.calc_center_median())],context='FACES'); bm.to_mesh(m2); bm.free(); return m2
    if n_=='Man body':
        ish=lambda p:p.z>NP.z+.02 and (p.xy-NP.xy).length<.2
        MH.objects.link(D.objects.new('B head',cut(me,ish))); MB.objects.link(D.objects.new('B body',cut(me,lambda p:not ish(p))))
    elif 'eye' in n_ or 'beanie' in n_: MH.objects.link(D.objects.new('B '+n_,me))
    else:
        MB.objects.link(D.objects.new('B '+n_,me))
        if n_=='nylon bag':
            c=sum((v.co for v in me.vertices),Vector())/len(me.vertices); b2=me.copy(); b2.transform(Matrix.Translation(-c)); BAG.objects.link(D.objects.new('bag alone',b2))
MH.instance_offset=NP
for o in parts:
    o.hide_render=True
camW=[]   # filled below by the camera path
men=[]
def man(s,y,turn=0,first=False):
    B=PL(s,y,0,turn); b=inst('man',MB,env,B); h=inst('man head',MH,env,B@Matrix.Translation(NP)); h.rotation_mode='QUATERNION'
    men.append((b,h,B,s,first)); return b
TPASS=11.7; man(sn(TPASS)+CAMX,2.16,-3)
skip=lambda *a:None
s=sa(21.3+H)
while s<sa(26.4+H): skip(random.uniform(-.12,.12),random.uniform(-.07,.07),random.uniform(-7,7)); s+=2.25
s=sa(21.0+H); u0,u1=s,sa(26.6+H)
while s<u1: skip(random.uniform(-.12,.12),random.uniform(-.08,.08),random.uniform(-7,7)); s+=2.25
print('MEN',len(men))
# ================= phone camera
cam=S.camera; cd=cam.data
CK=[(10,(-.31,.35,1.16),166.5,.5),(11.2,(-.31,.35,1.16),163,.3),(12.0,(-.30,.35,1.165),155,.2),(12.55,(-.27,.35,1.17),141,.5),(12.85,(-.24,.34,1.175),121,1),(13.15,(-.21,.32,1.175),99,1.5),(13.5,(-.19,.30,1.175),76,1),(13.95,(-.19,.29,1.17),61,0),(14.4,(-.20,.29,1.17),62,0),(15.4,(-.27,.33,1.16),165,1.5),(15.95,(-.28,.34,1.155),181,2)]+[(a+H,b,c,d) for a,b,c,d in[(16.6,(-.28,.34,1.155),176,1.5),(17.5,(-.29,.345,1.16),169,1),(18.2,(-.28,.34,1.16),178,1.5),(19.0,(-.28,.33,1.16),189,1.5),(20.2,(-.28,.34,1.155),181,1.5),(22,(-.28,.34,1.155),177,1.5),(24,(-.29,.34,1.155),181,1.2),(26,(-.29,.34,1.16),175,1.5),(27.2,(-.28,.34,1.16),181,2),(29,(-.28,.34,1.155),186,2),(31,(-.28,.34,1.155),180,1.8),(33,(-.29,.34,1.16),173,1),(34.8,(-.30,.33,1.165),165,.3),(35.7,(-.29,.31,1.17),149,-1),(36.4,(-.25,.27,1.175),122,-3),(37.2,(-.22,.25,1.18),92,-4),(38.0,(-.20,.25,1.18),66,-3.5),(38.7,(-.20,.25,1.18),56,-3),(39.9,(-.27,.33,1.16),166,1.5),(40.5,(-.28,.34,1.155),179,2),(43,(-.28,.34,1.155),177,2),(45,(-.28,.34,1.155),183,2),(47.5,(-.29,.34,1.16),178,2.4)]]
nz_=lambda t,s,f:noise.noise(Vector((t*f,s*11.3,4.2)))
# hejleh: stands on the outside edge of the last hairpin, straight ahead of the stopped car
PE=poses[N-1]; HJ=PE@Vector((-CAMX-4.55,1.12,0)); toC=(PE@Vector((-CAMX,.35,0))-HJ); hjA=math.atan2(toC.y,toC.x); HM=Matrix.Translation(HJ)@Matrix.Rotation(hjA,4,'Z'); PHOTO=HM@Vector((.73,0,1.44))
def pick(CK,t):
    for a,b in zip(CK,CK[1:]):
        if t<=b[0]: break
    u=smooth((t-a[0])/(b[0]-a[0])); return Vector(a[1]).lerp(Vector(b[1]),u),a[2]+(b[2]-a[2])*u,a[3]+(b[3]-a[3])*u
COPEN=[(0,(-.27,.34,1.15),194,2.5),(2.0,(-.27,.34,1.15),199,2),(3.6,(-.27,.345,1.155),190,2),(5.2,(-.28,.35,1.155),184,2),(8.0,(-.28,.35,1.155),180,1.8),(9.6,(-.29,.35,1.16),173,1.4),(10.6,(-.29,.35,1.165),164,.8),(11.1,(-.27,.35,1.17),150,.6),(11.42,(-.24,.34,1.175),131,1),(11.7,(-.21,.32,1.175),106,1.5),(12.0,(-.19,.30,1.175),82,1.2),(12.35,(-.19,.29,1.17),68,.4),(12.65,(-.20,.29,1.17),70,.3),(13.5,(-.27,.33,1.16),165,1.5),(14.0,(-.28,.34,1.155),181,2),(20,(-.28,.34,1.155),181,2)]
CEND=[(33,(-.28,.34,1.158),181,2.2),(41.0,(-.42,.35,1.175),60,2),(42.0,(-.28,.33,1.165),160,1.8),(42.6,(-.28,.34,1.155),183,2),(45,(-.28,.34,1.155),181,2),(48,(-.28,.34,1.155),179,1.8),(51,(-.28,.34,1.155),181,2),(53.4,(-.29,.345,1.16),176,1.6),(56,(-.29,.345,1.16),173,1.4)]
HC=HM.translation.copy(); HC.z=1.45
def shrine(f,p):          # yaw and pitch from the phone to the nearest face of the shrine
    c=npos[f-1].inverted()@HC; d=c-p; k=.74/d.xy.length; d=Vector((d.x*(1-k),d.y*(1-k),d.z)); return math.degrees(math.atan2(d.y,d.x))%360, math.degrees(math.atan2(d.z,d.xy.length))
def pose_new(f,t):
    if t<20: return pick(COPEN,t)
    p,y,pt=pick(CEND,t); w=smooth((t-34.6)/2.2)*(1-smooth((t-40.75)/.75))
    if w>0:
        q=Vector((-.29,.345,1.16)).lerp(Vector((-.47,.37,1.175)),smooth((t-35.4)/1.5)); ly,lp=shrine(f,q); ly=max(ly,50); p=p.lerp(q,w); y+=(ly-y)*w; pt+=(lp-pt)*w
    return p,y,pt
for f in range(1,N2+2):
    t=(f-1)/FPS; to=t+JO; p,y,pt=pose_new(f,t)
    j=smooth((t-13.35)/.95) if t<20 else 1-smooth((t-T2)/1.3)            # slide into / out of the kept middle part
    tn=t+(JO if t>=13.7 else 0)                                          # phase of the hand shake
    def shake(tq,sp):
        ner=1+.35*smooth((tq-20)/3) if tq>12.9 else 1
        q=Vector((nz_(tq,1,1.1)*.010,nz_(tq,2,1.3)*.012,nz_(tq,3,1.7)*.010+nz_(tq,4,6)*.004+nz_(tq,21,2.2)*.012*(.25+.75*sp)))
        return q,nz_(tq,5,.9)*3.2+nz_(tq,6,4.2)*1.1*ner,nz_(tq,7,1.1)*2.4+nz_(tq,8,5)*1.2*ner,nz_(tq,9,.7)*3+nz_(tq,10,3.5)*.8+2
    sp=min(1,(snew[f]-snew[f-1])*FPS/6)
    if t<20: a=shake(t,sp); b=shake(to,sp); w=smooth((t-13.0)/1.2); q=a[0].lerp(b[0],w); dy,dp,ro=[a[i]+(b[i]-a[i])*w for i in(1,2,3)]
    else: q,dy,dp,ro=shake(to,sp)
    if j>0: po,yo,pto=pick(CK,to); p=p.lerp(po,j); y+=(yo-y)*j; pt+=(pto-pt)*j
    lens=33
    if 36.55<=t<37.15: lens=43
    elif 37.15<=t<38.35: lens=56
    elif 38.35<=t<38.62: lens=43
    zq=(33/lens)**.55; p=p+q; y+=dy*zq; pt+=dp*zq; ro=(ro-2)*zq+2
    cam.location=p; cam.rotation_euler=(math.radians(90+pt),math.radians(ro),math.radians(y-90)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cd.lens=lens; cd.keyframe_insert('lens',frame=f)
lin(cam); lin(cd,'CONSTANT')
# focus hunting when the shrine comes close: the bulbs swim into discs, then the photo snaps sharp
cd.dof.use_dof=True; cd.dof.aperture_blades=6
FO=[(36.3,8.0),(36.62,.8),(36.9,.9),(37.35,6.0),(60,6.0)]
for f in range(1,N2+2):
    t=(f-1)/FPS; cd.dof.focus_distance=interp(FO,t); cd.dof.aperture_fstop=2.4 if 36.3<=t<=37.7 else 64; cd.dof.keyframe_insert('focus_distance',frame=f); cd.dof.keyframe_insert('aperture_fstop',frame=f)
# every head follows the phone while the taxi goes by
S.frame_set(1)
def campos(f): return npos[f-1]@(Vector((-.29,.34,1.16)))
for b,h,B,s,first in men:
    tp=next((i for i in range(len(snew)) if snew[i]+CAMX>=s),N2)+1; Bi=B.inverted(); q0=B.to_quaternion(); last=None
    f0=max(1,tp-45)
    for f in range(f0,min(N2,tp+9)+1):
        g=(Bi@campos(f))-(NP+Vector((0,0,.12))); dd=g.length; ya=math.atan2(g.y,g.x); ya=max(-1.75,min(1.75,ya)); pi_=math.atan2(g.z,g.xy.length); tg=Vector((math.cos(ya)*math.cos(pi_),math.sin(ya)*math.cos(pi_),math.sin(pi_)))
        w=smooth(((f-1)/FPS-11.0)/.9) if first else smooth((13.5-dd)/4.5)
        q=q0@Quaternion().slerp(face.rotation_difference(tg),w)
        if last and last.dot(q)<0: q.negate()
        last=q; h.rotation_quaternion=q; h.keyframe_insert('rotation_quaternion',frame=f)
# ================= a little side spill from the old headlamps, so what we pass is not pure black
sp=spot('side spill',(-1.75,.84,.62),(.16,1,.19),(1,.82,.55),0,125,None,.06)
for t,e in((8.4,0),(11.0,30),(12.4,30),(14.0,8),(33,8),(38.4,3),(41,3),(44,8),(51.4,8),(54.2,0),(NEND,0)): sp.data.energy=e; sp.data.keyframe_insert('energy',frame=F(t))
for o in D.objects:
    if o.name.startswith(('onc','ONCOMING')): o.hide_render=False; o.keyframe_insert('hide_render',frame=150); o.hide_render=True; o.keyframe_insert('hide_render',frame=151)
vb=spot('verge beam',(-2.25,.66,.66),(-1,.24,.05),(1,.82,.55),0,18,None,.04,.8)
for t,e in((6.8,0),(8.5,1700),(9.6,1200),(10.5,380),(11.2,60),(11.8,0)): vb.data.energy=e; vb.data.keyframe_insert('energy',frame=F(t))
for o in D.objects:      # the beams open a touch before the row of men, so the bags at both edges catch light
    if o.name.startswith('headlamp'):
        for t,a,p in((3.6,56,900),(9.5,62,1020),(15,62,1020),(20,56,900),(51.3,56,900),(52.2,56,520),(52.45,56,640),(54.5,56,0),(56,56,0)): o.data.spot_size=math.radians(a); o.data.energy=p; o.data.keyframe_insert('spot_size',frame=F(t)); o.data.keyframe_insert('energy',frame=F(t))
# ================= wipers: one lazy sweep every few seconds
root=D.objects['Peykan | Move car']; axis=Vector((.655,0,-.755)).normalized(); SW=[3.2,6.6,13.8,17.5,21.1,28.4,32.0,35.3,43.0,46.7,50.4]
def wiper(piv,names):
    e=add('wiper pivot',None,None,Matrix.Translation(piv)); e.rotation_mode='QUATERNION'; upd()
    for n in names:
        o=D.objects[n]; M=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=Matrix.Translation(-Vector(piv)); o.matrix_basis=M
    for f in range(1,N2+2):
        t=(f-1)/FPS; th=0
        for a in SW:
            if a<=t<=a+1.4: th=math.radians(98)*math.sin(math.pi*(t-a)/1.4)**2
        e.rotation_quaternion=Quaternion(axis,th); e.keyframe_insert('rotation_quaternion',frame=f)
    lin(e)
wiper((-.859,-.537,.971),['Rubber blade','Wiper arm','Wiper bridge','Wiper bridge.001','Wiper • rivet'])
wiper((-.894,.057,.977),['Rubber blade.001','Wiper arm.001','Wiper bridge.002','Wiper bridge.003','Wiper • rivet.001'])
# ================= the crashed twin: same orange taxi, nose in the rock, hazard lights on, everybody sitting still
CC=add('CRASHED TAXI',None,env,PL(sc,yc,.03,-23)@Matrix.Rotation(math.radians(2.2),4,'X')@Matrix.Rotation(math.radians(1.6),4,'Y'))
for c in D.collections['PEYKAN  /  TAXI'].children: inst('twin '+c.name,c,CC,I4)
with D.libraries.load(HERE+'/people.blend') as (a,b): b.collections=['PEOPLE']
inst('twin people',b.collections[0],CC,I4)
amb=mat('hazard',(1,.35,.03),emit=1); red=mat('tail on',(1,.02,.01),emit=9); hz=[]
for sg in(-1,1):
    add('hz rear',boxm('hzr',(2.106,min(sg*.632,sg*.72),.655),(2.113,max(sg*.632,sg*.72),.756),amb),CC); add('hz front',boxm('hzf',(-2.158,min(sg*.592,sg*.70),.34),(-2.151,max(sg*.592,sg*.70),.409),amb),CC); add('hz side',boxm('hzs',(-1.89,min(sg*.806,sg*.812),.677),(-1.822,max(sg*.806,sg*.812),.697),amb),CC)
    add('tail on',boxm('tl',(2.106,min(sg*.44,sg*.626),.655),(2.113,max(sg*.44,sg*.626),.756),red),CC)
    hz+=[(point('hz',(2.24,sg*.69,.71),(1,.40,.04),0,CC),34),(point('hz',(-2.30,sg*.66,.38),(1,.40,.04),0,CC),22)]; spot('twin tail',(2.17,sg*.53,.70),(1,0,.05),(1,.03,.01),13,150,CC)
spot('twin headlamp',(-2.2,-.6,.66),(-1,.1,-.02),(1,.8,.5),70,80,CC)
es=amb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; f0=int(F(27.7))-SHIFT; f1=int(F(43.7))-SHIFT
for f in range(f0,f1+1):
    k=(f-f0)%11; e=[.55,1,1,1,.95,.35,.10,.02,0,0,0][k]; es.default_value=.03+26*e; es.keyframe_insert('default_value',frame=f)
    for o,p in hz: o.data.energy=p*e; o.data.keyframe_insert('energy',frame=f)
for o,p in hz: lin(o.data)
lin(amb.node_tree)
# their front passenger is filming too: a lit screen, and a small white light that points back at us
scr=mat('twin phone',(.55,.75,1),emit=7); add('twin phone',mesh('ph',[(-.262,.31,1.10),(-.262,.40,1.10),(-.262,.40,1.165),(-.262,.31,1.165)],[(0,1,2,3)],scr),CC)
l=D.lights.new('twin phone glow','AREA'); l.size=.09; l.energy=.85; l.color=(.62,.80,1); add('twin phone glow',l,CC,Matrix.Translation((-.25,.355,1.13))@Vector((1,-.12,.05)).to_track_quat('-Z','Y').to_matrix().to_4x4())
led=mat('twin led',(1,1,1),emit=260); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0065,segments=10,ring_count=6); o=bpy.context.object; ld=o.data; ld.materials.append(led); D.objects.remove(o); add('twin led',ld,CC,Matrix.Translation((-.285,.30,1.155))); spot('twin led beam',(-.285,.285,1.155),(.42,-1,.0),(.9,.95,1),7,58,CC,.01)
# his bag on the asphalt, tangerines everywhere
inst('bag on road',BAG,env,PL(sc-3.6,1.28,.085,40)@Matrix.Rotation(math.radians(83),4,'Y'))
tan=mat('Tangerine',(.95,.30,.02),.45,bump=(260,.25,.002)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.031,segments=20,ring_count=12); o=bpy.context.object; tm=o.data; tm.materials.append(tan); tm.polygons.foreach_set('use_smooth',[True]*len(tm.polygons)); D.objects.remove(o)
for i in range(13): add('tangerine',tm,env,PL(sc-3.6+random.gauss(-.25,.55),1.18+random.gauss(-.05,.33),.028)@Matrix.Scale(random.uniform(.85,1.1),4))
# ================= hejleh, after the reference photos: mirror mosaic, red / turquoise / clear bulbs, white feathers, the printed photo
HE=add('HEJLEH',None,env,HM)
clear=mat('mirror clear',(.86,.88,.9),.09,1); mgreen=mat('mirror green',(.05,.55,.28),.12,1); mblue=mat('mirror blue',(.08,.25,.75),.12,1); mgold=mat('mirror gold',(.85,.55,.18),.14,1); grout=mat('grout',(.05,.05,.055),.7); white=mat('white frame',(.34,.34,.33),.55,vary=.3); blue=mat('blue paint',(.04,.30,.62),.5)
V=[];FA=[];MI=[]
def quad(P,mi): k=len(V); V.extend(P); FA.append(tuple(range(k,k+len(P)))); MI.append(mi)
def tile(c,t,u,n,w,h,mi,dia=True):
    a,b=random.gauss(0,.055),random.gauss(0,.055); pts=[(-w,0),(0,-h),(w,0),(0,h)] if dia else [(-w,-h),(w,-h),(w,h),(-w,h)]
    quad([c+t*x+u*y+n*(a*x+b*y) for x,y in pts],mi)
def cone(r0,z0,r1,z1,nc,nr,pat,off=.004,a0=0,a1=2*math.pi):
    for j in range(nr*2-1):
        zf=(j+1)/(nr*2); r=r0+(r1-r0)*zf; z=z0+(z1-z0)*zf
        for i in range(nc):
            a=a0+(i+(.5 if j%2 else 0))/nc*(a1-a0); e=Vector((math.cos(a),math.sin(a),0)); t=Vector((-math.sin(a),math.cos(a),0)); u=(e*(r1-r0)+Vector((0,0,z1-z0))).normalized(); n=t.cross(u)
            tile(e*(r+off)+Vector((0,0,z)),t,u,n,(a1-a0)*r/nc*.47,math.hypot(r1-r0,z1-z0)/(nr*2)*.93,pat(i,j))
def lathe(rings,m,name,n=64):
    v=[];f=[]
    for r,z in rings: v+=[(r*math.cos(k/n*2*math.pi),r*math.sin(k/n*2*math.pi),z) for k in range(n)]
    for i in range(len(rings)-1): f+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    add(name,mesh(name,v,f,m,True),HE)
band=lambda i,j:(1 if j%2 else 0); flare=lambda i,j:(0 if (i*3+j)%7 else (1 if j%4<2 else 3))
lathe([(.50,1.10),(.545,1.10),(.545,1.20),(.52,1.20),(.80,1.66),(.845,1.66),(.845,1.76),(.80,1.76),(.80,1.72),(.50,1.16)],grout,'h grout')
for r,z in((.552,1.10),(.552,1.20),(.852,1.655),(.852,1.765)): bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.011,major_segments=72,minor_segments=8,location=(0,0,z)); o=bpy.context.object; me=o.data; me.materials.append(white); D.objects.remove(o); add('h ring',me,HE,Matrix.Translation((0,0,z)))
cone(.548,1.105,.548,1.195,44,2,band); cone(.522,1.205,.80,1.65,40,7,flare); cone(.848,1.665,.848,1.755,64,2,band)
# black cloth hangs from the lower ring to the ground
cl=mat('black cloth',(.012,.012,.013),.9,bump=(40,.4,.01)); v=[];f=[];n=160
for z,rr in((1.115,.535),(.95,.545),(.6,.575),(.25,.60),(.03,.63)):
    for k in range(n):
        a=k/n*2*math.pi; q=(1.115-z)*.055*math.sin(a*17+math.sin(a*5)*1.4)+(1.115-z)*.03*noise.noise(Vector((math.cos(a)*3,math.sin(a)*3,z))); v.append(((rr+q)*math.cos(a),(rr+q)*math.sin(a),z))
for i in range(4): f+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
add('h cloth',mesh('h cloth',v,f,cl,True),HE)
# crown of pointed panels
OUT=[(-.12,0),(-.18,.09),(-.195,.22),(-.13,.36),(-.05,.44),(0,.54),(.05,.44),(.13,.36),(.195,.22),(.18,.09),(.12,0)]
def inside(x,y,s=.86):
    c=False; P=[(a*s,.02+b*s) for a,b in OUT]
    for i in range(len(P)):
        (x1,y1),(x2,y2)=P[i],P[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
for k in range(12):
    a=k/12*2*math.pi+math.pi/12; e=Vector((math.cos(a),math.sin(a),0)); t=Vector((-math.sin(a),math.cos(a),0)); z=Vector((0,0,1)); o=e*.83+z*1.76
    v=[o+t*x+z*y for x,y in OUT]+[o+t*x+z*y-e*.02 for x,y in OUT]; m_=len(OUT); add('h crown',mesh('hc',v,[tuple(range(m_)),tuple(range(2*m_-1,m_-1,-1))]+[(i,(i+1)%m_,m_+(i+1)%m_,m_+i) for i in range(m_)],white),HE)
    for i in range(-5,6):
        for j in range(0,13):
            x=i*.042+(.021 if j%2 else 0); y=.02+j*.038
            if inside(x,y): tile(o+t*x+z*y+e*.006,t,z,e,.0195,.035,1 if (abs(x)<.045 and abs(y-.2)<.05) else (3 if (i+j)%6==0 else 0))
    aa=a+math.pi/12; e2=Vector((math.cos(aa),math.sin(aa),0)); add('h spike',boxm('hs',(.815,-.016,1.76),(.835,.016,2.12),white),HE,Matrix.Rotation(aa,4,'Z'))
me=mesh('mosaic',V,FA,[clear,mgreen,mblue,mgold]); me.polygons.foreach_set('material_index',MI); add('h mosaic',me,HE)
# bulbs
bpy.ops.mesh.primitive_uv_sphere_add(radius=.031,segments=14,ring_count=9); o=bpy.context.object; b0=o.data; D.objects.remove(o); hold=mat('bulb holder',(.04,.04,.04),.6)
BM={}
for n,c,e in(('red',(1,.03,.015),17),('turq',(.02,.90,.55),13),('warm',(1,.56,.19),25)):
    m=mat('bulb '+n,c,emit=e); q=b0.copy(); q.materials.clear(); q.materials.append(m); q.polygons.foreach_set('use_smooth',[True]*len(q.polygons)); BM[n]=(q,m)
hm_=boxm('hold',(-.045,-.013,-.013),(-.02,.013,.013),hold)
def bulb(kind,r,a,z):
    M=Matrix.Rotation(a,4,'Z')@Matrix.Translation((r,random.gauss(0,.008),z+random.gauss(0,.01))); add('bulb',BM[kind][0],HE,M); add('holder',hm_,HE,M)
A=math.radians
for k in range(16): bulb(('red','warm')[k%2],.62,k/16*2*math.pi+A(11),1.15)
for k in range(20): bulb(('turq','red','warm','turq')[k%4],.925,k/20*2*math.pi+A(9),1.71)
for k in range(12): bulb('red' if k%3 else 'warm',.89,k/12*2*math.pi,2.02)
for sg in(-1,1):
    for j,z in enumerate((1.27,1.38,1.49,1.60)): bulb('turq',.60+(z-1.2)*.60+.06,sg*A(27+(j%2)*7),z)
    for j,z in enumerate((1.32,1.46,1.58)): bulb(('warm','red','warm')[j],.60+(z-1.2)*.60+.06,sg*A(52+j*9),z); bulb('turq',.60+(z-1.2)*.60+.06,sg*A(86+j*9),z)
for n,(q,m) in BM.items():       # tired generator: the bulbs breathe a little and drop out for a moment
    es=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; e0=es.default_value
    for f in range(int(F(41.7))-SHIFT,N2+2):
        t=(f-1)/FPS+JO; g=1+.10*nz_(t,31+len(n),3.1)+.06*nz_(t,44,9); g*=.18 if 49.7<=t<49.84 else .55 if 49.84<=t<49.95 else 1; es.default_value=e0*g; es.keyframe_insert('default_value',frame=f)
# feathers
fea=mat('feather',(.86,.86,.84),.9); v=[];f=[]
for k in range(30):
    a=k/30*2*math.pi+random.gauss(0,.04); e=Vector((math.cos(a),math.sin(a),0)); t=Vector((-math.sin(a),math.cos(a),0)); L=random.uniform(.55,.72); r0=.70 if k%2 else .60; bend=random.uniform(.16,.34); ns=14; base=len(v)
    for i in range(ns+1):
        u=i/ns; c=e*(r0+bend*u*u)+Vector((0,0,2.12+L*(u-.18*u*u*u)))+t*random.gauss(0,.004); wd=.075*math.sin(math.pi*min(1,.10+.86*u))**.6*(1+random.uniform(-.22,.22))
        v+=[c-t*wd,c+e*.012,c+t*wd]
    for i in range(ns): b=base+3*i; f+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4)]
add('h feathers',mesh('feathers',v,f,fea,True),HE)
# the paper
pap=mat('paper',(.8,.8,.8),.75); ti=pap.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=D.images.load(HERE+'/paper.png'); ti.image.pack(); pap.node_tree.links.new(ti.outputs[0],pap.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
z0,z1,r0,r1=1.165,1.715,.645,.86; me=mesh('paper',[(r0,-.21,z0),(r0,.21,z0),(r1,.21,z1),(r1,-.21,z1)],[(0,1,2,3)],pap); ul=me.uv_layers.new()
for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): ul.data[i].uv=q
add('paper',me,HE)
l=D.lights.new('photo lamp','AREA'); l.size=.12; l.energy=1.5; l.color=(1,.86,.66); add('photo lamp',l,HE,Matrix.Translation((1.25,.10,1.12))@Vector((-.5,-.10,.33)).to_track_quat('-Z','Y').to_matrix().to_4x4())
EX=[(3.6,1.0),(11,1.42),(14.6,1.42),(18,1.0),(32.5,1.0),(33.87,.805),(35.5,.55),(37.3,-.45),(38.6,-1.0),(40.4,-1.15),(42.6,.4),(45.0,1.05),(60,1.05)]
for f in range(1,N2+2): S.view_settings.exposure=interp(EX,(f-1)/FPS); S.view_settings.keyframe_insert('exposure',frame=f)
# a second print of the photo on the side that faces the road, and no bulbs hanging over it
P2=Matrix.Rotation(math.radians(-72),4,'Z'); add('paper side',D.objects['paper'].data,HE,P2); add('photo lamp side',D.lights['photo lamp'],HE,P2@D.objects['photo lamp'].matrix_basis)
for o in list(HE.children):
    if o.name.startswith(('bulb','holder')):
        q=o.matrix_basis.translation; a_=math.degrees(math.atan2(q.y,q.x))
        if -90<a_<-54 and 1.21<q.z<1.67 and math.hypot(q.x,q.y)>.3: o.hide_render=True
rf=refl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']      # the last thing that happens: the old headlamps die
for t,e in((0,1.2),(51.3,1.2),(54.3,0),(56,0)): rf.default_value=e; rf.keyframe_insert('default_value',frame=round(F(t)))
# show things only while they can be seen: faster frames
def only(objs,a,b):
    for o in objs:
        if o.hide_render: continue
        for f,h in((1,not a<=1),(a,False),(b,True)):
            if f>=1: o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
only([HE]+list(HE.children),470,N2+5); only([CC]+list(CC.children)+[o for o in D.objects if o.name.startswith(('bag on road','tangerine'))],1,500)
only([men[0][0],men[0][1]],1,300)
for f in range(505,690,15):
    c=npos[f-1].inverted()@HM.translation; print('SHRINE f',f,'x %.1f y %.2f'%(c.x,c.y),end=' | ')
print()
# ================= render settings stay as in the road test
S.cycles.samples=32; S.cycles.denoising_use_gpu=True; S.render.use_persistent_data=True; S.render.resolution_percentage=70; S.frame_start=1
S.frame_set(42); bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/film2.blend',compress=True); print('SAVED',N2,'objects',len(D.objects))
# fast motion check: no fog, no glass, flat shading
for o in D.objects:
    if o.name.startswith('fog') or (o.type=='MESH' and any(m and m.name.startswith('12 ') for m in o.data.materials)): o.hide_render=True
S.render.engine='BLENDER_WORKBENCH'; sh=S.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; S.render.use_motion_blur=False; S.render.resolution_percentage=33; S.view_settings.view_transform='Standard'; S.view_settings.exposure=0
if S.animation_data and S.animation_data.action:
    for fc in fcs(S):
        if 'exposure' in fc.data_path:
            for k in fc.keyframe_points: k.co.y=0; k.handle_left.y=0; k.handle_right.y=0
for m in D.materials:
    b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if b: m.diffuse_color=b.inputs['Base Color'].default_value
D.materials['paper'].diffuse_color=(.9,.9,.9,1)
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/preview2.blend',compress=True); print('PREVIEW')
