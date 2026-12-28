# f3_road.py: asphalt, lines, rock wall (with the snow line towards Kandovan), rail, bank on the lake side, trees, night sky, moon, air
trees=[]
for o in list(env.children):
    n=o.name
    if n.startswith('tree'): b=o.data.splines[0].points[0].co; trees.append((o.data,Vector((b.x,b.y,0))))
    if n.startswith(('line','road','rock','rail','post','refl','tree')): D.objects.remove(o,do_unlink=True)
for o in list(D.objects):
    if o.name.startswith(('onc','ONCOMING')): D.objects.remove(o,do_unlink=True)
asph=D.materials['Wet asphalt']; paint=D.materials['Road paint']; rockm=D.materials['Rock']; steel=D.materials['Rail']; refl=D.materials['Reflector']
def ribbon(name,y0,y1,s0,s1,z,m,step=1.0):
    n=max(1,int(round((s1-s0)/step))); v=[];f=[]
    for i in range(n+1): s=s0+(s1-s0)*i/n; v+=[W(s,y0,z),W(s,y1,z)]
    for i in range(n): f.append((2*i,2*i+2,2*i+3,2*i+1))
    return add(name,mesh(name,v,f,m),env)
ribbon('road',-6.1,9,-40,SE,0,asph); ribbon('line R',1.89,2.01,-40,SE,.004,paint); ribbon('line L',-5.36,-5.24,-40,SE,.004,paint)
for k in range(-6,int(SE/6)):
    if sp-60<6*k<se+4: continue
    ribbon('dash',-1.81,-1.69,6*k,6*k+3,.004,paint)
ribbon('solid a',-1.90,-1.80,sp-60,se+4,.004,paint); ribbon('solid b',-1.70,-1.60,sp-60,se+4,.004,paint)       # no overtaking near the tunnel
asph.node_tree.nodes['Bump'].inputs['Strength'].default_value=.20
hump=lambda s,a,b,r: smooth((s-a+r)/r)*smooth((b+r-s)/r)
s_snow=at(33.6)
# snow lies on flat rock; how much is written into the UV of the wall
nt=rockm.node_tree; B_=nt.nodes['Principled BSDF']; lk=[l for l in nt.links if l.to_node==B_ and l.to_socket.name=='Base Color'][0]; src_=lk.from_socket
uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map='UVMap'; sx=nt.nodes.new('ShaderNodeSeparateXYZ'); geo=nt.nodes.new('ShaderNodeNewGeometry'); sz=nt.nodes.new('ShaderNodeSeparateXYZ'); n1=nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.7; n1.inputs['Detail'].default_value=5
tc_=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc_.outputs['Object'],n1.inputs['Vector']); nt.links.new(uvn.outputs[0],sx.inputs[0]); nt.links.new(geo.outputs['Normal'],sz.inputs[0])
def mth(op,a,b=None,c=None):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b,c)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: nt.links.new(q,n.inputs[i])
    return n.outputs[0]
mask=mth('ADD',mth('ADD',mth('MULTIPLY',sz.outputs[2],.9),mth('MULTIPLY',n1.outputs['Fac'],1.1)),mth('MULTIPLY',sx.outputs[0],1.0))
rmp=nt.nodes.new('ShaderNodeMapRange'); rmp.inputs[1].default_value=1.42; rmp.inputs[2].default_value=1.58; nt.links.new(mask,rmp.inputs[0]); mk_=mth('MULTIPLY',rmp.outputs[0],mth('MINIMUM',mth('MULTIPLY',sx.outputs[0],3.0),1.0))
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(mk_,mx.inputs[0]); nt.links.new(src_,mx.inputs[6]); mx.inputs[7].default_value=(.72,.76,.82,1); nt.links.new(mx.outputs[2],B_.inputs['Base Color'])
ZR=[-.2+.4*j for j in range(18)]; st=.55
while ZR[-1]<34: ZR.append(ZR[-1]+st); st*=1.42
nz=len(ZR)
def wall_y(s):
    return .35*hump(s,sman-4,sman+4,8)+1.45*hump(s,sc-5,sc+2.5,4)+1.5*hump(s,sh-5,sh+4,6)+27*hump(s,sA-13,sA+19,9)+sum(1.9*hump(s,at(t_)-2.5,at(t_)+2.5,6) for t_ in(T_SIGN,24.7,T_SIGN2,64.6))
