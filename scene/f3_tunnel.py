# f3_tunnel.py: Kandovan tunnel no. 11: stone portal with hazard stripes, snow, lane lights, two rows of sodium lamps that go out one after another, black, then fog
YC=-1.72; HW=4.75; prof_=[(YC+HW,0),(YC+HW,.9),(YC+HW,1.8),(YC+HW,2.6)]+[(YC+HW*math.cos(math.radians(a)),2.6+3.5*math.sin(math.radians(a))) for a in range(9,172,9)]+[(YC-HW,2.6),(YC-HW,1.8),(YC-HW,.9),(YC-HW,0)]
shot=mat('Tunnel concrete',(.20,.185,.165),.82,bump=(2.4,.7,.05),vary=.45); K=len(prof_); ss=[sp-.2+.7*i for i in range(int((se-sp+.2)/.7)+2)]; v=[];f=[]
for s in ss:
    for j,(y,z) in enumerate(prof_):
        d=.10*noise.fractal(Vector((s*.5,y*.6,z*.6)),1,2,4)+.05*noise.noise(Vector((s*2.2,y*2,z*2))); a=math.atan2(z-2.2,y-YC); v.append(W(s,y+d*math.cos(a)*(z>.1),max(0,z+d*math.sin(a)*(z>.1))))
for i in range(len(ss)-1):
    for j in range(K-1): a=i*K+j; f.append((a,a+1,a+K+1,a+K))
TUN=[add('tunnel',mesh('tunnel',v,f,shot,True),env)]
# walkways with yellow and black kerbs, cable tray, dirty tiles low on the walls
for side in(1,-1):
    y0=YC+side*(HW-.62); s=sp; k=0
    while s<se: TUN.append(add('kerb',boxm('kerb',(-1.0,-.31,0),(1.0,.31,.30),(ylw,blkm)[k%2]),env,PL(s+1,y0+side*.31))); s+=2.0; k+=1
    for z in(3.05,3.22):
        n=int((se-sp)/2); vv=[]; ff=[]
        for i in range(n+1): s=sp+2*i; y=YC+side*(HW-.10-.03*(z>3.1)); q=.05*abs(math.sin(i*1.57)); vv+=[W(s,y,z-q),W(s,y,z-q+.05)]
        for i in range(n): ff.append((2*i,2*i+1,2*i+3,2*i+2))
        TUN.append(add('cable',mesh('cable',vv,ff,rub if 'rub' in globals() else blkm),env))
# lamps: orange glass in two rows; the light itself is one lamp per pair
sod=mat('Sodium glass',(1,.44,.09),emit=46); deadg=mat('Dead glass',(.05,.035,.02),.3); LS=[]; s=sp+3.5
while s<se-3: LS.append(s); s+=6.8
car46=at(46.7); toff=lambda s: 44.75+(se-3-s)/(se-3-car46)*(46.75-44.75) if s>car46 else 46.75+(car46-s)/40
def blink(o,s,ener=None):
    a=toff(s); dips=[(43.62,43.70),(44.02,44.16)]; ev=[(0,1),*[(q,w) for d0,d1 in dips for q,w in((d0,0),(d1,1))],(a-.20,0),(a-.10,1),(a,0),(END+2,0)]
    if ener:
        for t,k in ev: o.data.energy=ener*(k if t<43 or k==0 else .9); o.data.keyframe_insert('energy',frame=round(F(t)))
        lin(o.data,'CONSTANT')
    else:
        for t,k in ev: o.hide_render=not k; o.keyframe_insert('hide_render',frame=round(F(t)))
