# f4_beads.py: the prayer beads as a real thing. 33 loose beads on a slack thread round the mirror's stalk, two strands of unequal length, the long bead and the tassel at the join.
# Small physics run (position based, 40 steps a frame) in the car: bends, braking, bumps, the push of the truck. Mirror turned to the driver and trembling. Every bead keyed on its own.
import hashlib
for o in list(D.objects):
    if o.name.startswith(('bead','tassel','tasbih pivot')): D.objects.remove(o,do_unlink=True)
# ================= mirror: turned to the driver, never quite still
MP=Vector((-.4175,0,1.2495)); EYE_=Vector((-.035,-.335,1.19)); REAR_=Vector((1.2,0,1.10)); GL_=Vector((-.4025,0,1.2495)); nm_=((EYE_-GL_).normalized()+(REAR_-GL_).normalized()).normalized(); QM=Vector((1,0,0)).rotation_difference(nm_)
def jolts(t,k,om): return sum(a*math.exp(-(t-t0)*k)*math.sin((t-t0)*om) for t0,a in JOLT if t-1.5<t0<=t)
def mirq(t):          # tremble of an old mirror: engine and road, more on bad patches
    k=.35+.65*min(1,interp(VK,t)/9.7); return Euler((.0016*k*nz_(t,81,17),.0042*k*nz_(t,82,14)+.010*jolts(t,8,52),.0030*k*nz_(t,83,11)+.006*jolts(t,7,43)),'XYZ').to_quaternion()@QM
mv=add('MIRROR',None,None,Matrix.Translation(MP)); mv.rotation_mode='QUATERNION'; upd()
for o in list(D.objects):
    if o.name.startswith('Interior mirror'): M=o.matrix_world.copy(); o.parent=mv; o.matrix_parent_inverse=Matrix.Translation(-MP); o.matrix_basis=M
for f in range(1,N+3): mv.rotation_quaternion=mirq((f-1)/FPS); mv.keyframe_insert('rotation_quaternion',frame=f)
lin(mv)
# ================= the string
nL,nR=14,19; rng4=np.random.default_rng(12); nB=nL+nR; K_=nL; I_=nB+1; T1,T2,T3=I_+1,I_+2,I_+3; nP=I_+4
rad=np.full(nP,.00455); rad[:]*=1+rng4.normal(0,.028,nP); rad[K_]=.0032; rad[I_]=.0046; rad[T1]=.0042; rad[T2]=.004; rad[T3]=.003; SEP={5,nL+13}                  # two flat separator beads
for i in SEP: rad[i]=.0036
mass=np.full(nP,.55); mass[K_]=.7; mass[I_]=.8; mass[T1]=.35; mass[T2]=.30; mass[T3]=.22; W_=1/mass
LL,LR=.046,.0410; YA=.0062; HB=np.array([.0135,.1085,.0355])                                                                # bare thread left and right, half size of the mirror housing
seq=list(range(nL))+[K_]+list(range(nL+1,nB+1)); E=[]
for a,b in zip(seq,seq[1:]): d=rad[a]+rad[b]; slack=.045 if a>=K_ else .012; E.append((a,b,d*.985,d*(1+slack)))
E+=[(K_,I_,.0205,.0205),(I_,T1,.0115,.0125),(T1,T2,.0185,.0200),(T2,T3,.0200,.0215)]
IT=np.arange(1,nL); JT=nB-IT; UT=(IT/(nL-1))**1.15       # pairs of beads at the same height, and how far down they are
def pack(L): A=np.array([(a,b) for a,b,_,_ in L]); return A[:,0],A[:,1],np.array([q[2] for q in L]),np.array([q[3] for q in L])
C0=pack([e for i,e in enumerate(E[:nB]) if i%2==0]+[E[nB],E[nB+2]]); C1=pack([e for i,e in enumerate(E[:nB]) if i%2==1]+[E[nB+1],E[nB+3]])
B3=[(seq[i],seq[i+2],1.60*(rad[seq[i]]+rad[seq[i+2]])*.5*2*.5*1.0) for i in range(len(seq)-2)]; BI=[pack([(a,b,.93*(rad[a]+rad[b]+2*rad[c_]),9) for (a,b,_),c_ in zip(B3[q::3],seq[1+q::3])]) for q in range(3)]
nb={(a,b) for a,b,_,_ in E}|{(b,a) for a,b,_,_ in E}|{(a,b) for a,b,_ in B3}; PI,PJ=np.array([(i,j) for i in range(nP) for j in range(i+1,nP) if (i,j) not in nb and not(i>=I_ and j>=I_)]).T; DM=rad[PI]+rad[PJ]
def solve(x,C,hard=1.0):
    a,b,lo,hi=C; d=x[a]-x[b]; L=np.sqrt((d*d).sum(1))+1e-12; c=np.where(L>hi,L-hi,np.where(L<lo,L-lo,0)); g=(d/L[:,None])*(hard*c/(W_[a]+W_[b]))[:,None]; x[a]-=g*W_[a][:,None]; x[b]+=g*W_[b][:,None]
