# person.py: one rigged male body with finger bones, from the CC0 "Human Base Meshes" of Blender Studio. Out: person.blend (already in this folder, so build.py doesn't run this)
# To run it, unzip https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip into scene/human/
import bpy,heapq,math
from mathutils import Vector,Matrix
src='human/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src) as (a,b): b.objects=['GEO-body_male_realistic','GEO-body_male_realistic.eye.L','GEO-body_male_realistic.eye.R']
S=bpy.context.scene
body,eL,eR=b.objects
for o in b.objects: S.collection.objects.link(o)
off=body.location.copy(); body.location=(0,0,0)
for n,e,x in(('eyeL',eL,.033),('eyeR',eR,-.033)):
    e.parent=None; e.matrix_world=Matrix.Translation((x,-.122,1.574))@Matrix.Scale(.862,4); e.name=n
body.name='body'
bpy.context.view_layer.update()
print('EYE',eL.matrix_world.translation, eR.matrix_world.translation)
me=body.data; V=[v.co.copy() for v in me.vertices]
adj=[[] for _ in V]
for e in me.edges:
    i,j=e.vertices; d=(V[i]-V[j]).length; adj[i].append((j,d)); adj[j].append((i,d))
def geo(srcs,ok=None,maxd=9):
    D={s:0 for s in srcs}; h=[(0,s) for s in srcs]
    while h:
        d,i=heapq.heappop(h)
        if d>D[i]: continue
        for j,w in adj[i]:
            nd=d+w
            if nd<maxd and (ok is None or ok(j)) and nd<D.get(j,9): D[j]=nd; heapq.heappush(h,(nd,j))
    return D
def cen(pred): 
    p=[v for v in V if pred(v)]; return sum(p,Vector())/len(p)
def section(x,z,r=.09,h=.02): # centroid of an arm section around x,z
    return cen(lambda v:abs(v.z-z)<h and abs(v.x-x)<r)
wrist=section(.385,.872,.06,.012); elbow=section(.30,1.10,.07,.015)
sh=Vector((.175,section(.2,1.33,.06,.02).y,1.335))
print('WR',wrist,'EL',elbow,'SH',sh)
ax=(wrist-elbow).normalized()
hand=[i for i,v in enumerate(V) if v.x>.3 and (v-wrist).dot(ax)>-.005 and v.z<.95]
hs=set(hand); start=[i for i in hand if (V[i]-wrist).dot(ax)<.008]
D=geo(start,lambda j:j in hs)
rem=dict(D); tips=[]
for k in range(4):
    t=max(rem,key=rem.get); tips.append(t); near=geo([t],lambda j:j in hs,.056)
    for n in near: rem.pop(n,None)
    print('TIP',k,V[t],round(D[t],3))
lm=[]
for i in D:
    if D[i]<.07: continue
    n=geo([i],lambda j:j in hs,.03)
    if all(D.get(j,0)<=D[i] for j in n) and all((V[i]-V[t]).length>.02 for t in tips): lm.append(i); print('LM',V[i],round(D[i],3))
tips.append(max(lm,key=lambda i:-V[i].x+D[i]*.2))
print('THUMBTIP',V[tips[-1]])
F=[]
for t in tips:
    d=geo([t],lambda j:j in hs,.06)
    def ring(l): 
        p=[V[i] for i,x in d.items() if abs(x-l)<.004]; return sum(p,Vector())/len(p)
    F.append((V[t].copy(),ring(.026),ring(.047)))
# thumb = tip most separated along -y/least far; order rest by y
thumb=F.pop(4); F.sort(key=lambda f:f[2].y)
names=['index','middle','ring','pinky']
fc=sum((f[2] for f in F),Vector())/4
fdir=(fc-wrist).normalized(); across=(F[3][2]-F[0][2]).normalized()
pn=fdir.cross(across).normalized()
if pn.x>0: pn=-pn   # palm of the left hand faces the body
print('PALM',pn,'thumb',thumb)
arm=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',arm); S.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT'); E=arm.edit_bones
def B(n,h,t,p=None,con=False,roll=None):
    b=E.new(n); b.head=h; b.tail=t
    if p: b.parent=E[p]; b.use_connect=con
    if roll is not None: b.align_roll(roll)
    return b
