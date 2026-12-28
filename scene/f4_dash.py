# f4_dash.py: the inside of a used Peykan taxi, after real photos: moulded padded dash with a soft roll, black fur cover, centre stack with worn frame and wood veneer,
# glovebox door that doesn't quite fit, dust and wear on everything, old newspapers on the shelf, a tired sun visor.
nrm4=lambda p,f,s=0: noise.noise(Vector((p[0]*f+s,p[1]*f+s*1.7,(p[2] if len(p)>2 else 0)*f)))
def nodemath(nt):
    def nm(op,a,b_=None,c=None):
        n=nt.nodes.new('ShaderNodeMath'); n.operation=op
        for i,q in enumerate((a,b_,c)):
            if q is None: continue
            if isinstance(q,(int,float)): n.inputs[i].default_value=q
            else: nt.links.new(q,n.inputs[i])
        return n.outputs[0]
    return nm
# ================= wear: dust on what looks up, wiped patches, uneven shine
def age(m,dust=.30,shine=.34,sc=7.0,col=(.135,.120,.098),grime=.0):
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    if not b or b.inputs['Base Color'].is_linked or b.inputs['Roughness'].is_linked: return
    N_=nt.nodes; L=nt.links; nm=nodemath(nt)
    tc=N_.new('ShaderNodeTexCoord'); g=N_.new('ShaderNodeNewGeometry'); sz=N_.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],sz.inputs[0]); up=nm('MAXIMUM',sz.outputs[2],0.0)
    n1=N_.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=sc; n1.inputs['Detail'].default_value=7; n1.inputs['Roughness'].default_value=.62; n1.inputs['Distortion'].default_value=.5; n2=N_.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=sc*9; n2.inputs['Detail'].default_value=4
    for n in(n1,n2): L.new(tc.outputs['Object'],n.inputs['Vector'])
    w1=N_.new('ShaderNodeMapRange'); w1.inputs[1].default_value=.40; w1.inputs[2].default_value=.66; L.new(n1.outputs['Fac'],w1.inputs[0])
    d=nm('MULTIPLY',nm('MULTIPLY',nm('ADD',nm('MULTIPLY',up,.85),.15+grime),nm('ADD',nm('MULTIPLY',w1.outputs[0],.75),.25)),nm('MULTIPLY',nm('ADD',n2.outputs['Fac'],.25),dust*1.35))
    c0=tuple(b.inputs['Base Color'].default_value); mx=N_.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(d,mx.inputs[0]); mx.inputs[6].default_value=c0; mx.inputs[7].default_value=(*col,1); L.new(mx.outputs[2],b.inputs['Base Color'])
    r0=b.inputs['Roughness'].default_value; L.new(nm('MINIMUM',nm('MAXIMUM',nm('ADD',nm('ADD',nm('MULTIPLY',nm('SUBTRACT',n1.outputs['Fac'],.5),shine*2),r0),nm('MULTIPLY',d,.8)),.16),1.0),b.inputs['Roughness'])
for m in list(D.materials):
    k=m.name[:3]
    if k=='14 ': age(m,.34,.30,6)
    elif k in('15 ','30 ','09 ','06 '): age(m,.26,.34,9)
    elif k=='17 ': age(m,.45,.10,5,(.16,.12,.07),.45)
    elif k in('01 ','02 ','03 '): age(m,.34,.30,4,(.085,.062,.042),.35); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.05
    elif k in('25 ','05 '): age(m,.35,.30,16,(.06,.055,.048),.4)
vin=[m for m in D.materials if m.name.startswith('14 ')][0]; blk=[m for m in D.materials if m.name.startswith('30 ')][0]
def hide(*names):
    for o in D.objects:
        if any(o.name==n or o.name.startswith(n+'.') for n in names): o.hide_render=True
hide('Dashboard','Dash pad','Glovebox','Glovebox lock','Glovebox lock lever','Heater box','Centre stack lip','Radio grille edge','Visor','Visor hinge')
def surf(name,rows,m,smooth_=True,uv=False,close=False):        # rows of equal length -> skin
    n=len(rows[0]); v=[p for r in rows for p in r]; f=[]
    for i in range(len(rows)-1):
        for j in range(n-1+close): a=i*n+j; b=i*n+(j+1)%n; f.append((a,b,b+n,a+n))
    me=mesh(name,v,f,m,smooth_)
    if uv:
        u=me.uv_layers.new(name='UVMap')
        for l in me.loops: i,j=divmod(l.vertex_index,n); u.data[l.index].uv=(j/(n-1),i/(len(rows)-1))
    return me
