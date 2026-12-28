# f3_south.py: road signs, Karaj dam lake, Ashkadeh Kandovan (billboard, glass room, pots on fire, takht, lavashak stall), the blue Nissan with watermelons, one oncoming car
def sign(name,file,s,y,z0,w,h,tp,posts=(-.32,.32),turn=-7,peak=.34,parts=None,alpha=False):
    M=PL(s,y,0,turn); m=tex('S '+name,file,0,.45,.75)
    if alpha:
        nt=m.node_tree; b=nt.nodes['Principled BSDF']; ti=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]; nt.links.new(ti.outputs[1],b.inputs['Alpha'])
    o=add('sign '+name,quadx(name,-w/2,w/2,z0,z0+h,m),env,M); L=[o]
    if not alpha: L.append(add('sign back',boxm('sb',(-.035,-w/2,z0),(-.003,w/2,z0+h),galv),env,M))
    for p in posts: L.append(add('sign post',cyl('sp',.042,0,z0+h-.02,galv,14),env,M@Matrix.Translation((-.07,p*w,0))))
    keyval(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],[(0,.0),(tp-5,.03),(tp-2.2,peak*.55),(tp-.9,peak),(tp,peak*.6),(tp+1,.0)]); only(L,tp-7,tp+1); return o
sign('chalus','sign_chalus.png',sg_,3.72,1.95,2.9,1.74,T_SIGN); sign('dam','sign_dam.png',sg_,3.72,1.16,2.1,.74,T_SIGN)
sign('dizin','sign_dizin.png',at(24.7),3.72,1.55,2.8,1.68,24.7); sign('rockfall','sign_rock.png',at(26.6),2.95,1.35,1.02,1.34,26.6,(0,),alpha=True)
# ================= Karaj dam. Local frame at the middle of the look to the left: +x back, -y over the rail
DM=PL(at(18.4),0); Zw=-26
wat=mat('Lake',(.006,.010,.014),.10,bump=(.9,.16,.06)); LKS=[add('lake',mesh('lake',[(-900,-900,Zw),(560,-900,Zw),(560,-15,Zw),(-900,-15,Zw)],[(0,1,2,3)],wat),env,DM)]
conc=mat('Dam concrete',(.30,.29,.27),.9,bump=(.6,.5,.2),vary=.25); arc=lambda u: Vector((-178+262*u,-305-62*math.sin(math.pi*u),0)); v=[];f=[]; K=48
for k in range(K+1): p=arc(k/K); v+=[(p.x,p.y+1.2,Zw-1),(p.x,p.y,-17.0),(p.x,p.y-7,-17.0),(p.x,p.y,-15.9),(p.x,p.y-.5,-15.9)]
for k in range(K): a=5*k; f+=[(a,a+5,a+6,a+1),(a+1,a+6,a+8,a+3),(a+3,a+8,a+9,a+4)]
damw=mat('Dam wall',(.125,.12,.11),.9,bump=(.6,.5,.2),vary=.25); LKS.append(add('dam crest',mesh('dam crest',v,f,damw),env,DM)); gl_=mat('Crest lamp',(1,.74,.40),emit=900); gm_=mat('Crest lamp green',(.72,1,.80),emit=700); bpy.ops.mesh.primitive_uv_sphere_add(radius=.30,segments=10,ring_count=6); o=bpy.context.object; sph=o.data.copy(); D.objects.remove(o); s1_=sph.copy(); s1_.materials.append(gl_); s2_=sph.copy(); s2_.materials.append(gm_)
for k in range(15):
    p=arc((k+.5)/15); LKS.append(add('crest pole',cyl('cp',.12,-16,-9.4,galv,8),env,DM@Matrix.Translation((p.x,p.y,0)))); LKS.append(add('crest lamp',s2_ if k in(4,11) else s1_,env,DM@Matrix.Translation((p.x,p.y+.8,-9.4))))
    LKS.append(point('crest light',(0,0,0),(.72,1,.80) if k in(4,11) else (1,.74,.40),1500,env,.35)); LKS[-1].matrix_basis=DM@Matrix.Translation((p.x,p.y+2.6,-9.4))
