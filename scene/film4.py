# film4.py: back to the first road test. Night, fog all the way, one take from the front seat: radio, a taxi pulled over (man with a torch), then oncoming cars and dim signs, the hejleh, the tunnel whose lamps go out one by one, black.
# Out: film4.blend. Order of parts: road, cabin, side, tunnel, camera. Reuses functions of film2.py / film3.py by slicing them out.
import bpy,bmesh,math,random,os,sys
import numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler,noise
random.seed(11); np.random.seed(11)
HERE=os.getcwd(); FPS=15; TX=HERE+'/tx/'
bpy.ops.wm.open_mainfile(filepath=HERE+'/r2_base.blend')
S=bpy.context.scene; D=bpy.data; col=D.collections['FILM']; env=D.objects['ROAD (moves)']; I4=Matrix(); root=D.objects['Peykan | Move car']
upd=lambda:bpy.context.view_layer.update()
F=lambda t:1+t*FPS
SRC=open(HERE+'/film2.py').read(); SR3=open(HERE+'/film3.py').read()
def piece(a,b,src=None): s=src or SRC; i=s.index(a); return s[i:s.index(b,i)]
exec(piece('def smooth(u)','# ================= timing'))
# ================= the clock. Song «مرا ببوس» plays without a cut: record second = film second + 50.5
# 15.6 مرا ببوس | 22.5 مرا ببوس | 27.8-31 برای آخرین بار | 34.8-38.4 تو را خدا نگهدار | 41.7-45.1 که می‌روم به سوی سرنوشت | 49.5-52.4 بهار ما گذشته | 56.5-59.4 گذشته‌ها گذشته | 61.7-65.5 منم به جستجوی سرنوشت
T_MAN,T_TX,T_SH,T_PORT=10.6,11.5,45.9,52.6; T_OUT0,T_OUT1,T_DIE,END=57.9,61.85,63.35,64.4; SHA=12.7      # SHA: the oncoming cars and signs start this much later than in the first cut, the man comes first
SIGNS=dict(chalus=20.2,rock=26.0,tunnel=41.2,lights=50.3); CHEV=(30.9,31.45,32.0,32.55,33.1)
ONC=[(17.4,'sedan'),(23.4,'truck'),(29.4,'oneeye'),(35.0,'flash'),(38.0,'sedan2'),(42.6,'sedan')]
N=int(round(END*FPS)); S.frame_start=1; S.frame_end=N
VK=[(0,9.7),(4.35,9.7),(7.05,8.0),(9.45,5.3),(10.35,4.5),(12.45,4.5),(14.85,8.0),(16.85,9.6),(42.2,9.6),(44.4,6.6),(45.2,5.6),(46.6,5.6),(49.2,9.3),(52.6,9.9),(80,9.9)]
dist=[0.0]
for f in range(1,int((END+9)*FPS)): dist.append(dist[-1]+interp(VK,f/FPS)/FPS)
def sn(t): q=min(len(dist)-1.001,max(0,t*FPS)); i=int(q); return dist[i]+(dist[i+1]-dist[i])*(q-i)
at=lambda t: sn(t)+.1                                          # road position that goes past the phone at time t
KT=[(0,1/120),(1.7,1/120),(3.2,0),(15.1,0),(16.3,-1/150),(18.5,-1/150),(19.7,1/120),(22.3,1/120),(23.3,0),(25.1,0),(26.1,-1/85),(29.1,-1/85),(30.3,1/58),(33.7,1/58),(34.9,0),(35.9,-1/75),(37.4,-1/75),(38.8,1/64),(41.2,1/64),(42.4,0),(48.2,0),(49.0,-1/95),(50.8,-1/95),(51.8,0),(84,0)]
KK=[(sn(t),k) for t,k in KT]; DS=.1; S0=-60.0; SE=sn(END)+95; nS=int((SE+30-S0)/DS); cx=np.zeros(nS+1); cy=np.zeros(nS+1); ph=np.zeros(nS+1); cx[0]=-S0
for i in range(nS):
    s=S0+i*DS; k=interp(KK,s) if s>0 else 0; ph[i+1]=ph[i]+k*DS; a=(ph[i]+ph[i+1])/2; cx[i+1]=cx[i]-math.cos(a)*DS; cy[i+1]=cy[i]-math.sin(a)*DS