def rounded(P,R,n=9):            # polygon (y,z) with soft corners
    out=[]; k=len(P)
    for i in range(k):
        a,b,c=[Vector(P[(i+q)%k]) for q in(-1,0,1)]; r=R[i] if isinstance(R,(list,tuple)) else R; u=(a-b).normalized(); w=(c-b).normalized(); h=math.acos(max(-1,min(1,u.dot(w))))/2; d=r/math.tan(h); o_=b+(u+w).normalized()*(r/math.sin(h)); p0=b+u*d; p1=b+w*d; a0=math.atan2(p0.y-o_.y,p0.x-o_.x); a1=math.atan2(p1.y-o_.y,p1.x-o_.x); da=(a1-a0+math.pi)%(2*math.pi)-math.pi
        for q in range(n+1): t=a0+da*q/n; out.append((o_.x+r*math.cos(t),o_.y+r*math.sin(t)))
    return out
def even(P,n):                   # the same closed outline with n evenly spaced points
    Q=[Vector(p) for p in P]+[Vector(P[0])]; d=[0]; [d.append(d[-1]+(Q[i]-Q[i-1]).length) for i in range(1,len(Q))]; out=[]; j=1
    for i in range(n):
        t=d[-1]*i/n
        while d[j]<t: j+=1
        out.append(tuple(Q[j-1].lerp(Q[j],(t-d[j-1])/max(1e-9,d[j]-d[j-1]))))
    return out
def inset(P,d):                  # move a counter-clockwise outline inwards by d
    n=len(P); out=[]
    for i in range(n):
        a,c=P[i-1],P[(i+1)%n]; t=Vector((c[0]-a[0],c[1]-a[1])).normalized(); out.append((P[i][0]-t.y*d,P[i][1]+t.x*d))
    return out
def panel(name,P,prof,m,fill=True,bow=.0,wob=0):       # prof: [(inset, x)] from the back edge over the rim to the face
    ar=sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))); P=P if ar>0 else P[::-1]; P=even(P,max(96,int(sum(math.dist(P[i-1],P[i]) for i in range(len(P)))/.004))); rows=[[(x+wob*nrm4((y,z),14,3.1),y,z) for y,z in inset(P,d)] for d,x in prof]; cy=sum(p[0] for p in P)/len(P); cz=sum(p[1] for p in P)/len(P); x1=prof[-1][1]
    if fill:
        for k in(.94,.85,.72,.55,.37,.19,.02): rows.append([(x1+bow*(1-k*k)+wob*nrm4((cy+(y-cy)*k,cz+(z-cz)*k),14,3.1),cy+(y-cy)*k,cz+(z-cz)*k) for x,y,z in rows[len(prof)-1]])
    return surf(name,rows,m,True,False,True)
# ================= the moulded dash: one soft skin from the glass, over the roll, down to the shelf
def dprof(y):
    w=.0020*noise.noise(Vector((y*3.1,1.7,0)))+.0010*noise.noise(Vector((y*11,4.2,0))); cr=.004*math.cos(y*2.2); pu=.0022*noise.noise(Vector((y*7,9.1,0)))
    P=[(-.880,.934),(-.850,.941),(-.80,.9455),(-.74,.9495),(-.68,.9515),(-.62,.9515),(-.57,.949),(-.53,.944),(-.503,.9365),(-.484,.926),(-.4735,.913),(-.4715,.901),(-.4775,.891),(-.489,.8855),(-.500,.8835),(-.5045,.876),(-.506,.84),(-.507,.79),(-.507,.75),(-.505,.722),(-.512,.704)]
    return [(x+(pu if -.51<x<-.47 else 0),z+(w+cr if z>.88 else 0)) for x,z in P]