def rope(x,i,a,L):
    d=x[i]-a; q=math.sqrt(float(d@d))
    if q>L: x[i]=a+d*(L/q)
def acc(t):            # what the beads feel inside the car (m/s2)
    v=interp(VK,t); ax=(interp(VK,t+.12)-interp(VK,t-.12))/.24; ay=.82*v*v*interp(KK,sn(t)); r=min(1,v/8)
    ay+=r*(.60*nz_(t,91,1.15)+.45*nz_(t,92,3.1))+1.1*jolts(t,5,15); ax+=r*(.50*nz_(t,93,1.05)+.30*nz_(t,94,2.7)); az=-9.81+r*(1.1*nz_(t,95,5.3)+.9*nz_(t,96,9.7))+2.6*jolts(t,6,26)
    for tp,kind in ONC:
        k=1.25 if kind=='truck' else .45; ay+=k*math.exp(-((t-tp+.10)/.15)**2)-.75*k*math.exp(-((t-tp-.22)/.22)**2)
    return np.array([ax,ay,az])
CODE=hashlib.md5((open(HERE+'/f4_beads.py').read().split('\n# ================= build')[0]+repr((VK,KT,JOLT,ONC,N))).encode()).hexdigest(); CF=HERE+'/f4_beads.npz'
if os.path.exists(CF) and str(np.load(CF)['key'])==CODE: XS=np.load(CF)['x']
else:
    tm0=__import__('time').time(); SUB=40; h=1/FPS/SUB; x=np.zeros((nP,3)); a0=np.array([-.434,0,1.285])
    for i in range(nL): x[i]=a0+[0,-.011+.0004*i,-LL-.0091*i]
    x[K_]=a0+[0,-.004,-LL-.0091*nL]; x[I_]=x[K_]+[0,0,-.0205]; x[T1]=x[I_]+[0,0,-.012]; x[T2]=x[T1]+[0,0,-.019]; x[T3]=x[T2]+[0,0,-.021]
    for q,i in enumerate(range(nB,nL,-1)): x[i]=a0+[-.004+.004*math.sin(q*.4),.008+.016*math.sin(min(1,q/(nR-3))*math.pi*.9),-LR-.0091*min(q,nR-3)+.0085*max(0,q-nR+3)]
    phU=None; v=np.zeros_like(x); XS=np.zeros((N+3,nP,3)); PRE=int(5*FPS); hm=HB+0
    for f in range(-PRE,N+3):
        for sb in range(SUB):
            t=(f+sb/SUB)/FPS-1/FPS; tt=max(0,t); g=acc(tt) if sb%4==0 else g
            if sb%4==0:
                R=np.array(mirq(tt).to_matrix()); jit=np.array([.0003*nz_(tt,84,13),.0004*nz_(tt,85,16)+.0009*jolts(tt,8,47),.0004*nz_(tt,86,19)]); mp_=np.array(MP)+jit; aL=mp_+R@np.array([-(hm[0]+.002),-YA,hm[2]]); aR=mp_+R@np.array([-(hm[0]+.006),YA,hm[2]])
            if sb%4==0:        # years of turning left a twist in the thread: the lower loop keeps turning slowly, the strands cross
                e=x[JT]-x[IT]; ph_=np.arctan2(e[:,1],e[:,0]); phU=ph_.copy() if phU is None else phU+((ph_-phU+np.pi)%(2*np.pi)-np.pi); want=1.5+UT*(2.6+.8*nz_(max(-4,t),98,.10)+.4*nz_(max(-4,t),99,.31)); th_=np.stack([-np.sin(ph_),np.cos(ph_),0*ph_],1); rv=((v[JT]-v[IT])*th_).sum(1); tw_=((8.5*np.clip(want-phU,-1.3,1.3)-16.0*rv)*UT*np.minimum(1,np.hypot(e[:,0],e[:,1])/.010))[:,None]*th_; fT=np.zeros_like(x); fT[JT]+=tw_; fT[IT]-=tw_
            v+=(g+fT)*h; v*=1-(1.15 if f>-40 else 3.0)*h; p=x.copy(); x+=v*h
            for it in range(2):
                rope(x,0,aL,LL); rope(x,nB,aR,LR); solve(x,C0); solve(x,C1)
                d=x[PI]-x[PJ]; q2=(d*d).sum(1); hit=np.nonzero(q2<DM*DM)[0]
                if len(hit):
                    a,b=PI[hit],PJ[hit]; L=np.sqrt(q2[hit])+1e-9; w=W_[a]+W_[b]; gg=(d[hit]/L[:,None])*((L-DM[hit])/w*.8)[:,None]; np.add.at(x,a,-gg*W_[a][:,None]); np.add.at(x,b,gg*W_[b][:,None])
                for C in BI: solve(x,C,.55)
                y=(x-mp_)@R; pen=(np.abs(y[:,1])<hm[1])&(y[:,2]>-hm[2]-.6*rad)&(y[:,2]<hm[2])&(y[:,0]>-hm[0]-rad)&(y[:,0]<hm[0]*.4)      # the back of the mirror housing
                if pen.any(): y[pen,0]=-hm[0]-rad[pen]; x=y@R.T+mp_
            v=(x-p)/h; s_=np.array(seq); vm=v[s_].copy(); vm[1:-1]=(v[s_[:-2]]+v[s_[2:]])/2; v[s_]+=(vm-v[s_])*min(1,9*h)
        if f>=0: XS[f]=x
    np.savez_compressed(CF,x=XS,key=CODE); print('BEADS physics %.0f s'%(__import__('time').time()-tm0))