for x,y,z,c in((-95,-420,-20,0),(-82,-432,-16,0),(-60,-440,-12,1),(-41,-428,-19,0),(38,-436,-15,0),(52,-430,-19,0),(66,-445,-9,1),(-120,-446,-8,0)): LKS.append(add('village light',(s1_,s2_)[c],env,DM@Matrix.Translation((x,y,z))@Matrix.Scale(1.2,4)))
only(LKS,13.2,24); only([o for o in LKS if o.type=='LIGHT'],15.6,22)      # off until the phone turns, or the road before it gets noisy
# ================= Ashkadeh Kandovan. Local frame AM at the pots: +x back along the road, +y away from it
AM=PL(sA,0); ASH=[]
def A(name,data,x=0,y=0,z=0,turn=0,sc_=1): o=add(name,data,env,AM@Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(turn),4,'Z')@Matrix.Scale(sc_,4)); ASH.append(o); return o
grav=mat('Yard gravel',(.085,.08,.075),.9,bump=(38,.8,.02),vary=.45); ribs=[]; n=34; v=[];f=[]
for i in range(n+1): s=sA-24+i*50/n; v+=[W(s,2.15,.012),W(s,32,.05)]
for i in range(n): f.append((2*i,2*i+2,2*i+3,2*i+1))
ASH.append(add('yard',mesh('yard',v,f,grav),env))
brick=mat('Stove brick',(.20,.075,.045),.9,bump=(22,.8,.012),vary=.4); alu=mat('Pot aluminium',(.42,.41,.39),.33,metal=1,bump=(14,.25,.004),vary=.2); iron=mat('Dark iron',(.03,.03,.032),.6,metal=.5); wood=mat('Old wood',(.13,.07,.035),.75,bump=(26,.6,.006),vary=.4); cream=mat('Cream wall',(.55,.47,.34),.85,vary=.12); ashm=mat('Ash',(.17,.19,.06),.35,bump=(30,.6,.01),vary=.35); blue_=mat('Turquoise paint',(.03,.22,.24),.5,vary=.2)
A('stove',boxm('stove',(-2.1,-.46,0),(2.1,.46,.46),brick),0,6.1); fire=mat('Fire',(.02,.008,.004),emit=15); nt=fire.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mpf=nt.nodes.new('ShaderNodeMapping'); mpf.inputs['Scale'].default_value=(1,1,.45); nf=nt.nodes.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=11; nf.inputs['Detail'].default_value=3; nf.inputs['Distortion'].default_value=.8; sf=nt.nodes.new('ShaderNodeSeparateXYZ'); rf_=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Object'],mpf.inputs[0]); nt.links.new(mpf.outputs[0],nf.inputs['Vector']); nt.links.new(tc.outputs['Object'],sf.inputs[0])
g1_=nt.nodes.new('ShaderNodeMath'); g1_.operation='MULTIPLY_ADD'; g1_.inputs[1].default_value=-2.1; g1_.inputs[2].default_value=.62; nt.links.new(sf.outputs[2],g1_.inputs[0]); g2_=nt.nodes.new('ShaderNodeMath'); g2_.operation='ADD'; nt.links.new(nf.outputs['Fac'],g2_.inputs[0]); nt.links.new(g1_.outputs[0],g2_.inputs[1]); nt.links.new(g2_.outputs[0],rf_.inputs[0]); el=rf_.color_ramp.elements; el[0].position=.42; el[0].color=(.012,.002,.0004,1); el[1].position=1.0; el[1].color=(1,.62,.20,1)
for ps,cc in((.58,(.40,.035,.004,1)),(.74,(1,.22,.02,1))): e_=el.new(ps); e_.color=cc
nt.links.new(rf_.outputs[0],b.inputs['Emission Color'])
for t_ in(26,36): mpf.inputs['Location'].default_value=(0,0,-.62*(t_-26)); mpf.inputs['Location'].keyframe_insert('default_value',frame=F(t_))
lin(nt)
POT=lathe_('pot',[(0,.36),(.05,.42),(.40,.44),(.50,.42),(.53,.45),(.545,.45),(.545,.415),(.50,.40)],alu,44)
for x in(-1.35,0,1.35):
    A('pot',POT,x,6.1,.47); A('soup',cyl('soup',.405,0,.01,ashm,36),x,6.1,.96); bevel(A('grate',boxm('grate',(-.34,-.475,.10),(.34,-.455,.36),fire),x,6.1),.01)
    for k in range(4): A('bar',boxm('bar',(-.012,-.49,.08),(.012,-.478,.38),iron),x-.24+.16*k,6.1)
FL=[]
for x,sd in((-1.35,1),(0,2),(1.35,3)):
    l=point('fire light',(0,0,0),(1,.36,.08),30,env,.12); l.matrix_basis=AM@Matrix.Translation((x,5.45,.34)); ASH.append(l); FL.append((l,sd))
for l,sd in FL:
    for f in range(int(F(27)),int(F(35)),1): l.data.energy=34*(1+.45*noise.noise(Vector((f*.42,sd*7.7,0)))); l.data.keyframe_insert('energy',frame=f)
