# f3_cabin.py: National radio in the blank slot, gauge light, steering wheel that follows the road, the driver and his right hand, the mirror
T_REACH,T_ON,T_TUNE0,T_LOCK,T_LEAVE,T_OFF=0.75,2.62,4.05,6.95,7.75,87.45
RX,RY,RZ=-.4235,.002,.768; KNL=Vector((RX+.011,RY-.0735,RZ)); KNR=Vector((RX+.011,RY+.0735,RZ))
silv=mat('Radio silver',(.55,.55,.53),.34,metal=.9,bump=(900,.05,.0004)); rblk=mat('Radio black',(.010,.010,.011),.42); chrome=mat('Radio chrome',(.75,.75,.74),.16,metal=1); knobm=mat('Knob black',(.014,.014,.015),.38); idx=mat('Knob line',(.85,.85,.80),.5,emit=.12)
bevel(add('radio face',boxm('rf',(RX-.016,RY-.091,RZ-.026),(RX,RY+.091,RZ+.026),silv)),.0016,3)
bevel(add('radio frame',boxm('rw',(RX-.004,RY-.0555,RZ-.0085),(RX+.0016,RY+.0555,RZ+.0225),rblk)),.0012)
add('radio line',boxm('rl',(RX,RY-.053,RZ-.0245),(RX+.0008,RY+.053,RZ-.0238),rblk))
for i in range(5): y=RY-.0405+i*.02025; bevel(add('radio key',boxm('rk',(RX-.002,y-.0088,RZ-.0222),(RX+.0062,y+.0088,RZ-.0118),rblk)),.0011)
dm=tex('Radio dial','dial.png',0,.25); nt=dm.node_tree; b=nt.nodes['Principled BSDF']; [nt.links.remove(l) for l in list(nt.links) if l.to_socket.name=='Emission Color']; t2=nt.nodes.new('ShaderNodeTexImage'); t2.image=D.images.load(TX+'dial_lit.png'); t2.image.pack(); uq=nt.nodes.new('ShaderNodeUVMap'); uq.uv_map='UVMap'; nt.links.new(uq.outputs[0],t2.inputs[0]); nt.links.new(t2.outputs[0],b.inputs['Emission Color'])
add('radio dial',quadx('dial',RY-.052,RY+.052,RZ-.0062,RZ+.0198,dm,RX+.0019))
ON=[(0,0),(T_ON,0),(T_ON+.07,.55),(T_ON+.14,.15),(T_ON+.24,1),(T_LOCK-.5,.92),(T_LOCK,1),(39.8,1),(42.2,.86),(43.0,1.05),(43.2,.7),(44.0,1),(T_OFF,1),(T_OFF+.06,.12),(T_OFF+.13,0),(END+2,0)]
flick=lambda t: 1+.05*noise.noise(Vector((t*7,3.3,0)))
def onv(t): return max(0,interp(ON,t)*(flick(t) if T_ON<t<T_OFF else 1))
es=b.inputs['Emission Strength']; dl=area('dial light',(RX+.018,RY,RZ+.007),(1,.0,-.03),(1,.83,.52),0,.10,None,.022); dl2=area('dial up light',(RX+.010,RY,RZ+.020),(.35,0,1),(1,.83,.52),0,.10,None,.01)
dl3=point('dial spill',(RX+.040,RY,RZ+.016),(1,.80,.48),0,None,.012)
for f in range(1,N+3):
    v=onv((f-1)/FPS)
    es.default_value=2.4*v; es.keyframe_insert('default_value',frame=f); dl.data.energy=.060*v; dl.data.keyframe_insert('energy',frame=f); dl2.data.energy=.016*v; dl2.data.keyframe_insert('energy',frame=f); dl3.data.energy=.011*v; dl3.data.keyframe_insert('energy',frame=f)