def wall(name,s0,s1,side=1,snow=lambda s:0,yb=3.6,off=wall_y,rows=nz,fine=True):
    ss=[s0]; 
    while ss[-1]<s1: ss.append(ss[-1]+.26)
    v=[];uv=[]
    for s in ss:
        for j in range(rows):
            z=ZR[j]; hi=max(0,z-6.6); d=noise.fractal(Vector((-s*.35*side,z*.5,3+side)),1,2,5)*1.0+.16*noise.fractal(Vector((-s*2.1,z*2.3,9+side)),1,2,4)+hi*.16*noise.noise(Vector((s*.06,z*.08,2.2*side)))*3
            v.append(W(s,side*(yb+z*.25+hi*.62+d+off(s)),z)); uv.append((snow(s),0))
    f=[]
    for i in range(len(ss)-1):
        for j in range(rows-1): a=i*rows+j; f.append((a,a+rows,a+rows+1,a+1) if side>0 else (a,a+1,a+rows+1,a+rows))
    me=mesh(name,v,f,rockm,True); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([uv[l.vertex_index] for l in me.loops],np.float32).ravel()); return add(name,me,env)
snowk=lambda s: smooth((s-s_snow)/38)*.62
W1=wall('rock south',-40,sp,1,snowk); W2=wall('rock left',sp-46,sp,-1,snowk,yb=6.9,off=lambda s:26*(1-smooth((s-sp+46)/40)))
W3=wall('rock north',se,SE,1,rows=22)
# snow ploughed to both sides on the way up to the tunnel
snowm=mat('Snow',(.74,.78,.84),.85,bump=(9,.5,.05),vary=.12)
def bank(name,y0,wd,h,s0,s1,side):
    v=[];f=[];K=8; ss=[s0+.3*i for i in range(int((s1-s0)/.3)+1)]
    for s in ss:
        g=smooth((s-s0)/14)
        for k in range(K+1): u=k/K; v.append(W(s,side*(y0+wd*u*(.8+.3*g)),max(-.03,g*h*math.sin(math.pi*min(1,u*1.15))**.8*(1+.55*noise.fractal(Vector((s*.55,u*1.2,side)),1,2,3))-.02+.05*noise.noise(Vector((s*2.6,u*4,side))))))
    for i in range(len(ss)-1):
        for k in range(K): a=i*(K+1)+k; f.append((a,a+K+1,a+K+2,a+1) if side<0 else (a,a+1,a+K+2,a+K+1))
    return add(name,mesh(name,v,f,snowm,True),env)
bank('snow R',2.25,1.7,.62,at(34.2),sp-.4,1); bank('snow L',5.55,1.6,.55,at(34.2),sp-.4,-1)
# rail: everywhere on the left except along the lake (painted blocks there) and in the tunnel
LK0,LK1=at(13.4),at(23.5); prof=[(-5.7,.45),(-5.63,.52),(-5.7,.6),(-5.63,.68),(-5.7,.75)]
pm=boxm('post',(-.05,-.065,0),(.05,.065,.78),steel); rm=boxm('refl',(-.03,-.01,0),(.03,.01,.08),refl)
def rail(s0,s1):
    n=int(s1-s0); v=[];f=[]
    for i in range(n+1): v+=[W(s0+i,y,z) for y,z in prof]
    for i in range(n): f+=[(5*i+k,5*i+5+k,5*i+6+k,5*i+1+k) for k in range(4)]
    add('rail',mesh('rail',v,f,steel),env); s=s0
    while s<s1:
        add('post',pm,env,PL(s,-5.785))
        if int(s/4)%2==0: add('refl',rm,env,PL(s,-5.61,.58))
        s+=4