# tin canopy with the menu, bulbs
tin=mat('Tin roof',(.20,.21,.22),.45,metal=.7,vary=.25); v=[];f=[]; n=120
for i in range(n+1): x=-3.5+7*i/n; r=.035*math.sin(i*.9); v+=[(x,5.05,2.72+r),(x,9.6,3.12+r)]
for i in range(n): f.append((2*i,2*i+1,2*i+3,2*i+2))
A('tin roof',mesh('tin roof',v,f,tin,True)); [A('canopy post',cyl('post',.05,0,2.75,blue_,12),x,5.15) for x in(-3.35,3.35)]
mm=tex('Ash menu','ash_menu.png',7,.5,.0); A('ash menu',quady('ash menu',-1.65,1.65,0,.924,mm),0,4.98,2.50); A('menu back',boxm('mb',(-1.70,.01,-.03),(1.70,.05,.955),iron),0,4.98,2.50)
blb=mat('Warm bulb',(1,.60,.24),emit=85); bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,segments=12,ring_count=8); o=bpy.context.object; bs=o.data.copy(); D.objects.remove(o); bs.materials.append(blb)
for x in(-2.2,.1,2.3): A('bulb',bs,x,6.6,2.45); A('wire',cyl('wire',.004,0,.4,iron,6),x,6.6,2.48); l=point('bulb light',(0,0,0),(1,.64,.30),62,env,.05); l.matrix_basis=AM@Matrix.Translation((x,6.6,2.40)); ASH.append(l)
# the glass room behind, with carpets on the wall and the red neon over it
gls=mat('Room glass',(.9,.95,.95),.05,trans=1); A('room floor',boxm('rf',(-6.2,0,.0),(6.2,5.2,.14),conc),0,9.8); A('room back',boxm('rb',(-6.2,5.1,0),(6.2,5.25,3.1),cream),0,9.8); A('room side',boxm('rs',(-6.25,0,0),(-6.1,5.2,3.1),cream),0,9.8); A('room side2',boxm('rs',(6.1,0,0),(6.25,5.2,3.1),cream),0,9.8); A('room roof',boxm('rr',(-6.6,-.5,3.05),(6.6,5.4,3.28),iron),0,9.8)
for k in range(9): x=-6.15+12.3*k/8; A('mullion',boxm('mu',(-.035,-.03,.14),(.035,.03,3.05),blue_),x,9.8)
A('sill',boxm('sill',(-6.2,-.03,.75),(6.2,.03,.82),blue_),0,9.8)
nw=tex('Neon window','ash_window.png',9,.5,0); A('neon',quady('neon',-2.75,2.75,0,1.2375,nw),0,9.24,3.18); A('neon back',boxm('nb',(-2.8,.01,-.03),(2.8,.05,1.27),iron),0,9.24,3.18)
cp_=tex('Carpet','carpet.png',.0,.95,.9)
for x in(-3.6,.2,3.7): A('carpet wall',quady('cw',-1.0,1.0,.75,2.75,cp_),x,14.86)
l=area('room light',(0,0,0),(0,0,-1),(1,.80,.52),420,9,env,3.2); l.matrix_basis=AM@Matrix.Translation((0,12.2,3.0)); ASH.append(l)
l=area('neon light',(0,0,0),(0,0,-1),(1,.10,.08),70,5,env,.6); l.matrix_basis=AM@Matrix.Translation((0,9.0,3.8))@Vector((0,-1,-.35)).to_track_quat('-Z','X').to_matrix().to_4x4(); ASH.append(l)
for x in(-4.6,-1.4,2.2,4.9): bevel(A('table',boxm('tb',(-.6,-.4,.0),(.6,.4,.74),wood),x,12.0,.14),.02)
sam=lathe_('samovar',[(0,.10),(.06,.13),(.10,.07),(.16,.15),(.40,.17),(.50,.12),(.54,.13),(.60,.05),(.72,.045)],mat('Brass',(.75,.48,.16),.22,metal=1),36); A('samovar',sam,-1.4,12.0,.88); A('samovar',sam,2.2,12.0,.88,0,.85)
# takht: wooden beds with carpets
def takht(x,y,turn=0):
    A('takht',boxm('tk',(-1.05,-.75,.30),(1.05,.75,.35),wood),x,y,0,turn); q=mesh('tkc',[(-1.0,-.76,.356),(1.0,-.76,.356),(1.0,.72,.356),(-1.0,.72,.356),(-1.0,-.775,.12),(1.0,-.775,.12)],[(0,1,2,3),(4,5,1,0)],cp_); u=q.uv_layers.new(name='UVMap')
    for i,c in enumerate(((0,.16),(1,.16),(1,1),(0,1),(0,0),(1,0),(1,.16),(0,.16))): u.data[i].uv=c
    A('takht carpet',q,x,y,0,turn)
    for a in(-1.0,1.0):
        for b in(-.7,.7): A('leg',boxm('leg',(-.04,-.04,0),(.04,.04,.72 if b>0 else .32),blue_),x+a,y+b)
    for zz in(.50,.70): A('rail',boxm('rl',(-1.05,.68,zz-.025),(1.05,.72,zz+.025),blue_),x,y,0,turn)