lin(nt); lin(dl.data); lin(dl2.data); lin(dl3.data)
# pointer: he tunes past the station and comes back; in the tunnel and at the end it moves on its own
pt=add('dial pointer',None); needle=mat('Pointer',(1,.10,.03),.4,emit=1.6); add('needle',boxm('nd',(RX+.0022,-.0006,RZ-.0046),(RX+.0030,.0006,RZ+.0180),needle),pt)
PX=[(0,.18),(T_TUNE0+.15,.18),(4.75,.36),(4.95,.35),(5.55,.62),(5.75,.61),(6.25,.815),(6.45,.80),(T_LOCK,.70),(41.3,.70),(41.9,.64),(42.25,.78),(42.6,.47),(43.1,.90),(43.45,.55),(44.2,.58),(50.4,.58),(52.6,.70),(84.6,.70),(85.9,.69),(END+2,.69)]
wob=lambda t: .004*noise.noise(Vector((t*9,1.7,0))) if T_TUNE0<t<T_LOCK else .010*noise.noise(Vector((t*13,8.7,0)))*smooth((t-41)/.6)*(1-smooth((t-44)/.6))
for f in range(1,N+3): t=(f-1)/FPS; pt.location=(0,RY-.052+.104*(.079+.853*(interp(PX,t)+wob(t))),0); pt.keyframe_insert('location',frame=f)
lin(pt); ne_=needle.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f in range(1,N+3): ne_.default_value=1.5*onv((f-1)/FPS); ne_.keyframe_insert('default_value',frame=f)
lin(needle.node_tree)
def knob(name,c,turn):
    e=add(name,None,None,Matrix.Translation(c)); Q=Matrix.Rotation(math.pi/2,4,'Y')
    add('kb',cyl('kb',.0150,-.0115,-.0062,chrome,36),e,Q); add('kk',lathe_('kk',[(-.0065,.0128),(.0085,.0121),(.0098,.0112)],knobm,44),e,Q); add('kc',cyl('kc',.0102,.0092,.0104,chrome,32),e,Q)
    for i in range(22): a=i/22*2*math.pi; add('rib',boxm('rib',(-.006,-.0007,.0117),(.0085,.0007,.0131),knobm),e,Matrix.Rotation(a,4,'X'))
    add('ki',boxm('ki',(.0098,-.0006,.0035),(.0109,.0006,.0100),idx),e)
    for f in range(1,N+3): e.rotation_euler=(math.radians(-turn((f-1)/FPS)),0,0); e.keyframe_insert('rotation_euler',frame=f)
    lin(e); return e
KL=[(0,-62),(T_ON-.16,-62),(T_ON,-22),(T_ON+.45,18),(T_OFF-.22,18),(T_OFF,-28),(T_OFF+.3,-62),(END+2,-62)]
turnL=lambda t: interp(KL,t); turnR=lambda t:(interp(PX,t)-.18)*330
knob('knob L',KNL,turnL); knob('knob R',KNR,turnR)
# ================= gauges: weak old bulbs behind the glass
for m in D.materials:
    if m.name.startswith('23 ') and m.node_tree and 'Principled BSDF' in m.node_tree.nodes: q=m.node_tree.nodes['Principled BSDF'].inputs; q['Emission Color'].default_value=(.74,1,.46,1); keyval(q['Emission Strength'],[(0,.62),(T_OFF+.45,.62),(T_OFF+.8,.0),(END+2,0)])
ink=[m for m in D.materials if m.name.startswith('23 ')][0]; dry=ink.copy(); dry.name='Ink unlit'; dry.node_tree.animation_data_clear(); dry.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
for o in D.objects:
    if o.name.startswith('Scale strip'): o.data=o.data.copy(); o.data.materials[0]=dry
for y in(-.452,-.264):
    g=point('gauge bulb',(-.4155,y,.955),(.72,1,.50),.006,None,.004); keyval(g.data,[(0,.006),(T_OFF+.45,.006),(T_OFF+.8,0),(END+2,0)],'energy')
D.objects['dash glow'].data.energy=.012; keyval(D.objects['dash glow'].data,[(0,.012),(T_OFF+.45,.012),(T_OFF+.8,0)],'energy')
# ================= steering wheel on a pivot
upd(); dg=bpy.context.evaluated_depsgraph_get(); rim=D.objects['Bakelite steering rim']; me=rim.evaluated_get(dg).to_mesh(); P=np.array([(rim.matrix_world@v.co)[:] for v in me.vertices]); rc=Vector(P.mean(0)); ax=Vector(np.linalg.svd(P-P.mean(0),full_matrices=False)[2][2]); ax=ax if ax.x>0 else -ax; print('WHEEL centre',[round(c,3) for c in rc],'axis',[round(c,3) for c in ax])
wp=add('WHEEL',None,None,Matrix.Translation(rc)); wp.rotation_mode='QUATERNION'; upd()
for o in list(D.objects):
    if o.name.startswith(('Bakelite steering rim','Steering rim','Sculpted steering spoke','Spoke •','Horn','Steering badge')) and o.type in('MESH','CURVE'): M=o.matrix_world.copy(); o.parent=wp; o.matrix_parent_inverse=Matrix.Translation(-rc); o.matrix_basis=M
