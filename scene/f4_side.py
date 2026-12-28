# f4_side.py: dim signs, cars from the other side, the taxi pulled over with a man and his torch, the hejleh
S3=open(HERE+'/f3_south.py').read(); N3=open(HERE+'/f3_north.py').read()
galv=mat('Galvanised',(.16,.165,.17),.5,metal=.7,vary=.25); ylw=mat('Block yellow',(.26,.17,.015),.8,vary=.4); blkm=mat('Block black',(.014,.014,.014),.8,vary=.3); iron=mat('Dark iron',(.02,.02,.021),.6,metal=.4)
exec(piece('def sign(','sign(\'chalus\'',S3)); exec(piece('def thin(C','thin(PEO)',S3)); exec(piece('def stand(','ASH+=stand',S3).replace('thin(CKH)\n',''))
def dirty(m,lo=.30):          # road dirt and old foil: the plate never shines evenly
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.6; ns.inputs['Detail'].default_value=5; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.36; mr.inputs[2].default_value=.62; mr.inputs[3].default_value=lo; nt.links.new(tc.outputs['Object'],ns.inputs['Vector']); nt.links.new(ns.outputs['Fac'],mr.inputs[0])
    for sk in('Emission Color','Base Color'):
        l=[q for q in nt.links if q.to_socket==b.inputs[sk]][0]; src=l.from_socket; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; nt.links.new(src,mx.inputs[6]); nt.links.new(mr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs[sk])
DIM=.125                                                      # how strongly the plates shine back at our lamps
sign('chalus','sign_chalus.png',at(SIGNS['chalus']),3.45,1.65,2.3,1.38,SIGNS['chalus'],peak=DIM); sign('rock','sign_rock.png',at(SIGNS['rock']),2.85,1.25,.98,1.285,SIGNS['rock'],(0,),peak=DIM*1.1,alpha=True)
sign('tunnel2','sign_tunnel2.png',at(SIGNS['tunnel']),3.45,1.60,2.3,1.165,SIGNS['tunnel'],peak=DIM); sign('lights','sign_lights.png',at(SIGNS['lights']),3.15,1.45,1.75,1.02,SIGNS['lights'],peak=DIM)
for i,t in enumerate(CHEV): sign('chev%d'%i,'chevron.png',at(t),2.80,.95,.50,.633,t,(0,),turn=-16,peak=DIM*.9)
for m in D.materials:
    if m.name.startswith('S '): dirty(m)