takht(4.6,6.0); takht(7.3,6.5)
with D.libraries.load(HERE+'/people.blend') as (a_,b_): b_.collections=['PEOPLE']
PEO=b_.collections[0]; DIN=D.collections.new('DINERS')
for o in PEO.objects:
    if o.name.startswith(('P Left','P Middle','P Right')) and ' front' not in o.name: DIN.objects.link(o)
def thin(C,k=9,fat=2.6):         # far people: a ninth of the hair strands, thicker, so the graphics memory holds
    for o in list(C.objects):
        if o.type!='CURVES' or len(o.data.curves)<900: continue
        h=o.data; n=len(h.curves); P=np.empty(n*9,np.float32); h.attributes['position'].data.foreach_get('vector',P); ra=np.empty(n*3,np.float32); h.attributes['radius'].data.foreach_get('value',ra); i=np.arange(0,n,k); q=D.hair_curves.new(h.name+' thin'); q.add_curves([3]*len(i)); q.attributes['position'].data.foreach_set('vector',P.reshape(n,9)[i].ravel()); at_=q.attributes.get('radius') or q.attributes.new('radius','FLOAT','POINT'); at_.data.foreach_set('value',ra.reshape(n,3)[i].ravel()*fat); [q.materials.append(m) for m in h.materials]; o.data=q
thin(PEO)
RZ=Matrix.Rotation(math.pi/2,4,'Z'); o=inst('diners',DIN,env,AM@Matrix.Translation((4.6,5.70,-.135))@RZ@Matrix.Translation((-.66,0,0))); ASH.append(o)
bowl=lathe_('bowl',[(0,.04),(.02,.06),(.06,.095),(.065,.095),(.06,.085)],mat('Melamine',(.70,.66,.52),.35),28)
for x in(4.15,4.6,5.05): A('bowl',bowl,x,6.05,.36)
# lavashak stall
red_=mat('Stall red',(.40,.03,.03),.6,vary=.2); A('stall',boxm('st',(-1.3,-.35,0),(1.3,.35,.78),red_),11.4,4.9); [A('stall post',cyl('sp',.03,0,2.35,iron,10),11.4+x,5.2) for x in(-1.28,1.28)]
lv=tex('Lavashak board','lavashak.png',.55,.5,.8); A('stall board',quady('sb',-1.3,1.3,1.98,2.76,lv),11.4,4.82); LVC=[mat('Lavashak %d'%i,c,.22,vary=.25) for i,c in enumerate(((.16,.008,.012),(.075,.010,.030),(.30,.075,.010),(.20,.018,.010),(.055,.075,.012)))]
for r in range(3):
    for k in range(8): A('lavashak',boxm('lv',(-.135,-.004,-.36),(.135,.004,0),LVC[(k*2+r)%5]),11.4-1.1+.315*k,4.94+.05*r,1.90-.36*r,random.uniform(-7,7))
for k in range(13): A('jar',lathe_('jar',[(0,.05),(.01,.06),(.13,.06),(.15,.045),(.175,.045),(.176,.01)],LVC[(k*3)%5],18),11.4-1.15+.19*k,4.72+.12*(k%2),.78)
A('bulb',bs,4.7,5.2,2.22); l=point('takht light',(0,0,0),(1,.66,.32),40,env,.05); l.matrix_basis=AM@Matrix.Translation((4.7,5.05,2.15)); ASH.append(l)
A('bulb',bs,11.4,4.75,2.05); l=point('stall light',(0,0,0),(1,.70,.36),46,env,.05); l.matrix_basis=AM@Matrix.Translation((11.4,4.55,1.95)); ASH.append(l)
# billboard on two legs, seen from far away, and coloured bulbs over the yard
bb=tex('Ash board','ash_board.png',5.5,.5,0); A('billboard',quadx('billboard',-3.7,3.7,0,2.746,bb),-7.5,8.4,3.5); A('billboard back',boxm('bbk',(-.12,-3.8,-.08),(-.01,3.8,2.83),iron),-7.5,8.4,3.5); [A('leg',cyl('leg',.09,0,3.6,galv,14),-7.6,8.4+y) for y in(-2.4,2.4)]
l=area('board glow',(0,0,0),(1,0,-.4),(1,.42,.22),160,6,env,2); l.matrix_basis=AM@Matrix.Translation((-7.0,7.4,4.6))@Vector((1,-.55,-.5)).to_track_quat('-Z','Y').to_matrix().to_4x4(); ASH.append(l)
CB=[mat('Fair bulb %d'%i,c,emit=30) for i,c in enumerate(((1,.05,.03),(.05,1,.25),(1,.62,.08),(.12,.35,1)))]; bk=[]
for m in CB: q=bs.copy(); q.materials.clear(); q.materials.append(m); bk.append(q)
for a,b,za,zb,n in((-7.4,3.3,3.4,2.75,17),(3.3,13.6,2.75,3.0,17)):
    for k in range(n+1): u=k/n; A('fair bulb',bk[k%4],a+(b-a)*u,4.75+.15*math.sin(k),za+(zb-za)*u-.42*math.sin(math.pi*u),0,.9)