wang=lambda t: math.degrees(math.atan(2.5*steer[min(len(steer)-1,max(0,int(round(t*FPS))))]))*13.5+1.6*noise.noise(Vector((t*1.4,2.2,0)))
for f in range(1,N+3): wp.rotation_quaternion=Quaternion(ax,math.radians(wang((f-1)/FPS))); wp.keyframe_insert('rotation_quaternion',frame=f)
lin(wp)
# ================= mirror: turned so that the front passenger meets the driver's eyes in it
mp=Vector((-.4175,0,1.2495)); mv=add('MIRROR',None,None,Matrix.Translation(mp)); mv.rotation_mode='QUATERNION'; upd()
CM=Vector((-.125,.275,1.135)); EY=Vector((-.035,-.335,1.190)); GL=Vector((-.4025,0,1.2495)); nrm=((CM-GL).normalized()+(EY-GL).normalized()).normalized()
for o in list(D.objects):
    if o.name.startswith(('Interior mirror',)): M=o.matrix_world.copy(); o.parent=mv; o.matrix_parent_inverse=Matrix.Translation(-mp); o.matrix_basis=M
mv.rotation_quaternion=Vector((1,0,0)).rotation_difference(nrm)
# ================= the driver, from the earlier cabin scene, with a new right arm
with D.libraries.load(HERE+'/a7.blend') as (a_,b_): b_.objects=[n for n in a_.objects if n.startswith('Driver ') and 'bench' not in n]
DR=[o for o in b_.objects if o]; [col.objects.link(o) for o in DR if not o.users_collection]; rig=[o for o in DR if o.type=='ARMATURE'][0]; hL=[o for o in DR if o.name.endswith('hand L')][0]; hR=[o for o in DR if o.name.endswith('hand R')][0]
sk_=D.materials['skin d'].node_tree; kb_=sk_.nodes['Principled BSDF'].inputs; kb_['Subsurface Weight'].default_value=.05; kb_['Roughness'].default_value=.62
for n in sk_.nodes:
    if n.type=='MIX' and n.data_type=='RGBA': n.inputs[6].default_value=(.17,.095,.062,1); n.inputs[7].default_value=(.30,.175,.115,1)
rig.animation_data_clear(); hL.animation_data_clear(); hR.animation_data_clear(); rig.hide_render=True; pb=rig.pose.bones
for bn in pb: 
    if bn.name.split('.')[0].rstrip('123') in('index','middle','ring','pinky','thumb','spine','chest','neck','head'): bn.rotation_mode='XYZ'; bn.rotation_euler=(0,0,0)
wl=(rc.x+.05,rc.y-.17,rc.z+.03)
def handm(loc,fd,pn): y=Vector(fd).normalized(); z=Vector(pn); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); return Matrix.Translation(loc)@Matrix((x,y,z)).transposed().to_4x4()
M=handm(wl,(-.55,.35,.75),(-.8,.2,-.5)); hL.rotation_mode='QUATERNION'; hL.location=M.translation; hL.rotation_quaternion=M.to_quaternion()
th=math.radians(49.1); MID=Vector((0.0332,0.0956,0.0621)); A_=Vector((-1,0,0))
def grip(c,phi,back=0.0,lift=0.0):      # hand that holds a knob at c; phi = roll of the hand around the knob
    f_=math.radians(phi); p=Vector((0,-math.sin(f_),-math.cos(f_))); y=A_*math.cos(th)-p*math.sin(th); z=A_*math.sin(th)+p*math.cos(th); x=y.cross(z); R=Matrix((x,y,z)).transposed()
    return Matrix.Translation(Vector(c)-R@MID+Vector((back,0,lift)))@R.to_4x4()
WR=handm((rc.x+.05,rc.y+.17,rc.z+.05),(-.55,-.35,.75),(-.8,-.2,-.5)); rl=lambda t:(turnL(t)+62)*.62+4; rr=lambda t: 26*math.sin(turnR(t)/57.3*1.15)+28
HK=[(0,WR),(T_REACH,WR),(1.62,grip(KNL,10,.075,.012)),(2.12,grip(KNL,4,.004)),(3.25,grip(KNL,rl(3.25),.004)),(3.62,grip((KNL+KNR)/2,30,.070,.010)),(T_TUNE0,grip(KNR,rr(T_TUNE0),.004)),(T_LEAVE,grip(KNR,rr(T_LEAVE),.004)),(8.25,grip(KNR,20,.085,.02)),(9.05,WR),(END+2,WR)]
def handpose(t):
    if 2.12<=t<=3.25: return grip(KNL,rl(t),.004)
    if T_TUNE0<=t<=T_LEAVE: return grip(KNR,rr(t),.004)
    for a,b in zip(HK,HK[1:]):
        if t<=b[0]: break
    u=smooth((t-a[0])/(b[0]-a[0])); return Matrix.Translation(a[1].translation.lerp(b[1].translation,u))@a[1].to_quaternion().slerp(b[1].to_quaternion(),u).to_matrix().to_4x4()