ys=[-.655+1.31*i/110 for i in range(111)]; add('dash skin',surf('dash skin',[[(x,y,z) for x,z in dprof(y)] for y in ys],vin))
# ================= centre stack
trap=rounded([(-.152,.930),(-.116,.703),(.118,.703),(.154,.930)],[.030,.036,.036,.030],10); X0=-.4470
add('stack body',panel('stack body',trap,[(-.004,-.525),(-.004,-.4545),(-.0015,-.4495),(.002,X0)],vin,False,0,.0006))
fr4=mat('Stack frame',(.085,.085,.083),.40,metal=.75); age(fr4,.40,.55,22,(.045,.042,.038),.6); add('stack frame',panel('stack frame',trap,[(.0005,X0-.002),(.0008,X0+.0022),(.0022,X0+.0050),(.0050,X0+.0062),(.0078,X0+.0052),(.0096,X0+.0022),(.0100,X0-.002)],fr4,False,0,.0007))
wv=mat('Dash veneer',(.060,.026,.012),.42); nt=wv.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mpv=nt.nodes.new('ShaderNodeMapping'); mpv.inputs['Scale'].default_value=(1,5,72); nsv=nt.nodes.new('ShaderNodeTexNoise'); nsv.inputs['Scale'].default_value=1.6; nsv.inputs['Detail'].default_value=8; nsv.inputs['Distortion'].default_value=1.1; rv=nt.nodes.new('ShaderNodeValToRGB'); el=rv.color_ramp.elements; el[0].position=.33; el[0].color=(.016,.0065,.003,1); el[1].position=.68; el[1].color=(.105,.047,.020,1); nt.links.new(tc.outputs['Object'],mpv.inputs[0]); nt.links.new(mpv.outputs[0],nsv.inputs['Vector']); nt.links.new(nsv.outputs['Fac'],rv.inputs[0]); nt.links.new(rv.outputs[0],b.inputs['Base Color'])
add('stack veneer',panel('stack veneer',trap,[(.0095,X0+.0002)],wv,True))
hp=rounded([(-.108,.913),(-.108,.808),(-.003,.808),(-.003,.913)],.006,5); add('heater rim',panel('heater rim',hp,[(-.0012,X0),(-.0012,X0+.0072),(.0002,X0+.0082),(.0016,X0+.0074),(.0018,X0)],fr4,False))
sw_=mat('Rocker',(.012,.012,.013),.30); age(sw_,.3,.4,30); lensr=mat('Rocker red',(.32,.008,.006),.35)
for i,z in enumerate((.892,.862,.832)):          # three rocker switches, one always pressed
    tl=.13 if i!=1 else -.16; bevel(add('rocker',boxm('rk4',(-.004,-.0125,-.0095),(.0055,.0125,.0095),sw_),None,Matrix.Translation((X0+.0085,-.024,z))@Matrix.Rotation(tl,4,'Y')),.0016,2); add('rocker well',boxm('rw4',(X0+.004,-.0385,z-.0112),(X0+.0104,-.0095,z+.0112),blk))
    if i==2: add('rocker lens',boxm('rl4',(.0052,-.005,.002),(.0060,.005,.0065),lensr),None,Matrix.Translation((X0+.0085,-.024,z))@Matrix.Rotation(tl,4,'Y'))