for i,s in enumerate(LS):
    for sd in(-1,1):
        y=YC+sd*2.35; M=PL(s,y,5.60); TUN.append(add('lamp box',boxm('lb',(-.52,-.17,-.02),(.52,.17,.12),iron),env,M)); TUN.append(add('lamp dead',boxm('ld',(-.46,-.13,-.035),(.46,.13,-.02),deadg),env,M)); g_=add('lamp lit',boxm('ll',(-.46,-.13,-.055),(.46,.13,-.036),sod),env,M); blink(g_,s)
    l=area('sodium',(0,0,0),(0,0,-1),(1,.43,.085),330,3.6,env,.8); l.matrix_basis=PL(s,YC,5.42)@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Rotation(0,4,'X'); blink(l,s,330); only([l],26.4,999)
# portal: dressed stone, arch rim, hazard stripes, snow on top
stone=mat('Portal stone',(.26,.24,.21),.85,vary=.2); nt=stone.node_tree; b=nt.nodes['Principled BSDF']; [nt.links.remove(l) for l in list(nt.links) if l.to_socket.name=='Base Color']; uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; br=nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Color1'].default_value=(.34,.31,.27,1); br.inputs['Color2'].default_value=(.20,.185,.165,1); br.inputs['Mortar'].default_value=(.06,.055,.05,1); br.inputs['Scale'].default_value=1.0; br.inputs['Mortar Size'].default_value=.018; br.inputs['Brick Width'].default_value=.62; br.inputs['Row Height'].default_value=.31; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.03
nt.links.new(uv.outputs[0],br.inputs['Vector']); nt.links.new(br.outputs['Color'],b.inputs['Base Color']); nt.links.new(br.outputs['Fac'],bp.inputs['Height']); bp.invert=True; nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
ZT=8.9; YR,YL=YC+8.6,YC-8.6; PM=PL(sp,0); inn=[(y,z) for y,z in prof_]
def outer(y,z):
    if z<=2.7: return (YR if y>YC else YL,z)
    a=math.atan2(z-2.6,y-YC); c,s_=math.cos(a),math.sin(a); k=min((8.6/abs(c)) if abs(c)>1e-6 else 1e9,((ZT-2.6)/s_) if s_>1e-6 else 1e9); return (YC+c*k,2.6+s_*k)
out=[outer(y,z) for y,z in inn]; v=[(0,y,z) for y,z in inn]+[(0,y,z) for y,z in out]+[(-.9,y,z) for y,z in inn]; f=[]; n=len(inn)
for j in range(n-1): f+=[(j,j+n,j+n+1,j+1),(j,j+1,j+2*n+1,j+2*n)]
me=mesh('portal',v,f,stone); u=me.uv_layers.new(name='UVMap'); [setattr(u.data[l.index],'uv',(me.vertices[l.vertex_index].co.y+me.vertices[l.vertex_index].co.x,me.vertices[l.vertex_index].co.z)) for l in me.loops]; POR=[add('portal',me,env,PM)]
cs=[(YR,0,ZT),(YL,0,ZT)]; me=mesh('portal corners',[(0,YR,2.6),(0,YR,ZT),(0,YL,ZT),(0,YL,2.6)],[(0,1,2,3)],stone); bevel(me and add('cornice',boxm('cor',(-.7,YL-.15,ZT-.02),(.18,YR+.15,ZT+.38),conc),env,PM),.04)
# rim of the arch, painted
rim_=mat('Rim white',(.60,.59,.54),.7,vary=.3); v=[];f=[]
for j,(y,z) in enumerate(inn): a=math.atan2(max(0,z-2.6),y-YC); v+=[(.05,y,z),(.05,y+.34*math.cos(a),z+.34*math.sin(a)*(z>2.6)),(-.3,y,z)]
for j in range(n-1): f+=[(3*j,3*j+1,3*j+4,3*j+3),(3*j,3*j+3,3*j+5,3*j+2)]
POR.append(add('arch rim',mesh('arch rim',v,f,rim_),env,PM))
for sd in(1,-1):          # slanted hazard stripes left and right of the mouth
    y0=YC+sd*(HW+.36); w=1.05*sd
    for k in range(13): z=.10+.26*k; q=[(.06,y0,z),(.06,y0+w,z+.42),(.06,y0+w,z+.68),(.06,y0,z+.26)]; POR.append(add('hazard',mesh('hz',q if sd>0 else q[::-1],[(0,1,2,3)],(ylw,blkm)[k%2]),env,PM))