holdk=lambda t: smooth((t-1.35)/.75)*(1-smooth((t-8.0)/.9)); openk=lambda t:.35*math.exp(-((t-3.62)/.22)**2)+.5*math.exp(-((t-1.75)/.25)**2)+.4*math.exp(-((t-8.05)/.22)**2)
PIN={'index':((22.6,2.9),31.6,10.5),'middle':((31.6,1),40.6,18),'ring':((42.6,-6),52,30),'pinky':((49.6,-14),54,32)}
LEAN=[(0,0),(T_REACH,0),(1.9,.62),(3.2,.62),(4.0,1),(T_LEAVE,1),(9.0,0),(END+2,0)]
HEAD=[(0,(4,0,0)),(.9,(4,0,0)),(1.5,(13,-20,0)),(2.8,(13,-20,0)),(3.3,(4,0,0)),(4.1,(4,0,0)),(4.6,(13,-22,2)),(5.6,(13,-22,2)),(6.0,(4,-2,0)),(8.6,(4,-2,0)),(9.7,(1,-21,-2)),(12.4,(1,-21,-2)),(13.2,(4,0,0)),(END+2,(4,0,0))]
hR.rotation_mode='QUATERNION'; pq=None; DEND=47.0
for f in range(1,min(N+2,int(F(DEND))+2)):
    t=(f-1)/FPS; M=handpose(t); q=M.to_quaternion(); q=-q if pq and pq.dot(q)<0 else q; pq=q; hR.location=M.translation+Vector((0,0,.0012*noise.noise(Vector((t*3,5,0))))); hR.rotation_quaternion=q; hR.keyframe_insert('location',frame=f); hR.keyframe_insert('rotation_quaternion',frame=f)
    if f%2 and t>13: continue
    h=holdk(t); op=openk(t)
    for n,((x1,z1),x2,x3) in PIN.items():
        for k,(w_,g_) in enumerate(((42,x1),(42,x2),(42,x3))): j=pb[f'{n}{k+1}.R']; j.rotation_euler=(math.radians(w_+(g_-w_)*h-op*(12 if k==0 else 22)),0,math.radians(z1*h if k==0 else 0)); j.keyframe_insert('rotation_euler',frame=f)
    for k,(w_,g_) in enumerate((((0,0,0),(24.6,-4.5,15.6)),((10,0,0),(14.5,0,0)),((8,0,0),(13.5,0,0)))): j=pb[f'thumb{k+1}.R']; j.rotation_euler=[math.radians(a+(b-a)*h-(op*16 if i==0 else 0)) for i,(a,b) in enumerate(zip(w_,g_))]; j.keyframe_insert('rotation_euler',frame=f)
    le=interp(LEAN,t); hd=[interp([(k,v[i]) for k,v in HEAD],t) for i in range(3)]
    for bn,e in(('spine',(9*le,-10*le,9*le)),('chest',(7*le+.5*noise.noise(Vector((t*1.1,1,0))),-11*le,7*le)),('neck',tuple(.45*a+1.2*noise.noise(Vector((t*1.2,3+i,0))) for i,a in enumerate(hd))),('head',tuple(.55*a+1.6*noise.noise(Vector((t*1.3,9+i,0))) for i,a in enumerate(hd)))): pb[bn].rotation_euler=[math.radians(a) for a in e]; pb[bn].keyframe_insert('rotation_euler',frame=f)
lin(hR); lin(rig)
gh=D.materials['Grey hair'].node_tree.nodes['Principled BSDF'].inputs; gh['Base Color'].default_value=(.018,.016,.014,1); gh['Roughness'].default_value=.6
for o in DR:
    if o.name.endswith(('moustache','brows')):      # thick, dark, the same as in the photo on the shrine
        ra=o.data.attributes['radius'].data; q=np.empty(len(ra),np.float32); ra.foreach_get('value',q); ra.foreach_set('value',q*(2.6 if 'moust' in o.name else 1.8))
for m in D.materials:
    if m.name.startswith('13 ') and m.node_tree and 'Principled BSDF' in m.node_tree.nodes: m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.045
for s_,a_ in(('L',44),):
    for n in('index','middle','ring','pinky'):
        for k in(1,2,3): pb[f'{n}{k}.{s_}'].rotation_euler=(math.radians(a_),0,0)
    pb['thumb2.L'].rotation_euler=(math.radians(12),0,0)
for o in DR:
    if o.name.startswith('fare') or o.type in('ARMATURE','EMPTY'): continue
    only([o],0,46.7)
for t in(0,2.62,4.05,5.5,T_LOCK,11):
    S.frame_set(round(F(t))); upd(); g=lambda n,e='tail': rig.matrix_world@getattr(pb[n],e); w_=g('hand.R','head'); print('HAND t%.1f'%t,'wrist off %.0f mm'%((w_-hR.location).length*1000),'index',[round(c,3) for c in g('index3.R')],'thumb',[round(c,3) for c in g('thumb3.R')],'eye',[round(c,3) for c in [o for o in DR if o.name.endswith('eyeR')][0].matrix_world.translation])