pod=rounded([(.014,.908),(.014,.820),(.128,.820),(.133,.908)],.015,8); add('stack pod',panel('stack pod',pod,[(-.001,X0),(-.001,X0+.0060),(.0010,X0+.0088),(.0035,X0+.0096),(.0080,X0+.0092),(.0100,X0+.0066),(.0120,X0+.0060)],vin,True,.0010,.0005))
for i in range(6): add('pod slot',boxm('ps4',(X0+.0055,.036,.839+i*.0105),(X0+.0078,.112,.8412+i*.0105),blk))
ash_=rounded([(-.064,.7345),(-.060,.7125),(.062,.7125),(.066,.7345)],.004,4); add('ashtray',panel('ashtray',ash_,[(0,X0),(0,X0+.0068),(.0012,X0+.0085),(.0030,X0+.0088)],fr4,True)); bevel(add('ashtray lip',boxm('al4',(X0+.0085,-.026,.7300),(X0+.0145,.028,.7330),fr4)),.0010)
# ================= glovebox: bowed door, pressed line, uneven gap, small dull lock
gb=rounded([(.184,.8815),(.187,.755),(.531,.755),(.533,.8815)],.021,9); add('glove door',panel('glove door',gb,[(0,-.503),(0,-.4905),(.0014,-.4868),(.0045,-.4848),(.0085,-.4842),(.0105,-.4855),(.0125,-.4866),(.0148,-.4856),(.0168,-.4847),(.0188,-.4841)],vin,True,.0022,.0010),None,Matrix.Translation((-.485,.36,.755))@Matrix.Rotation(math.radians(.35),4,'X')@Matrix.Rotation(math.radians(1.15),4,'Y')@Matrix.Translation((.485,-.36,-.755)))
lk=mat('Lock dull',(.30,.30,.29),.42,metal=.9); age(lk,.4,.4,40,(.05,.045,.04),.5); LQ=Matrix.Translation((-.4800,.361,.8560))@Matrix.Rotation(math.pi/2,4,'Y'); add('lock ring',lathe_('lr4',[(-.004,.0098),(.0012,.0095),(.0024,.0082),(.0022,.0066),(.0008,.0060)],lk,24),None,LQ); add('lock face',cyl('lf4',.0061,-.003,.0010,sw_,20),None,LQ); add('lock slot',boxm('ls4',(-.0008,-.0030,.0009),(.0008,.0030,.0014),lk),None,LQ@Matrix.Rotation(.5,4,'Z'))
# ================= the fur cover, like in the orange taxis: a black shaggy hide thrown over the dash
furb=mat('Fur base',(.006,.0055,.0055),.95); furm=mat('Fur',(.0085,.0076,.0074),.46); furm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.30
stk=lambda y: smooth((y+.172)/.022)*(1-smooth((y-.150)/.022))          # over the stack or not
def cover(y,hood=False):
    if hood: H=[(-.884,.958),(-.858,.957),(-.80,.9545),(-.74,.9575),(-.68,.9595),(-.63,.9595),(-.592,.9575)]
    else:
        hang=max(.15,.62+.38*nrm4((y,0),8,2.2)+.18*math.sin(y*37)); k=stk(y)
        P=[(-.884,.958),(-.858,.957),(-.80,.9555),(-.74,.9580),(-.68,.9600),(-.62,.9600),(-.565,.9575),(-.525,.9530),(-.495,.9455),(-.474,.9335),(-.4635,.9185),(-.4620,.9185-.021*hang),(-.4640,.9185-.034*hang)]; Q=[(-.884,.958),(-.858,.957),(-.80,.9555),(-.74,.9580),(-.68,.9600),(-.62,.9600),(-.565,.9580),(-.525,.9545),(-.495,.9495),(-.470,.9440),(-.4490,.9385),(-.4365,.9330),(-.4300+.003*hang,.9255)]; H=[(a[0]+(c[0]-a[0])*k,a[1]+(c[1]-a[1])*k) for a,c in zip(P,Q)]
    out=[]; n=30; d=[0]; [d.append(d[-1]+math.dist(H[i-1],H[i])) for i in range(1,len(H))]
    for i in range(n):
        s=d[-1]*i/(n-1); j=max(1,next((q for q in range(1,len(d)) if d[q]>=s-1e-9),len(d)-1)); u=(s-d[j-1])/max(1e-9,d[j]-d[j-1]); x=H[j-1][0]+(H[j][0]-H[j-1][0])*u; z=H[j-1][1]+(H[j][1]-H[j-1][1])*u; out.append((x,y,z+.004*math.cos(y*2.2)+.0035*nrm4((x,y),16,5.5)))
    return out