rail(-40,LK0); rail(LK1,at(34.0)); rail(se+2,SE-2)
ylw=mat('Block yellow',(.62,.40,.03),.7,vary=.3); blkm=mat('Block black',(.02,.02,.02),.7,vary=.3); wht=mat('Block white',(.62,.62,.58),.7,vary=.25)
bl=[boxm('blk',(-.55,-.16,0),(.55,.16,.42),m) for m in(ylw,blkm)]; s=LK0; k=0
while s<LK1: bevel(add('block',bl[k%2],env,PL(s,-5.72,0,random.uniform(-1.5,1.5))),.03); s+=1.95; k+=1
# slope that falls away on the left
soil=mat('Soil',(.045,.038,.03),.95,bump=(3,.8,.12),vary=.5); BP=[(-6.0,-.01),(-6.7,-.25),(-8.5,-2.2),(-12,-7),(-19,-15),(-34,-29)]; v=[];f=[]; ss=[-40+1.5*i for i in range(int((sp-6+40)/1.5))]; m_=len(BP)
for s in ss:
    for k,(y,z) in enumerate(BP): n_=noise.fractal(Vector((s*.13,y*.2,7)),1,2,4)*(0,.12,.7,1.4,2.2,2)[k]; v.append(W(s,y-n_*.6,z+n_*.4))
for i in range(len(ss)-1):
    for k in range(m_-1): a=i*m_+k; f.append((a,a+1,a+m_+1,a+m_))
