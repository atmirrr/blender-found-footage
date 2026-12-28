# f4_camera.py: the phone, back where the two first stills were taken: mirror and beads on the left, black dashboard below, the road lost in fog. Leans in only for the taxi and the hejleh. Plus exposure, wipers, headlamps and what a cheap lens does to lamps
cam=S.camera; cd=cam.data; cam.animation_data_clear(); cd.animation_data_clear(); cd.clip_end=3000; cd.clip_start=.01
A0=(.165,.285,1.10); A1=(.155,.30,1.102); B0=(-.265,.338,1.157)
tB=T_MAN-28.75; tA=SHA; tC=T_SH-43.3; mv_=lambda K,d: [(k[0]+d,*k[1:]) for k in K]
CK=[(0,A0,186.5,-8.2),(1.6,A0,187.5,-8.8),(3.0,(.165,.29,1.10),186,-6),(4.4,A1,182.5,-1.2)]
# the man and the taxi
CK+=mv_([(24.0,(-.02,.32,1.13),179,.6),(25.6,(-.24,.34,1.155),175.5,1.2),(27.2,(-.29,.345,1.16),169,1.2),(28.0,(-.28,.33,1.168),160,.7),(28.45,(-.25,.32,1.173),141,.3),(28.8,(-.22,.30,1.176),113,-.5),(29.3,(-.21,.28,1.178),99,-2.4),(29.75,(-.20,.262,1.18),86,-3.4),(30.0,(-.20,.262,1.18),85,-3.2),(30.95,(-.26,.32,1.162),160,1.2),(31.6,(-.26,.335,1.157),181.5,1.6)],tB)      # the look at the taxi felt too long: about a second shorter
# back in the seat: cars from the other side, signs, bends
CK+=[(16.4,(-.08,.32,1.13),183,.6),(18.2,(.10,.31,1.11),180.5,-.2)]+mv_([(7.0,A1,179.5,-.5),(9.3,A1,182,0),(10.45,(.15,.30,1.105),189,-.4),(11.4,A1,184,.1),(13.1,A1,177.5,.3),(15.6,A1,180,0),(16.7,A1,186,-.2),(18.0,(.15,.305,1.10),181,0),(20.4,(.12,.31,1.108),176.5,.2),(22.2,(.10,.31,1.112),183.5,0)],tA)
# hejleh, tunnel
CK+=[(36.7,(.11,.31,1.11),180.5,.2),(38.0,(.11,.31,1.11),183.5,0)]+mv_([(38.8,(.12,.31,1.107),177.5,.2),(40.4,(.0,.32,1.125),181,.8),(41.3,(-.20,.34,1.152),178,1.5),(43.3,(-.42,.35,1.175),62,2),(44.1,(-.28,.33,1.165),158,1.6),(44.7,(-.26,.335,1.157),181.5,1.4),(46.4,(-.05,.32,1.13),182.5,.6),(48.0,(.12,.31,1.107),181,.2),(50.0,A1,180,.7),(52.4,A1,182.5,1.1),(55.1,A1,180,.7),(56.6,(.12,.305,1.105),179,.6),(59.4,(.08,.31,1.11),180,.5),(63,(.08,.31,1.11),181,-.6)],tC)
assert all(p[0]<q[0] for p,q in zip(CK,CK[1:])),[k[0] for k in CK]
def pick(CK,t):
    for a,b in zip(CK,CK[1:]):
        if t<=b[0]: break
    u=smooth((t-a[0])/(b[0]-a[0])); return Vector(a[1]).lerp(Vector(b[1]),u),a[2]+(b[2]-a[2])*u,a[3]+(b[3]-a[3])*u
def look_at(P,f,p): d=npos[f-1].inverted()@P-p; return math.degrees(math.atan2(d.y,d.x))%360, math.degrees(math.atan2(d.z,d.xy.length))
MANP=PL(sman,2.02)@Vector((0,0,1.42)); TXP=PL(sc,yc,0,-5)@Vector((.15,-.3,.98))
def shrine_dir(f,p):
    c=npos[f-1].inverted()@HC; d=c-p; k=.74/d.xy.length; d=Vector((d.x*(1-k),d.y*(1-k),d.z)); return math.degrees(math.atan2(d.y,d.x))%360, math.degrees(math.atan2(d.z,d.xy.length))