sg=tex('Tunnel sign','sign_tunnel.png',.32,.5,.8); POR.append(add('tunnel sign',quadx('ts',YC-1.9,YC+1.9,6.75,7.83,sg,.09),env,PM)); g1=tex('Lane go','lane_go.png',11,.5,0); g2=tex('Lane x','lane_x.png',11,.5,0)
for y,m in((.12,g1),(-3.56,g2)): POR.append(add('lane box',boxm('lb',(-.12,y-.36,4.62),(-.02,y+.36,5.34),iron),env,PM)); POR.append(add('lane light',quadx('ln',y-.31,y+.31,4.67,5.29,m,-.01),env,PM))
for y in(YC-6.2,YC+6.2):
    POR.append(add('flood',boxm('fd',(.1,y-.2,7.3),(.4,y+.2,7.55),iron),env,PM)); l=spot('portal lamp',(0,0,0),(0,0,-1),(1,.60,.26),2600,118,env,.1); l.matrix_basis=PM@Matrix.Translation((3.2,y*.72-.4,8.6))@Vector((-1,0,-1.05)).to_track_quat('-Z','Y').to_matrix().to_4x4(); POR.append(l)
# mountain over the portal, white with snow
v=[];uvs=[];f=[]; NX=74; NZ=34
for i in range(NX+1):
    for j in range(NZ+1):
        y=YC-46+92*i/NX; h=j/NZ; z=ZT+.1+58*h**1.35; lo=max(0,abs(y-YC)-8.4); z-=lo*.55*(1-h)*(1 if lo>0 else 0); x=-.55-(z-ZT)*.85+lo*.42*(1-h)+2.6*noise.fractal(Vector((y*.10,z*.12,5)),1,2,5)*min(1,h*5+lo*.2)
        v.append((x,y,z)); uvs.append((1.0,0))
for i in range(NX):
    for j in range(NZ): a=i*(NZ+1)+j; f.append((a,a+NZ+1,a+NZ+2,a+1))
me=mesh('mountain',v,f,rockm,True); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([uvs[l.vertex_index] for l in me.loops],np.float32).ravel()); POR.append(add('mountain',me,env,PM))
v=[];f=[]; nn=60
for i in range(nn+1):
    y=YL-.1+(YR-YL+.2)*i/nn
    for k,(x,z) in enumerate(((.2,0),(.16,.24),(-.2,.36),(-.7,.30))): v.append((x+.05*noise.noise(Vector((y*1.3,k,0))),y,ZT+.36+z*(1+.5*noise.noise(Vector((y*.7,k*.3,3))))))
for i in range(nn):
    for k in range(3): a=4*i+k; f.append((a,a+4,a+5,a+1))
POR.append(add('snow cap',mesh('snow cap',v,f,snowm,True),env,PM))
only(POR,27,T_PORT+.9); only(TUN,34,T_EXIT+1.2)
# snow in the air on the last kilometre: a still cloud of flakes that the headlamps run into (none where the car itself passes)
rf=random.Random(9); v=[];f=[]; flake=mat('Flake',(.95,.96,1),.6,emit=.03); k=0
for i in range(6500):
    s=at(33.4)+rf.random()*(sp-at(33.4)-.5); y=YC-7+rf.random()*14; z=.1+rf.random()*5.6
    if -1.0<y<1.0 and z<1.62: continue
    if rf.random()>smooth((s-at(33.4))/40)*.9+.1: continue
    c=W(s,y,z); r=rf.uniform(.010,.021); b=len(v); v+=[c+Vector(q)*r for q in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; f+=[(b+a_,b+b_,b+c_) for a_,b_,c_ in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
only([add('snowfall',mesh('snowfall',v,f,flake),env)],32,T_PORT+.5)