A('pole',cyl('pole',.05,0,3.05,galv,12),13.6,4.75)
# steam: a noisy cloud over the pots, lit by the bulbs
sv=D.materials.new('Steam'); sv.use_nodes=True; nt=sv.node_tree; nt.nodes.clear(); oo=nt.nodes.new('ShaderNodeOutputMaterial'); vs=nt.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Color'].default_value=(1,.98,.95,1); vs.inputs['Anisotropy'].default_value=.3
tc=nt.nodes.new('ShaderNodeTexCoord'); mp_=nt.nodes.new('ShaderNodeMapping'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.9; ns.inputs['Detail'].default_value=4; ns.inputs['Distortion'].default_value=.6; sp_=nt.nodes.new('ShaderNodeSeparateXYZ'); L=nt.links; L.new(tc.outputs['Object'],mp_.inputs[0]); L.new(mp_.outputs[0],ns.inputs['Vector']); L.new(tc.outputs['Object'],sp_.inputs[0]); mp_.inputs['Scale'].default_value=(1.3,1.3,.62)
def m2(op,a,b=None):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: L.new(q,n.inputs[i])
    return n.outputs[0]
fz=m2('MULTIPLY',m2('MINIMUM',m2('MULTIPLY',sp_.outputs[2],3.0),1.0),m2('MAXIMUM',m2('SUBTRACT',1.0,m2('MULTIPLY',sp_.outputs[2],.42)),0.0)); fy=m2('MAXIMUM',m2('SUBTRACT',1.0,m2('POWER',m2('MULTIPLY',m2('ABSOLUTE',sp_.outputs[1]),1.9),2.0)),0.0); dn=m2('MAXIMUM',m2('SUBTRACT',ns.outputs['Fac'],.47),0.0)
L.new(m2('MULTIPLY',m2('MULTIPLY',dn,m2('MULTIPLY',fz,fy)),10.5),vs.inputs['Density']); L.new(vs.outputs[0],oo.inputs['Volume'])
for t in(26,36): mp_.inputs['Location'].default_value=(0,.0,-.62*(t-26)*.75); mp_.inputs['Location'].keyframe_insert('default_value',frame=F(t))
lin(nt); st_=A('steam',boxm('steam',(-1.95,-.55,0),(1.95,.55,2.35),sv),0,6.1,1.0)
# ================= people helpers from the road test, for the cook
RS=open(HERE+'/scene_road.py').read(); nsp=dict(bpy=bpy,math=math,random=random,os=os,np=np,Vector=Vector,Matrix=Matrix,Euler=Euler,noise=noise,D=D,S=S,col=col,HERE=HERE,upd=upd,F=F,FPS=FPS,N=N)
def rs(a,b): i=RS.index(a); return RS[i:RS.index(b,i)]
exec(rs('def add(','# ---- glass'),nsp); exec(rs('# ---- people','leather=mat('),nsp); person,aim_,curl_=nsp['person'],nsp['aim'],nsp['curl']
knit2=mat('White cap',(.62,.60,.55),.95,bump=(300,.8,.003)); swe=mat('Cook jumper',(.11,.045,.035),.95,bump=(420,.8,.003),vary=.3)
ck=person('Cook',(0,0,.84),-3,.99,nsp['sk']('skin c',(.36,.21,.14)),swe,neck=True,trouser=(.03,.03,.035),yaw=0,beanie=knit2,stand=True,stache=True,beard=True,fold=.014)
aim_(ck,'uarm.R',(-.50,.22,-.80)); aim_(ck,'farm.R',(-.95,-.18,-.10)); aim_(ck,'hand.R',(-.9,-.1,-.45)); aim_(ck,'uarm.L',(-.30,-.30,-.90)); aim_(ck,'farm.L',(-.80,.10,-.45)); ck.pose.bones['head'].rotation_mode='XYZ'; ck.pose.bones['head'].rotation_euler=(math.radians(10),0,0); upd()
apr=mat('Apron',(.58,.56,.52),.9,bump=(60,.5,.004),vary=.25); v=[];f=[]; n=26; RG=[(1.30,.150,.12),(1.10,.185,.20),(.92,.205,.235),(.70,.215,.25),(.52,.225,.26)]
for z,rx,ry in RG:
    for k in range(n+1): a=math.pi+math.radians(-82+164*k/n)*(.55 if z>1.2 else 1); q=1+.05*math.sin(k*1.3+z*4); v.append((rx*q*math.cos(a)-.015,ry*q*math.sin(a),z))
for i in range(len(RG)-1):
    for k in range(n): a=i*(n+1)+k; f.append((a,a+1,a+n+2,a+n+1))
ap=add('Cook apron',mesh('apron',v,f,apr,True)); hr_=ck.matrix_world@ck.pose.bones['hand.R'].tail; ld_=add('Cook ladle',cyl('ladle',.010,-.42,.42,iron,10),None,Matrix.Translation(hr_+Vector((-.10,.0,-.10)))@Vector((.42,.05,.9)).to_track_quat('Z','Y').to_matrix().to_4x4())
def bake_person(rig,parts,tag):      # still meshes, body and head apart so that only the head can turn
    upd(); dg=bpy.context.evaluated_depsgraph_get(); BO=D.collections.new(tag+' BODY'); HE_=D.collections.new(tag+' HEAD'); hb=rig.pose.bones['head']; NP_=rig.matrix_world@rig.pose.bones['neck'].head; fc=(rig.matrix_world.to_3x3()@hb.matrix.to_3x3()@Vector((0,0,1))).normalized()
    for o in parts:
        e=o.evaluated_get(dg); M=e.matrix_world.copy()
        if o.type=='CURVES': c=o.copy(); c.parent=None; c.animation_data_clear(); c.matrix_parent_inverse=I4.copy(); c.matrix_basis=M; c.name=tag+o.name; HE_.objects.link(c); continue
        me=D.meshes.new_from_object(e,depsgraph=dg); me.transform(M); n_=o.name
        def part(keep):
            m2=me.copy(); bm=bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm,geom=[q for q in bm.faces if not keep(q.calc_center_median())],context='FACES'); bm.to_mesh(m2); bm.free(); return m2
        if n_.endswith(' body'):
            ish=lambda p:p.z>NP_.z+.02 and (p.xy-NP_.xy).length<.2
            HE_.objects.link(D.objects.new(tag+' h',part(ish))); BO.objects.link(D.objects.new(tag+' b',part(lambda p:not ish(p))))
        elif 'eye' in n_ or 'beanie' in n_: HE_.objects.link(D.objects.new(tag+n_,me))
        else: BO.objects.link(D.objects.new(tag+n_,me))
    HE_.instance_offset=NP_
    for o in parts+[rig]: D.objects.remove(o,do_unlink=True)
    return BO,HE_,NP_,fc