TR_=next(t for t,k in ONC if k=='truck'); CALM=[(0,.8),(4,.9),(T_MAN-1.25,1),(T_MAN+.25,.75),(T_MAN+2.25,.8),(T_MAN+4.25,1),(TR_-.9,1),(TR_-.2,1.9),(TR_+.3,1.7),(TR_+1.3,1),(T_SH-1.8,.9),(T_SH-1.0,.6),(T_SH+.1,.7),(T_SH+1.7,1),(END+2,1)]
LENS=28.5; rj=random.Random(8); JOLT=[(rj.uniform(0,END),rj.uniform(.4,1)*rj.choice((-1,1))) for _ in range(22)]+[(T_PORT+.1,1.2)]
for f in range(1,N+3):
    t=(f-1)/FPS; p,y,pt_=pick(CK,t); lens=LENS
    w=smooth((t-T_MAN+2.25)/1.3)*(1-smooth((t-T_MAN-1.22)/.72))
    if w>0:
        a1=look_at(MANP,f,p); a2=look_at(TXP,f,p); u=smooth((t-T_MAN+.13)/.55); ty=max(56,a1[0]+(a2[0]-a1[0])*u); tp_=a1[1]+(a2[1]-a1[1])*u; y+=(ty-y)*w*.93; pt_+=(tp_-pt_)*w*.7
    if 'HC' in globals():
        w=smooth((t-T_SH+2.7)/1.1)*(1-smooth((t-T_SH-.30)/.65))
        if w>0:
            q=Vector((-.29,.345,1.16)).lerp(Vector((-.47,.37,1.175)),smooth((t-T_SH+2.2)/1.2)); ly,lp=shrine_dir(f,q); ly=max(ly,50); p=p.lerp(q,w); y+=(ly-y)*w; pt_+=(lp-pt_)*w
        if T_SH-2.25<=t<T_SH-1.90: lens=39
        elif T_SH-1.90<=t<T_SH-1.05: lens=50
        elif T_SH-1.05<=t<T_SH-.85: lens=39
    k=interp(CALM,t); j=sum(a*math.exp(-max(0,t-t0)*7)*math.sin((t-t0)*31)*(t>=t0) for t0,a in JOLT if t-1.2<t0<=t)
    q=Vector((nz_(t,1,1.1)*.010,nz_(t,2,1.3)*.012,nz_(t,3,1.7)*.010+nz_(t,4,6)*.004+nz_(t,21,2.2)*.010+.006*j))*k; dy=(nz_(t,5,.9)*3.0+nz_(t,6,4.2)*1.1)*k; dp=(nz_(t,7,1.1)*2.2+nz_(t,8,5)*1.2+.9*j)*k; ro=nz_(t,9,.7)*3.4+nz_(t,10,3.5)*.8-1.2
    zq=(LENS/lens)**.55; p=p+q; y+=dy*zq; pt_+=dp*zq
    cam.location=p; cam.rotation_euler=(math.radians(90+pt_),math.radians(ro),math.radians(y-90)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f); cd.lens=lens; cd.keyframe_insert('lens',frame=f)
lin(cam); lin(cd,'CONSTANT'); cd.dof.use_dof=False
# automatic exposure of a cheap phone: lamps push it down, then it needs a second to find the dark again
EXB=[(0,1.35),(3,1.30),(5,1.10),(T_MAN-1.75,1.10),(T_MAN-.45,1.0),(T_MAN+.45,.75),(T_MAN+2.25,.75),(T_MAN+4.25,1.05),(T_SH-4.3,1.0),(T_SH-2.7,.6),(T_SH-1.7,-.2),(T_SH-.4,-.75),(T_SH+.5,-.4),(T_SH+1.9,.85),(T_PORT-2.2,.75),(T_PORT-.7,.0),(T_PORT+.6,-.65),(T_PORT+2,-.85),(T_OUT0-.1,-.8),(T_OUT1-.65,-.5),(T_OUT1+.45,.75),(T_DIE+.25,1.0),(END+2.2,1.0)]
XF=HERE+'/f4_expo.txt'; XK=eval(open(XF).read()) if os.path.exists(XF) else None        # measured by expo4.py + expo4fit.py; the hand-made keys above are only the fallback
def ae(t):
    if XK: return interp(XK,t)+.04*nz_(t,33,1.4)
    e=interp(EXB,t)
    for tp,g in globals().get('ON_L',[]):
        if tp-2.2<t<tp+3: e-=1.2*g*(smooth((t-tp+2.1)/1.7) if t<tp else math.exp(-(t-tp)/.75))
    d=t-(T_MAN-1.5); e-=.35*math.exp(-(d/1.6)**2); return e+.05*nz_(t,33,1.4)