def grow(name,me,n,L0,seed):
    g=np.random.default_rng(seed); me.calc_loop_triangles(); V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); T=np.array([t.vertices[:] for t in me.loop_triangles]); a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; cr=np.cross(b-a,c-a); A=np.linalg.norm(cr,axis=1); i=g.choice(len(T),n,p=A/A.sum()); u=g.random((n,2)); fl=u.sum(1)>1; u[fl]=1-u[fl]; P=a[i]+(b[i]-a[i])*u[:,:1]+(c[i]-a[i])*u[:,1:]; Nn=cr[i]/A[i][:,None]; Nn*=np.where((Nn[:,2]+.6*Nn[:,0])<0,-1,1)[:,None]
    cl=np.array([noise.noise_vector(Vector(p)*34)[:] for p in P]); c2=np.array([noise.noise_vector(Vector(p)*105+Vector((7,1,3)))[:] for p in P]); pat=np.array([noise.noise(Vector(p)*9+Vector((2,5,1))) for p in P]); comb=np.array([.85,.0,-.05])[None]+np.stack([0*pat,1.1*pat,0*pat],1); comb=comb-Nn*(comb*Nn).sum(1)[:,None]; comb/=np.linalg.norm(comb,axis=1)[:,None]+1e-6
    up=(.55+.55*np.clip(pat+.25,0,1)+.35*g.random(n))[:,None]; d=comb*.75+Nn*up+cl*.95+c2*.45+g.normal(0,.16,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; bad=(d*Nn).sum(1)<.12; d[bad]+=Nn[bad]*.3; d/=np.linalg.norm(d,axis=1)[:,None]; L=(L0*(.55+.75*g.random(n))*(.85+.6*np.clip(pat,-.4,.6)))[:,None]; gd_=np.array([[0,0,-1.]])
    p0=P-Nn*.0015; p1=p0+d*L*.34; d2=d+gd_*.34+comb*.22+c2*.28; d2/=np.linalg.norm(d2,axis=1)[:,None]; p2=p1+d2*L*.34; d3=d2+gd_*.62+comb*.25+cl*.35; d3/=np.linalg.norm(d3,axis=1)[:,None]; p3=p2+d3*L*.32; pts=np.stack([p0,p1,p2,p3],1)
    hc=D.hair_curves.new(name); hc.add_curves([4]*n); hc.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel()); ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); w=(.75+.6*g.random(n))[:,None]*np.array([[.00030,.00027,.00020,.00004]]); ra.data.foreach_set('value',w.astype(np.float32).ravel()); hc.materials.append(furm); return add(name,hc)
o=add('fur R base',surf('fur R base',[cover(-.160+.762*i/96) for i in range(97)],furb)); grow('fur R hair',o.data,62000,.0245,31); o=add('fur L base',surf('fur L base',[cover(-.640+.50*i/50,True) for i in range(51)],furb)); grow('fur L hair',o.data,17000,.021,32)
# ================= things people leave there
pap4=mat('Paper',(.27,.245,.19),.85,vary=.25)
def sheet(name,w,l,curl,M,m=None): add(name,surf(name,[[((i/9-.5)*w,(j/9-.5)*l,curl*((i/9-.5)**2*4+.4*(j/9-.5)**2*4)+.0015*nrm4((i,j),.4,len(name))) for j in range(10)] for i in range(10)],m or pap4),None,M)
news=mat('Newspaper',(.36,.35,.31),.9,vary=.35)
for k in range(4): sheet('news%d'%k,.17,.30,.004+.003*k,Matrix.Translation((-.560,.355+.01*k,.7165+.0042*k))@Matrix.Rotation(math.radians(6-5*k),4,'Z'),news)
# ================= sun visor: padded, bent, hangs a little to one side, papers behind a rubber band
hl=[m for m in D.materials if m.name.startswith('17 ')][0]
def visor(yc,droop,seed):
    ol=rounded([(-.2025,.053),(-.2025,-.053),(.2025,-.053),(.2025,.053)],[.016,.027,.027,.016],8); R=[1,.985,.95,.85,.70,.5,.3,.1,.01]
    side=lambda sd,q: [[(sd*(.0098*(1-r**7)+.0016)+.0016*nrm4((y*r,z*r),13,q)-.006*((y*r/.2)**2),y*r,z*r+.0035*math.cos(y*r*9+seed)) for y,z in ol] for r in R]
    M=Matrix.Translation((-.3225,yc,1.2985))@Matrix.Rotation(math.radians(droop),4,'X')@Matrix.Rotation(-.29+.05*(seed%2),4,'Y'); add('visor4',surf('visor4',side(1,seed)[::-1]+side(-1,seed+4),hl,True,False,True),None,M); return M
MV=visor(.3215,-1.9,3); visor(-.3215,1.2,6)
bnd=mat('Rubber band',(.10,.07,.045),.6); add('visor band',boxm('vb4',(-.0008,-.0032,-.0555),(.0006,.0032,.0545),bnd),None,MV@Matrix.Translation((.0132,.055,0))); sheet('visor paper',.105,.074,.002,MV@Matrix.Translation((.0125,.062,-.0110))@Matrix.Rotation(math.radians(4),4,'X')@Matrix.Rotation(math.pi/2,4,'Y')); sheet('visor card',.090,.060,.001,MV@Matrix.Translation((.0140,.018,-.0060))@Matrix.Rotation(math.radians(-6),4,'X')@Matrix.Rotation(math.pi/2,4,'Y'))
print('DASH built')