CKB,CKH,CNP,CFC=bake_person(ck,[o for o in D.objects if o.name.startswith('Cook ') and o.type in('MESH','CURVES')],'CK')
def stand(BO,HE_,NP_,fc,B,t0,t1,name,ease=1.2):   # a still body; the head follows the phone from t0 on
    b=inst(name,BO,env,B); h=inst(name+' head',HE_,env,B@Matrix.Translation(NP_)); h.rotation_mode='QUATERNION'; Bi=B.inverted(); q0=B.to_quaternion(); last=None
    for f in range(int(F(t0)),int(F(t1))+1):
        t=(f-1)/FPS; g=(Bi@(npos[f-1]@Vector((-.25,.34,1.17))))-(NP_+Vector((0,0,.12))); a0=math.atan2(fc.y,fc.x); ya=math.atan2(g.y,g.x); d=(ya-a0+math.pi)%(2*math.pi)-math.pi; d=max(-1.45,min(1.45,d)); ya=a0+d; pi_=math.atan2(g.z,g.xy.length); tg=Vector((math.cos(ya)*math.cos(pi_),math.sin(ya)*math.cos(pi_),math.sin(pi_)))
        w=smooth((t-t0)/ease); q=q0@Quaternion().slerp(fc.rotation_difference(tg),w); q=-q if last and last.dot(q)<0 else q; last=q; h.rotation_quaternion=q; h.keyframe_insert('rotation_quaternion',frame=f)
    return [b,h]