add('left slope',mesh('left slope',v,f,soil,True),env)
R2=random.Random(77)
def tree(s,y,k): da,b=R2.choice(trees); return add('tree',da,env,PL(s,y)@Matrix.Rotation(R2.random()*6.28,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation(-b))
for i in range(int((SE-se)/2.6)): tree(se+4+R2.random()*(SE-se-6),-7-R2.random()*7,.85+R2.random()*.4)
for i in range(16): tree(at(0)+R2.random()*(LK0-at(0)-8),-7.2-R2.random()*5,.7+R2.random()*.35)
# lamp posts before the dam: their light sweeps through the cabin
galv=mat('Galvanised',(.25,.26,.27),.45,metal=.8,vary=.2); lampw=mat('Lamp glass',(1,.66,.32),emit=50); LAMPT=[(.45,-1),(2.25,1),(4.85,-1),(7.75,1),(10.65,-1)]
for t,sd in LAMPT:       # staggered: right, left, right
    M=PL(at(t),2.75 if sd>0 else -6.35)@Matrix.Rotation(0 if sd>0 else math.pi,4,'Z'); P_=[add('pole',cyl('pole',.075,0,7.2,galv,16,.05),env,M),add('arm',boxm('arm',(-.04,-2.3,7.12),(.04,.02,7.2),galv),env,M),bevel(add('lamp head',boxm('hd',(-.13,-2.75,7.03),(.13,-2.15,7.2),galv),env,M),.03),add('lamp glass',boxm('lg',(-.09,-2.68,7.0),(.09,-2.22,7.03),lampw),env,M)]
    L_=spot('street lamp',(0,0,0),(0,0,-1),(1,.62,.26),1150,132,env,.12,.75); L_.matrix_basis=M@Matrix.Translation((0,-2.45,6.95)); only([L_],t-3.4,t+1.6); only(P_,0,t+3)
# ================= sky, ridges, moon. SKY turns with the road but never comes closer
wn=S.world.node_tree.nodes['Background']; 
for t_,c_ in((0,(.16,.28,.62,1)),(T_PORT+1,(.16,.28,.62,1)),(T_PORT+3,(.27,.32,.38,1))): wn.inputs[0].default_value=c_; wn.inputs[0].keyframe_insert('default_value',frame=F(t_))
keyval(wn.inputs[1],[(0,.020),(T_PORT,.020),(T_PORT+2,.004),(END,.004)])
ridge=mat('Ridge',(.030,.033,.040),1.0); ridge2=mat('Far ridge',(.055,.062,.078),1.0)
def ring(name,R,h0,h1,seed,m,n=420,low=None):
    v=[];f=[]
    for i in range(n):
        a=i/n*2*math.pi; q=Vector((math.cos(a)*2.4,math.sin(a)*2.4,seed)); h=h0+(h1-h0)*max(0,.5+.9*noise.fractal(q,.9,2.1,6))
        if low: h=low(math.degrees(a)%360,h)
        v+=[(R*math.cos(a),R*math.sin(a),-260),(R*math.cos(a),R*math.sin(a),h)]
    for i in range(n): j=(i+1)%n; f.append((2*i,2*i+1,2*j+1,2*j))
    return add(name,mesh(name,v,f,m),sky)
pd=math.degrees(CP(sn(18))[2]); MOON_YAW=256+pd; MOON_EL=3.1
dip=lambda a,h: h*(1-.86*math.exp(-(((a-MOON_YAW+180)%360-180)/26)**2))+12
r1=ring('ridge',620,70,250,3.3,ridge,low=dip); r2=ring('far ridge',980,180,520,8.1,ridge2,low=lambda a,h:h*(1-.80*math.exp(-(((a-MOON_YAW+180)%360-180)/30)**2))+14)
md=mat('Moon',(1,.93,.80),emit=26); e=Vector((math.cos(math.radians(MOON_YAW))*math.cos(math.radians(MOON_EL)),math.sin(math.radians(MOON_YAW))*math.cos(math.radians(MOON_EL)),math.sin(math.radians(MOON_EL)))); q=e.to_track_quat('Z','Y').to_matrix().to_4x4()
mo=add('moon',cyl('moon',9.6,0,.5,md,48),sky,Matrix.Translation(e*960)@q); mo.visible_diffuse=mo.visible_glossy=mo.visible_volume_scatter=False
only([r1,r2,mo],0,T_PORT+1)
def sun(name,yaw,el,colr,K,ang):
    l=D.lights.new(name,'SUN'); l.color=colr; l.angle=math.radians(ang); a,b=math.radians(yaw),math.radians(el); d=-Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))); o=add(name,l,sky,d.to_track_quat('-Z','Y').to_matrix().to_4x4()); keyval(l,K,'energy'); return o
only([sun('moon light',MOON_YAW,9,(.72,.82,1),[(0,.0),(12.5,.0),(14.5,.26),(22,.26),(24,.03),(END,0)],1.2)],12,24.5)
only([sun('moon key',214,33,(.62,.76,1),[(0,.055),(11,.055),(14,.03),(36,.035),(39.8,.035),(41,0)],2.5)],0,41)
# ================= air: clear and cold in the south, thick fog after the tunnel
only([o for o in D.objects if o.name.startswith('fog ')],42.6,999)      # crystal air until the lamps in the tunnel start to die; thin air only made noise
fd=D.materials['Fog'].node_tree.nodes['Volume Scatter'].inputs['Density']; keyval(fd,[(0,.0035),(33,.0035),(37.5,.012),(41,.010),(46,.012),(50,.035),(52.4,.062),(54.5,.075),(END,.075)])

# breath haze on the windscreen: hardly any in the dry cold south, thick in the fog
gm=[m for m in D.materials if m.name.startswith('12 ')][0].node_tree; hz_=[n for n in gm.nodes if n.type=='MAP_RANGE'][0].inputs[4]; keyval(hz_,[(0,.045),(T_EXIT-4,.045),(T_EXIT+2,.22),(END,.22)])