# ================= cars from the other side. Only the lamps are seen, the bodies are dark
obody=mat('Oncoming body',(.030,.030,.033),.4); tarp=mat('Truck tarp',(.035,.033,.028),.9,bump=(5,.6,.03)); rubb=mat('Oncoming tyre',(.010,.010,.010),.9); ON_L=[]
def lampdisc(name,r,m): return cyl(name,r,0,.02,m,20)
def oncoming(tp,kind):
    e=add('ONC %.0f'%tp,None,env); e.rotation_mode='XYZ'; v={'truck':7.6,'oneeye':8.2}.get(kind,9.0); t0=8.5; y=-3.5; col_=(1,.93,.80) if kind in('sedan','flash') else (1,.84,.60) if kind=='oneeye' else (1,.97,.92); base={'truck':380,'oneeye':300}.get(kind,320); W0={'truck':1500,'oneeye':1300}.get(kind,1100)
    lm=mat('Lamp %.0f'%tp,(1,.95,.85),emit=base,ecol=col_); Q=Matrix.Rotation(-math.pi/2,4,'Y'); sw=[]
    if kind=='truck':
        bevel(add('cab',boxm('cab',(-3.55,-1.18,.55),(-1.55,1.18,2.85),obody),e),.10,3); bevel(add('box',boxm('box',(-1.40,-1.25,.95),(5.3,1.25,3.45),tarp),e),.06,2); add('chassis',boxm('chs',(-3.4,-.9,.45),(5.2,.9,.95),rubb),e)
        for x in(-2.6,2.4,3.7):
            for yy in(-1.0,1.0): add('wheel',cyl('wh',.5,-.16,.16,rubb,24),e,Matrix.Translation((x,yy,.5))@Matrix.Rotation(math.pi/2,4,'X'))
        amb_=mat('Clearance',(1,.42,.05),emit=60); grn=mat('Clearance green',(.10,1,.35),emit=40); L=[(-3.57,yy,.88,.10,1) for yy in(-.92,.92)]
        for yy in(-1.0,-.5,0,.5,1.0): add('marker',lampdisc('mk',.035,amb_),e,Matrix.Translation((-3.57,yy,2.93))@Q)
        for yy in(-1.22,1.22): add('marker',lampdisc('mk',.03,grn),e,Matrix.Translation((-3.5,yy,1.75))@Q)
    else:
        bevel(add('body',boxm('ob',(-2.0,-.80,.30),(2.0,.80,.86),obody),e),.09,3); bevel(add('roof',boxm('or',(-.75,-.68,.80),(1.45,.68,1.38),obody),e),.17,3)
        for x in(-1.25,1.25):
            for yy in(-.72,.72): add('wheel',cyl('wh',.30,-.10,.10,rubb,20),e,Matrix.Translation((x,yy,.30))@Matrix.Rotation(math.pi/2,4,'X'))
        L=[(-2.02,yy,.62,.078,1) for yy in(-.56,.56)]
        if kind=='oneeye': L=L[:1]
    for x,yy,z,r,k in L:
        add('onc lamp',lampdisc('ol',r,lm),e,Matrix.Translation((x,yy,z))@Q); s_=spot('onc beam',(x-.08,yy,z),(-1,.035,-.030),col_,W0*k,80,e,.06,.95); sw.append(s_)
    ON_L.append((tp,1.35 if kind=='truck' else 1.0))
    if kind=='flash':      # he warns us about something ahead: full beam twice
        for a,b,k in((0,99,1),):
            K=[(tp-t0,1),(tp-2.62,1),(tp-2.56,3.4),(tp-2.30,3.4),(tp-2.24,1),(tp-2.02,1),(tp-1.96,3.6),(tp-1.66,3.6),(tp-1.60,1),(tp+2,1)]
            keyval(lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],[(q,base*w) for q,w in K]); [keyval(s_.data,[(q,W0*w) for q,w in K],'energy') for s_ in sw]
    for f in range(max(1,int(F(tp-t0))),min(N+2,int(F(tp+1.7)))):
        t=(f-1)/FPS; M=PL(at(tp)+(tp-t)*v,y+.10*nz_(t,tp,.4),.012*nz_(t,tp+3,3.1),180); e.location=M.translation; e.rotation_euler=M.to_euler('XYZ',e.rotation_euler); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
    lin(e); only(list(e.children),max(0,tp-t0),tp+1.5); return e
for tp,kind in ONC: oncoming(tp,kind)
# ================= the taxi: ours, pulled over, hazards on, everybody inside sitting still
with D.libraries.load(HERE+'/people.blend') as (a_,b_): b_.collections=['PEOPLE']
PEO=b_.collections[0]; thin(PEO)
T_=piece("CC=add('CRASHED TAXI'","es=amb.node_tree"); T_=T_.replace("with D.libraries.load(HERE+'/people.blend') as (a,b): b.collections=['PEOPLE']\n",'').replace('b.collections[0]','PEO').replace("PL(sc,yc,.03,-23)@Matrix.Rotation(math.radians(2.2),4,'X')@Matrix.Rotation(math.radians(1.6),4,'Y')","PL(sc,yc,.0,-5)"); exec(T_)
for o in list(CC.children):      # the join step copies only what is fixed to the body, so the wheels stay instances
    if o.name.startswith('twin 06'): print('WHEELS',o.name,[q.name for q in o.instance_collection.objects if q.animation_data][:3]); o.name='wheels of '+o.name[5:]
es=amb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; f0=max(1,int(F(T_TX-11))); f1=int(F(T_TX+6)); HAZ=[]
for f in range(f0,f1+1):
    k=(f-f0)%11; e=[.55,1,1,1,.95,.35,.10,.02,0,0,0][k]; es.default_value=.03+26*e; es.keyframe_insert('default_value',frame=f)
    if k==0: HAZ.append((f-1)/FPS)
    for o,p in hz: o.data.energy=p*e; o.data.keyframe_insert('energy',frame=f)