thin(CKH)
ASH+=stand(CKB,CKH,CNP,CFC,AM@Matrix.Translation((.69,6.98,0))@RZ,30.9,34.2,'cook',1.5)
only(ASH,24.0,34.6)
# ================= blue Nissan, watermelons for Yalda night
NS=add('NISSAN',None,env); NS.rotation_mode='XYZ'; NI=[]
def Q(name,data,M=None,par=NS): o=add(name,data,par,M or I4.copy()); NI.append(o); return o
nb=mat('Nissan blue',(.006,.036,.150),.5,bump=(7,.1,.004),vary=.25); rub=mat('Tyre',(.012,.012,.012),.85); dk=mat('Nissan under',(.015,.015,.016),.8)
bevel(Q('bed floor',boxm('bf',(-.36,-.80,.72),(2.28,.80,.78),dk)),.01); [bevel(Q('bed side',boxm('bs',(-.36,y-.03,.72),(2.28,y+.03,1.17),nb)),.012) for y in(-.80,.80)]; bevel(Q('tailgate',boxm('tg',(2.25,-.83,.70),(2.30,.83,1.185),nb)),.014)
nt_=tex('Nissan slogan','nissan.png',0,.6,.30); nt_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.15; Q('slogan',quadx('slogan',-.80,.80,.72,1.178,nt_,2.303)); bevel(Q('cab',boxm('cab',(-1.95,-.79,.62),(-.42,.79,1.74),nb)),.09,4); Q('cab window',quadx('cw',-.52,.52,1.30,1.60,mat('Dark window',(.01,.012,.014),.08),-.415)); bevel(Q('bonnet',boxm('bn',(-2.35,-.77,.55),(-1.85,.77,1.08),nb)),.06,3)
bevel(Q('chassis',boxm('ch',(-2.1,-.42,.42),(2.2,.42,.66),dk)),.02); bevel(Q('bumper',boxm('bp',(2.30,-.82,.44),(2.38,.82,.56),mat('Bumper white',(.16,.16,.15),.6,vary=.3))),.015)
for i in range(6): Q('stripe',mesh('sr',[(2.383,-.80+.27*i,.445),(2.383,-.665+.27*i,.445),(2.383,-.60+.27*i,.555),(2.383,-.735+.27*i,.555)],[(0,1,2,3)],mat('Stripe red',(.13,.008,.008),.6)))
for x in(-1.55,1.35):
    for y in(-.70,.70): Q('wheel',cyl('wh',.335,-.10,.10,rub,32),Matrix.Translation((x,y,.335))@Matrix.Rotation(math.pi/2,4,'X'))
for y in(-.66,.66): Q('flap',boxm('fl',(1.80,y-.15,.16),(1.815,y+.15,.60),rub))
nr=mat('Nissan tail',(1,.02,.01),emit=13); NT=[(33,13),(47.6,13),(47.75,2),(47.85,9),(47.95,0),(END,0)]; keyval(nr.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],[(0,13),*NT])
for y in(-.72,.72): bevel(Q('tail',boxm('tl',(2.375,y-.085,.60),(2.40,y+.085,.69),nr)),.008)
Q('plate',quadx('pl',-.26,.26,.60,.70,mat('Nissan plate',(.26,.22,.07),.6,emit=.03),2.386))
for x in(.02,1.12,2.20):
    for y in(-.80,.80): Q('stake',boxm('sk',(x-.02,y-.02,1.15),(x+.02,y+.02,1.72),nb))
    Q('hoop',boxm('hp',(x-.02,-.82,1.68),(x+.02,.82,1.72),nb))