for f in range(1,N+3): S.view_settings.exposure=ae((f-1)/FPS); S.view_settings.keyframe_insert('exposure',frame=f)
# our own lamps
for o in D.objects:
    if o.name.startswith('headlamp'):
        for t,a_,pw_ in((0,56,900),(T_MAN-7,56,900),(T_MAN-2.2,62,1020),(T_MAN+3,62,1020),(T_MAN+7,56,900),(T_PORT,56,900),(T_PORT+2,60,1100),(T_DIE,60,1100),(T_DIE+.09,60,260),(T_DIE+.17,60,820),(T_DIE+.30,60,90),(T_DIE+.38,60,500),(T_DIE+.52,60,0)): o.data.spot_size=math.radians(a_); o.data.energy=pw_; o.data.keyframe_insert("spot_size",frame=F(t)); o.data.keyframe_insert('energy',frame=F(t))
    if o.name.startswith('tail') and o.type=='LIGHT' and o.parent is None: keyval(o.data,[(0,45),(T_DIE,45),(T_DIE+.4,0)],'energy')
sp3=spot('side spill',(-1.75,.84,.62),(.16,1,.19),(1,.82,.55),0,125,None,.06); keyval(sp3.data,[(0,3),(T_MAN-3,3),(T_MAN-1.0,4),(T_MAN-.55,15),(T_MAN+.1,13),(T_MAN+.6,3),(T_TX+1.4,2.5),(T_TX+3,5),(T_SH-2,5),(T_SH-.6,3),(T_SH+2,5),(T_PORT-1,2),(T_PORT+1,0),(END,0)],'energy')
vb2=spot('verge beam',(-2.25,.66,.66),(-1,.24,.05),(1,.82,.55),0,18,None,.04,.8); keyval(vb2.data,[(T_MAN-4.6,0),(T_MAN-3.0,1200),(T_MAN-1.8,900),(T_MAN-1.0,300),(T_MAN-.4,50),(T_MAN+.1,0)],'energy')
exec(piece("root=D.objects['Peykan | Move car']; axis=",'# ================= the crashed twin').replace('SW=[3.2,6.6,13.8,17.5,21.1,28.4,32.0,35.3,43.0,46.7,50.4]','SW=[2.2,6.1,14.9,18.7,21.6,25.0,27.7,31.6,33.7,36.4,39.4,42.5,48.1,51.0]').replace('range(1,N2+2)','range(1,N+3)'))
# ================= the lens: glow, thin rays and a green ghost, computed on real brightness before the picture is squeezed into 8 bit
T=D.node_groups.new('Lens','CompositorNodeTree'); T.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); rl_n=T.nodes.new('CompositorNodeRLayers'); out_=T.nodes.new('NodeGroupOutput'); prev=rl_n.outputs['Image']
def glare(kind,**k):
    global prev
    g=T.nodes.new('CompositorNodeGlare'); g.inputs['Type'].default_value=kind; T.links.new(prev,g.inputs['Image'])
    for a_,v_ in k.items(): g.inputs[a_.replace('_',' ')].default_value=v_
    prev=g.outputs['Image']; return g
glare('Bloom',Threshold=1.5,Strength=.26,Size=.52,Saturation=.8); glare('Streaks',Threshold=16,Strength=.055,Streaks=4,Streaks_Angle=math.radians(33),Iterations=3,Fade=.87,Color_Modulation=.0,Saturation=.6,Clamp=True,Maximum=120); glare('Ghosts',Threshold=30,Strength=.010,Iterations=3,Color_Modulation=.3,Tint=(.35,1,.65,1),Clamp=True,Maximum=160)
T.links.new(prev,out_.inputs[0]); S.compositing_node_group=T; S.render.use_compositing=True

for o in D.objects:
    if o.name.startswith('Visor hinge'): o.hide_render=True