fwd=Vector((0,-1,0))
B('pelvis',(0,.0,.88),(0,.01,1.0),roll=fwd); B('spine',(0,.01,1.0),(0,.02,1.18),'pelvis',True,fwd); B('chest',(0,.02,1.18),(0,.03,1.40),'spine',True,fwd)
B('neck',(0,.02,1.40),(0,-.01,1.50),'chest',False,fwd); B('head',(0,-.01,1.50),(0,-.01,1.68),'neck',True,fwd)
for s,sg in(('L',1),('R',-1)):
    m=lambda v:Vector((v.x*sg,v.y,v.z)); P=m(pn)
    B('clav.'+s,m(Vector((.03,-.01,1.39))),m(sh),'chest',False,fwd)
    B('uarm.'+s,m(sh),m(elbow),'clav.'+s,True,fwd); B('farm.'+s,m(elbow),m(wrist),'uarm.'+s,True,fwd)
    B('hand.'+s,m(wrist),m(wrist+(fc-wrist)*.62),'farm.'+s,True,P)
    for n,(t,dp,pp) in zip(names,F):
        mcp=pp+(pp-dp).normalized()*.018+(wrist-pp).normalized()*.022
        B(f'{n}1.{s}',m(mcp),m(pp),'hand.'+s,False,P); B(f'{n}2.{s}',m(pp),m(dp),f'{n}1.{s}',True,P); B(f'{n}3.{s}',m(dp),m(t),f'{n}2.{s}',True,P)
    t,dp,pp=thumb; cm=wrist.lerp(pp,.35); 
    B('thumb1.'+s,m(cm),m(pp),'hand.'+s,False,P); B('thumb2.'+s,m(pp),m(dp),'thumb1.'+s,True,P); B('thumb3.'+s,m(dp),m(t),'thumb2.'+s,True,P)
    hy=.0
    B('thigh.'+s,m(Vector((.09,hy,.87))),m(Vector((.125,.0,.47))),'pelvis',False,fwd); B('shin.'+s,m(Vector((.125,.0,.47))),m(Vector((.17,.04,.08))),'thigh.'+s,True,fwd); B('foot.'+s,m(Vector((.17,.04,.08))),m(Vector((.19,-.12,.02))),'shin.'+s,True)
bpy.ops.object.mode_set(mode='OBJECT')
mr=[m for m in body.modifiers if m.type=='MULTIRES'][0]; mr.levels=1; mr.render_levels=1
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
body.modifiers.move(len(body.modifiers)-1,0)
# HEADRIGID: face and skull follow the head bone only, so hair, eyes and moustache stay in place when he turns
hg=body.vertex_groups['head'].index
for v in me.vertices:
    z,y=v.co.z,v.co.y
    if abs(v.co.x)>.12 or z<1.43: continue
    lo=1.455 if y<-.05 else 1.49
    k=min(1,max(0,(z-lo+.025)/.04))
    if k<=0: continue
    d={g.group:g.weight for g in v.groups}; s_=sum(d.values()) or 1
    for gi,w in d.items(): body.vertex_groups[gi].add([v.index],w/s_*(1-k),'REPLACE')
    body.vertex_groups['head'].add([v.index],d.get(hg,0)/s_*(1-k)+k,'REPLACE')
un=sum(1 for v in me.vertices if not v.groups); print('UNWEIGHTED',un,[m.type for m in body.modifiers])
for e in(eL,eR):
    mw=e.matrix_world.copy(); e.parent=rig; e.parent_type='BONE'; e.parent_bone='head'; bpy.context.view_layer.update(); e.matrix_world=mw
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//person.blend') if bpy.data.filepath else __import__('os').getcwd()+'/person.blend')