for z in(1.36,1.54,1.70): [Q('side rail',boxm('sr',(.0,y-.015,z-.02),(2.22,y+.015,z+.02),nb)) for y in(-.80,.80)]
wm=mat('Watermelon',(.02,.075,.015),.35); nt=wm.node_tree; b=nt.nodes['Principled BSDF']; uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; sx=nt.nodes.new('ShaderNodeSeparateXYZ'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=16; nt.links.new(uv.outputs[0],sx.inputs[0]); nt.links.new(uv.outputs[0],ns.inputs['Vector'])
def m3(op,a,b=None):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: nt.links.new(q,n.inputs[i])
    return n.outputs[0]
sw=m3('SINE',m3('ADD',m3('MULTIPLY',sx.outputs[0],62.8),m3('MULTIPLY',ns.outputs['Fac'],5.0))); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.2; mr.inputs[2].default_value=.35; nt.links.new(sw,mr.inputs[0]); nt.links.new(mr.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(.005,.022,.005,1); mx.inputs[7].default_value=(.045,.105,.020,1); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=.155,segments=24,ring_count=14); o=bpy.context.object; wsm=o.data.copy(); D.objects.remove(o); wsm.materials.append(wm); wsm.uv_layers[0].name='UVMap'; wsm.polygons.foreach_set('use_smooth',[True]*len(wsm.polygons)); rg=random.Random(4)
for lay,(z,nx,ny) in enumerate(((.93,8,5),(1.17,8,5),(1.40,7,4),(1.60,5,3))):
    for i in range(nx):
        for j in range(ny): Q('melon',wsm,Matrix.Translation((2.08-.28*i-.10*lay+rg.gauss(0,.02),(-.60+.30*j+.13*(lay%2)+(.15 if lay>1 else 0)+(.15 if lay>2 else 0))*.98+rg.gauss(0,.02),z+rg.gauss(0,.015)))@Euler((rg.random()*6,rg.random()*6,rg.random()*6)).to_matrix().to_4x4()@Matrix.Diagonal((1,1,1.16,1))@Matrix.Scale(rg.uniform(.86,1.05),4))
for y in(-.72,.72): l=spot('nissan red',(2.44,y,.645),(1,0,-.05),(1,.03,.01),26,150,NS); keyval(l.data,[(0,26),(47.6,26),(47.75,4),(47.85,18),(47.95,0),(END,0)],'energy'); NI.append(l)
SNK=[(0,sA+7.6),(30.3,sA+7.6),(31.4,sA+9.2),(32.4,sA+13.0),(33.4,sn(33.4)+13.4),(35,sn(35)+9.6),(36.4,sn(36.4)+8.3),(37.8,sn(37.8)+8.5),(39.6,sn(39.6)+10.5),(43,sn(43)+15.5),(46,sn(46)+19.5),(48.2,sn(48.2)+27),(60,sn(48.2)+140)]
YNK=[(0,3.75),(30.5,3.75),(32.6,.25),(33.6,-.05),(60,.05)]
def slin(K,t):                       # monotone, no stop at the keys
    for a,b in zip(K,K[1:]):
        if t<=b[0]: break
    u=(t-a[0])/(b[0]-a[0]); return a[1]+(b[1]-a[1])*u
raw=[slin(SNK,f/FPS) for f in range(0,int(50*FPS))]; sm_=[sum(raw[max(0,i-9):i+10])/len(raw[max(0,i-9):i+10]) for i in range(len(raw))]
for f in range(int(F(26)),int(F(48.4))):
    t=(f-1)/FPS; s=sm_[f-1]; y=interp(YNK,t); dy=(interp(YNK,t+.1)-interp(YNK,t-.1)); ds=max(.25,sm_[min(len(sm_)-1,f+1)]-sm_[f-3]); M=PL(s,y)@Matrix.Rotation(-math.atan2(dy,ds*.8+.6),4,'Z')
    NS.location=M.translation+Vector((0,0,.008*noise.noise(Vector((t*6,2,2))))); NS.rotation_euler=M.to_euler('XYZ',NS.rotation_euler); NS.keyframe_insert('location',frame=f); NS.keyframe_insert('rotation_euler',frame=f)
lin(NS); only(NI,26.5,47.97)
# ================= a car the other way: two headlamps and a dark body
hlm=mat('Oncoming lamp',(1,.93,.80),emit=300); body_=mat('Oncoming body',(.05,.05,.055),.35)
def oncoming(tp,v,p=900,t0=7,y=-3.6,k=1):
    e=add('ONC %.0f'%tp,None,env); e.rotation_mode='XYZ'; L=[]; bevel(add('onc body',boxm('ob',(-2.0,-.78,.32),(2.0,.78,.86),body_),e),.09,3); bevel(add('onc roof',boxm('or',(-.75,-.66,.80),(1.45,.66,1.38),body_),e),.16,3)
    for yy in(-.56,.56): add('onc lamp',cyl('ol',.075,0,.02,hlm,20),e,Matrix.Translation((-2.02,yy,.62))@Matrix.Rotation(-math.pi/2,4,'Y')); spot('onc beam',(-2.1,yy,.62),(-1,.03,-.035),(1,.92,.78),p,76,e)
    for f in range(int(F(tp-t0)),min(N+2,int(F(tp+1.4)))):
        t=(f-1)/FPS; M=PL(at(tp)+(tp-t)*v,y,0,180); e.location=M.translation; e.rotation_euler=M.to_euler('XYZ',e.rotation_euler); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
    lin(e); only(list(e.children),tp-t0,tp+1.2); return e
oncoming(25.5,11,700); oncoming(10.95,10,1500,6,-3.5)