exec(piece('def CP(s):','LAT=['))
sman,sc,sh,sp=[at(t) for t in(T_MAN,T_TX,T_SH,T_PORT)]; yc=2.95; sp+=1; se=SE+20
LATK=[(T_TX-5.0,0),(T_TX-1.9,-.60),(T_TX+1.5,-.60),(T_TX+3.6,0),(T_SH-2.8,0),(T_SH-.8,-.35),(T_SH+.7,-.35),(T_SH+3,0)]
npos=[]; steer=[]
for f in range(1,N+3):
    t=(f-1)/FPS; s=sn(t); la=interp(LATK,t); dl=(interp(LATK,t+.05)-interp(LATK,t-.05))/.1; v=max(.3,interp(VK,t))
    npos.append(Matrix.Translation(W(s,la))@Matrix.Rotation(CP(s)[2]-math.atan2(dl,v),4,'Z')); steer.append(interp(KK,s+1.5))
snew=dist
env.animation_data_clear(); env.rotation_mode='XYZ'
for f in range(1,N+2):
    E=npos[f-1].inverted(); env.location=E.translation; env.rotation_euler=E.to_euler('XYZ',env.rotation_euler); env.keyframe_insert('location',frame=f); env.keyframe_insert('rotation_euler',frame=f)
lin(env); print('S: length %.0f'%sn(END),'man %.0f taxi %.0f hejleh %.0f portal %.0f'%(sman,sc,sh,sp))
exec(piece('def only(objs','PARTS=',SR3))
nz_=lambda t,s,f:noise.noise(Vector((t*f,s*11.3,4.2)))
rj=random.Random(8); JOLT=[(rj.uniform(0,END),rj.uniform(.4,1)*rj.choice((-1,1))) for _ in range(22)]+[(T_PORT+.1,1.2)]      # holes in the road: camera, mirror and beads feel the same ones
PARTS=os.environ.get('PARTS','road,cabin,dash,beads,side,tunnel,camera').split(',')
for p_ in('road','cabin','dash','beads','side','tunnel','camera'):
    if p_ in PARTS: exec(compile(open(HERE+'/f4_%s.py'%p_).read(),'f4_%s.py'%p_,'exec')); print('PART',p_,'objects',len(D.objects))
for m in D.materials:
    b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if b: b.inputs['Subsurface Weight'].default_value=0
# haze on the glass: one pattern over the whole car, so that this file and the joined one (flatten.py) give the same picture
g_=[m for m in D.materials if m.name.startswith('12 ')][0].node_tree; a_=g_.nodes.new('ShaderNodeTexCoord'); a_.object=root; b_=g_.nodes.new('ShaderNodeVectorMath'); b_.operation='MULTIPLY_ADD'; b_.inputs[1].default_value=(.4509,.4801,.5); b_.inputs[2].default_value=(.5,.5,.5); g_.links.new(a_.outputs['Object'],b_.inputs[0]); g_.links.new(b_.outputs[0],[n for n in g_.nodes if n.type=='TEX_NOISE'][0].inputs['Vector'])
c=S.cycles; c.samples=16; c.volume_bounces=1; c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; c.use_denoising=True; c.denoising_use_gpu=True; S.render.use_persistent_data=False; S.render.resolution_percentage=67; S.render.filepath='//frames/'      # what the film was rendered with
S.frame_set(1); bpy.ops.object.select_all(action='DESELECT')
# ================= what you see when you open the file: the taxi and the man, through the phone. The fog boxes are only outlines there, or they would hide the road
for m in D.materials:
    b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if b: e_=min(1,b.inputs['Emission Strength'].default_value); m.diffuse_color=(*[min(1,max(c_**.55,e_*q_)) for c_,q_ in zip(b.inputs['Base Color'].default_value[:3],b.inputs['Emission Color'].default_value[:3])],m.diffuse_color[3])
    for n_ in (m.node_tree.nodes if m.node_tree else []):
        if n_.type=='TEX_IMAGE': m.node_tree.nodes.active=n_
for o in D.objects:
    if o.name.startswith('fog'): o.display_type='BOUNDS'
for w_ in D.screens:
    for a_ in w_.areas:
        if a_.type!='VIEW_3D': continue
        v_=a_.spaces.active; v_.region_3d.view_perspective='CAMERA'; v_.clip_start=.01; v_.clip_end=3000; v_.shading.type='SOLID'; v_.shading.color_type='TEXTURE'; v_.shading.show_cavity=True; q_=v_.overlay; q_.show_extras=q_.show_relationship_lines=q_.show_floor=q_.show_axis_x=q_.show_axis_y=False
S.frame_set(round(F(9.0)))
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/'+os.environ.get('OUT','film4.blend'),compress=True); print('SAVED',N,'frames, objects',len(D.objects))