for o,p in hz: lin(o.data)
lin(amb.node_tree); exec(piece('# their front passenger is filming too','# his bag on the asphalt')); only(fam(CC),T_TX-9.5,T_TX+3.6)
# red triangle on the road behind it
trm=mat('Triangle',(.55,.01,.01),.4,emit=1,ecol=(1,.03,.015)); v=[];fa=[]; R_,r_=.29,.215
for k in range(3): a=math.radians(90+120*k); v+=[(0,R_*math.cos(a),R_*math.sin(a)),(0,r_*.86*math.cos(a),r_*.86*math.sin(a))]
for k in range(3): j=(k+1)%3; fa.append((2*k,2*j,2*j+1,2*k+1))
s_tr=sc+0-12.5; tr=add('triangle',mesh('triangle',v,fa,trm),env,PL(s_tr,2.02,.17,6)); keyval(trm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],[(0,.05),(T_TX-6,.3),(T_TX-3.6,2.4),(T_TX-2.4,1.6),(T_TX,.1)]); only([tr],T_TX-9,T_TX+.5)
# the man: next to the boot, torch in his right hand, waving us past. His head follows the phone
old_=lambda t: 7.5 if t<4.6 else 7.5-(7.5-1.1)*min(1,(t-4.6)/3.6)**.8
FX0=sum(old_(f/FPS) for f in range(1,151))/FPS+6.9
exec(piece('# ================= the man with the white bag','camW=[]')); thin(MH)
BM_=PL(sman,2.02,0,-3); men=stand(MB,MH,NP,face,BM_,T_MAN-1.4,T_MAN+1.6,'man',.9); only(men,T_MAN-9,T_MAN+2)
vb_=[o for o in MB.objects if o.name.startswith('B body')][0]; HP=max((v.co for v in vb_.data.vertices if v.co.z>.8),key=lambda q:.8*q.x-.5*q.y).copy(); print('HAND',[round(c,2) for c in HP])
TP=BM_@(HP+Vector((-.045,.030,-.012))); tb_=add('torch body',cyl('tb',.017,-.115,.012,iron,16,.024),env); tb_.rotation_mode='QUATERNION'; tm_=mat('Torch glass',(1,1,1),emit=100,ecol=(.88,.95,1)); td=add('torch glass',lampdisc('tg',.030,tm_),env); td.rotation_mode='QUATERNION'; tl=spot('torch beam',(0,0,0),(1,0,0),(.86,.94,1),420,42,env,.02,.7); tl.rotation_mode='QUATERNION'; TE=tm_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f in range(max(1,int(F(T_MAN-8.5))),int(F(T_MAN+2))):
    t=(f-1)/FPS; c=npos[f-1]@Vector((-.1,.3,1.15)); d=(c-TP).normalized(); sw=math.sin(t*2*math.pi*.92); yaw=math.radians(27*sw+4*nz_(t,71,.7)); pit=math.radians(-7+9*math.cos(t*2*math.pi*.92*2)*.6+4*nz_(t,72,.8)); q=Matrix.Rotation(yaw,3,'Z')@d; q=(q+Vector((0,0,math.tan(pit)))).normalized(); dn_=smooth((t-T_MAN+1.55)/.75); q=(q*(1-dn_)+(BM_.to_3x3()@Vector((.55,-.38,-.95))).normalized()*dn_).normalized(); al=max(0,q.dot(d))
    td.location=TP+q*.012; td.rotation_quaternion=q.to_track_quat('Z','Y'); tb_.location=TP; tb_.rotation_quaternion=q.to_track_quat('Z','Y'); tb_.keyframe_insert('location',frame=f); tb_.keyframe_insert('rotation_quaternion',frame=f); tl.location=TP+q*.05; tl.rotation_quaternion=q.to_track_quat('-Z','Y')
    for o in(td,tl): o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    TE.default_value=40+2600*al**26; TE.keyframe_insert('default_value',frame=f)
lin(td); lin(tl); lin(tm_.node_tree); lin(tb_); only([td,tl,tb_],T_MAN-8.5,T_MAN+1.8)
# ================= the hejleh at the edge of the road
HJ=W(sh,2.35); toC=(npos[int(F(T_SH-2.0))-1]@Vector((-.3,.35,0))-HJ); hjA=math.atan2(toC.y,toC.x); HM=Matrix.Translation(HJ)@Matrix.Rotation(hjA,4,'Z'); HC=HM.translation.copy(); HC.z=1.45
SHIFT=0; JO=49.7-(T_SH-2.35); N2=N; H_=piece("HE=add('HEJLEH'",'EX=[').replace('range(int(F(41.7))-SHIFT,N2+2)','range(int(F(T_SH-10)),int(F(T_SH+4)))').replace('for f in range(1,N2+2): S.view','for f in []: S.view'); exec(H_)
exec(piece('# a second print of the photo on the side','rf=refl.node_tree')); only(fam(HE),T_SH-9,T_SH+3.2)
rf=refl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; keyval(rf,[(0,1.2),(T_DIE,1.2),(T_DIE+.4,0),(END,0)])
