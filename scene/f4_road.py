# f4_road.py: wet asphalt, lines, rock on the right, rail and bare trees on the left, fog that never lifts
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
    if 6*k<sp-60: ribbon('dash',-1.81,-1.69,6*k,6*k+3,.004,paint)
ribbon('solid a',-1.90,-1.80,sp-57,SE,.004,paint); ribbon('solid b',-1.70,-1.60,sp-57,SE,.004,paint)
hump=lambda s,a,b,r: smooth((s-a+r)/r)*smooth((b+r-s)/r)
def wall_y(s): return .45*hump(s,sman-3,sman+3,8)+1.75*hump(s,sc-4,sc+5,6)+1.6*hump(s,sh-5,sh+4,6)+sum(1.7*hump(s,at(t_)-2.5,at(t_)+2.5,6) for t_ in SIGNS.values())+1.2*hump(s,at(CHEV[0])-2,at(CHEV[-1])+2,8)
ZR=[-.2+.4*j for j in range(22)]; nz=len(ZR); fbm=lambda v:noise.fractal(v,1,2,5)
def wall(name,s0,s1,side=1,yb=3.6,off=wall_y):
    ss=[s0]
    while ss[-1]<s1: ss.append(ss[-1]+.28)
    v=[]
    for s in ss:
        for j,z in enumerate(ZR): d=fbm(Vector((-s*.35*side,z*.5,3+side)))+.16*noise.fractal(Vector((-s*2.1,z*2.3,9+side)),1,2,4); v.append(W(s,side*(yb+z*.25+d+off(s)),z))
    f=[]
    for i in range(len(ss)-1):
        for j in range(nz-1): a=i*nz+j; f.append((a,a+nz,a+nz+1,a+1) if side>0 else (a,a+1,a+nz+1,a+nz))
    return add(name,mesh(name,v,f,rockm,True),env)
wall('rock R',-40,sp,1); wall('rock L',sp-42,sp,-1,yb=6.9,off=lambda s:10*(1-smooth((s-sp+42)/36)))
prof=[(-5.7,.45),(-5.63,.52),(-5.7,.6),(-5.63,.68),(-5.7,.75)]; pm=boxm('post',(-.05,-.065,0),(.05,.065,.78),steel); rm=boxm('refl',(-.03,-.01,0),(.03,.01,.08),refl)
def rail(s0,s1):
    n=int(s1-s0); v=[];f=[]
    for i in range(n+1): v+=[W(s0+i,y,z) for y,z in prof]
    for i in range(n): f+=[(5*i+k,5*i+5+k,5*i+6+k,5*i+1+k) for k in range(4)]
    add('rail',mesh('rail',v,f,steel),env); s=s0
    while s<s1:
        add('post',pm,env,PL(s,-5.785))
        if int(s/4)%2==0: add('refl',rm,env,PL(s,-5.61,.58))
        s+=4
rail(-40,sp-20)
soil=mat('Soil',(.030,.026,.022),.95,bump=(3,.8,.12),vary=.5); BP=[(-6.0,-.01),(-6.8,-.12),(-9,-.5),(-13,-1.0),(-20,-1.6)]; v=[];f=[]; ss=[-40+1.5*i for i in range(int((sp-8+40)/1.5))]; m_=len(BP)
for s in ss:
    for k,(y,z) in enumerate(BP): n_=noise.fractal(Vector((s*.13,y*.2,7)),1,2,4)*(0,.1,.3,.5,.8)[k]; v.append(W(s,y-n_*.6,z+n_*.4))
for i in range(len(ss)-1):
    for k in range(m_-1): a=i*m_+k; f.append((a,a+1,a+m_+1,a+m_))
add('left bank',mesh('left bank',v,f,soil,True),env)
R2=random.Random(77)
def tree(s,y,k): da,b=R2.choice(trees); return add('tree',da,env,PL(s,y)@Matrix.Rotation(R2.random()*6.28,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation(-b))
for i in range(int((sp-24+20)/2.5)): tree(-20+R2.random()*(sp-28+20),-7-R2.random()*7,.8+R2.random()*.45)
# ================= air
wn=S.world.node_tree.nodes['Background']; wn.inputs[1].default_value=.004
fd=D.materials['Fog'].node_tree.nodes['Volume Scatter'].inputs['Density']; keyval(fd,[(0,.066),(T_MAN-4.7,.066),(T_MAN+1.2,.072),(T_MAN+7,.067),(T_SH-2.3,.070),(T_PORT-3.5,.056),(T_PORT-.8,.040),(T_PORT+.6,.014),(T_PORT+2,.009),(T_OUT0+.7,.009),(T_OUT1-.65,.014),(T_OUT1+.75,.030),(END+3,.034)])
# dirty glass: old wiper arcs and breath, catches every lamp that looks at us
gm=[m for m in D.materials if m.name.startswith('12 ')][0].node_tree; hz_=[n for n in gm.nodes if n.type=='MAP_RANGE'][0].inputs[4]; keyval(hz_,[(0,.24),(T_PORT-1.4,.24),(T_PORT+.4,.085),(T_OUT1-.25,.085),(T_OUT1+.55,.16),(END,.16)])