tip=XS[:N,T3]-XS[:N,T3].mean(0); mid_=XS[:N,nL-4]-XS[:N,nB-8]; print('BEADS swing side %.0f mm, forward %.0f mm, join z %.3f, strands apart %.0f mm'%(1000*np.ptp(tip[:,1]),1000*np.ptp(tip[:,0]),XS[:N,K_,2].mean(),1000*np.linalg.norm(mid_,axis=1).mean()))
# ================= build
amb4=D.materials.new('Tasbih amber'); amb4.use_nodes=True; nt=amb4.node_tree; b=nt.nodes['Principled BSDF']; out=nt.nodes['Material Output']; oi=nt.nodes.new('ShaderNodeObjectInfo'); cr4=nt.nodes.new('ShaderNodeValToRGB'); el=cr4.color_ramp.elements; el[0].color=(.115,.018,.004,1); el[1].color=(.235,.052,.010,1); nt.links.new(oi.outputs['Random'],cr4.inputs[0]); nt.links.new(cr4.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.24
tr4=nt.nodes.new('ShaderNodeBsdfTransparent'); tr4.inputs[0].default_value=(.96,.60,.27,1); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mt=nt.nodes.new('ShaderNodeMath'); mt.operation='MULTIPLY_ADD'; mt.inputs[1].default_value=-.52; mt.inputs[2].default_value=.50; nt.links.new(lw.outputs['Facing'],mt.inputs[0]); mxs=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(mt.outputs[0],mxs.inputs[0]); nt.links.new(b.outputs[0],mxs.inputs[1]); nt.links.new(tr4.outputs[0],mxs.inputs[2]); nt.links.new(mxs.outputs[0],out.inputs[0])
thr=mat('Tasbih thread',(.10,.09,.075),.9); cap=mat('Tasbih cap',(.42,.36,.24),.38,metal=.9); tas=mat('Tasbih tassel',(.010,.052,.032),.95,vary=.4)
bdm=lathe_('bead4',[(-.93,.30),(-.80,.62),(-.45,.90),(0,1.0),(.45,.90),(.80,.62),(.93,.30)],amb4,20); sepm=lathe_('sep4',[(-.75,.35),(-.62,.95),(0,1.22),(.62,.95),(.75,.35)],amb4,20); imm=lathe_('imame4',[(-.0,.0015),(-.001,.0036),(-.004,.0050),(-.010,.0044),(-.016,.0049),(-.0195,.0036),(-.0205,.0016)],amb4,22)
def track(o,P,Dr,sc_=None,L=None):
    o.rotation_mode='QUATERNION'; pq=None
    for f in range(1,N+3):
        q=Vector(Dr[f-1]).to_track_quat('Z','Y'); q=-q if pq and pq.dot(q)<0 else q; pq=q; o.location=P[f-1]; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        if L is not None: o.scale=(1,1,float(L[f-1])); o.keyframe_insert('scale',frame=f)
    lin(o)
    if sc_: o.scale=sc_
SQ=np.array(seq); X_=XS[:N+2]
for q,i in enumerate(seq):
    if i==K_: continue
    a=X_[:,seq[q-1]] if q>0 else None; c=X_[:,seq[q+1]] if q<len(seq)-1 else None; d=(c-a) if a is not None and c is not None else (c-X_[:,i] if a is None else X_[:,i]-a)
    r=float(rad[i]); track(add('tasbih bead',sepm if i in SEP else bdm),X_[:,i],-d,(r*(1+rng4.normal(0,.015)),r*(1+rng4.normal(0,.015)),r*(.98+rng4.normal(0,.03))))
track(add('tasbih imame',imm),X_[:,K_],X_[:,K_]-X_[:,I_])
rod=cyl('thread4',.00045,0,1,thr,8); AL=np.zeros((N+2,3)); AR=np.zeros((N+2,3))
for f in range(N+2): R=np.array(mirq(f/FPS).to_matrix()); AL[f]=np.array(MP)+R@np.array([-(HB[0]+.002),-YA,HB[2]]); AR[f]=np.array(MP)+R@np.array([-(HB[0]+.006),YA,HB[2]])
for A_,i in((AL,0),(AR,nB)): d=X_[:,i]-A_; track(add('tasbih thread',rod),A_,d,L=np.linalg.norm(d,axis=1))
d=X_[:,T1]-X_[:,I_]; track(add('tasbih thread',rod),X_[:,I_],d,L=np.linalg.norm(d,axis=1)); TOP=np.array([-.4205,0,1.2870]); [track(add('tasbih thread',rod),np.repeat(TOP[None]+[0,s_*.0085,0],N+2,0),A_-(TOP+[0,s_*.0085,0]),L=np.linalg.norm(A_-(TOP+[0,s_*.0085,0]),axis=1)) for s_,A_ in((-1,AL),(1,AR))]
# tassel: 60 loose threads, bends as one with two shape keys, never combed
v=[];f=[]; rt=random.Random(6)
for i in range(60):
    a=rt.uniform(0,6.283); r0=.0018*math.sqrt(rt.random()); sp_=rt.uniform(.10,1)**.7*.0085; L=rt.uniform(.036,.049); cu=(rt.gauss(0,.0022),rt.gauss(0,.0022)); b0=len(v)
    for k in range(7):
        s=k/6; c=Vector(((r0+(sp_-r0)*s**1.25)*math.cos(a)+cu[0]*math.sin(s*4+i),(r0+(sp_-r0)*s**1.25)*math.sin(a)+cu[1]*math.cos(s*3.4+i),L*s))
        for q in range(3): v.append(c+Vector((.00042*(1-.4*s)*math.cos(q*2.094),.00042*(1-.4*s)*math.sin(q*2.094),0)))
    for k in range(6):
        for q in range(3): f.append((b0+3*k+q,b0+3*k+(q+1)%3,b0+3*k+3+(q+1)%3,b0+3*k+3+q))
tm4=mesh('tassel4',v,f,tas,True); to=add('tasbih tassel',tm4); to.shape_key_add(name='Basis')
for nm,ax_ in(('bx',0),('by',1)):
    sk_=to.shape_key_add(name=nm)
    for i,p in enumerate(tm4.vertices): c=p.co.copy(); c[ax_]+=.046*(p.co.z/.046)**2; sk_.data[i].co=c
Dt=X_[:,T1]-X_[:,I_]; Dt=.35*Dt/np.linalg.norm(Dt,axis=1)[:,None]+.65*(X_[:,T2]-X_[:,T1])/np.linalg.norm(X_[:,T2]-X_[:,T1],axis=1)[:,None]; track(to,X_[:,T1],Dt); kb4=tm4.shape_keys.key_blocks
for nm in('bx','by'): kb4[nm].slider_min=-1.5; kb4[nm].slider_max=1.5
for fr in range(1,N+3):
    q=Vector(Dt[fr-1]).to_track_quat('Z','Y'); l_=q.inverted()@Vector(X_[fr-1,T3]-X_[fr-1,T1]); z=max(.02,l_.z)
    for nm,k in(('bx',l_.x/z),('by',l_.y/z)): kb4[nm].value=max(-1.2,min(1.2,k)); kb4[nm].keyframe_insert('value',frame=fr)
lin(tm4.shape_keys); track(add('tasbih cap',lathe_('cap4',[(-.0045,.0012),(-.0035,.0030),(.0,.0036),(.004,.0032),(.0062,.0030)],cap,18)),X_[:,T1],Dt)
