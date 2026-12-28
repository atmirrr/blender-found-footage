# f4_tunnel.py: sooty Kandovan tunnel, haze, two rows of old sodium lamps (some already dead). They go out one by one from the far end towards us, then over us, then nothing
YC=-1.72; HW=4.95; prof_=[(YC+HW,0),(YC+HW,.55),(YC+HW,1.1),(YC+HW,1.7),(YC+HW,2.3),(YC+HW,2.8)]+[(YC+HW*math.cos(math.radians(a)),2.8+3.7*math.sin(math.radians(a))) for a in range(8,174,8)]+[(YC-HW,2.8),(YC-HW,2.3),(YC-HW,1.7),(YC-HW,1.1),(YC-HW,.55),(YC-HW,0)]
# hewn rock, like the old tunnel: rough walls that catch the lamps from the side, a ceiling that stays black
shot=mat('Tunnel rock',(.135,.118,.095),.9,bump=(5.5,.9,.10),vary=.35); K=len(prof_); TE1=SE+12; ss=[sp-.2+.42*i for i in range(int((TE1-sp+.2)/.42)+2)]; v=[];f=[]
for s in ss:
    g_=smooth((s-sp)/2.5)
    for j,(y,z) in enumerate(prof_):
        q=Vector((s*.42,y*.55,z*.55)); d=(.62*abs(noise.fractal(q,1,2,4))-.12+.17*noise.noise(Vector((s*1.7,y*1.6,z*1.6))))*g_*min(1,.35+z*.6); a=math.atan2(z-2.2,y-YC); v.append(W(s,y-d*math.cos(a),max(0,z-d*math.sin(a)*(z>.1))))
for i in range(len(ss)-1):
    for j in range(K-1): a=i*K+j; f.append((a,a+1,a+K+1,a+K))
TUN=[add('tunnel',mesh('tunnel',v,f,shot,True),env)]
for side in(1,-1):
    y0=YC+side*(HW-.62); s=sp; k=0
    while s<TE1: TUN.append(add('kerb',boxm('kerb',(-1.0,-.31,0),(1.0,.31,.30),(ylw,blkm)[k%2]),env,PL(s+1,y0+side*.31))); s+=2.0; k+=1
    for z in(3.05,3.22):
        n=int((TE1-sp)/2); vv=[]; ff=[]
        for i in range(n+1): s=sp+2*i; y=YC+side*(HW-.10-.03*(z>3.1)); q=.05*abs(math.sin(i*1.57)); vv+=[W(s,y,z-q),W(s,y,z-q+.05)]
        for i in range(n): ff.append((2*i,2*i+1,2*i+3,2*i+2))
        TUN.append(add('cable',mesh('cable',vv,ff,blkm),env))
sod=mat('Sodium glass',(1,.44,.09),emit=70); deadg=mat('Dead glass',(.03,.022,.014),.3); LS=[]; s=sp+3.0
while s<SE-1: LS.append(s); s+=7.6
# the wave: lamp by lamp, from the far end to us, faster and faster
rl_=random.Random(21); DEAD={(i,k) for i in range(len(LS)) for k in(0,1) if rl_.random()<.09 and i>1}
LAM=[(s+(1.9 if k else 0),i,k) for i,s in enumerate(LS) for k in(0,1) if (i,k) not in DEAD]; smeet=sn(T_OUT1)+2.5
far=sorted([q for q in LAM if q[0]>smeet],reverse=True); vis=[q for q in far if q[0]<sn(T_OUT0)+88]; nv=len(vis); gaps=[.875**i for i in range(nv)]; tot=sum(gaps); TOFF={(q[1],q[2]):T_OUT0 for q in far}; t_=T_OUT0
for q,g in zip(vis,gaps): t_+=g*(T_OUT1-T_OUT0)/tot; TOFF[(q[1],q[2])]=t_
for n_,q in enumerate(sorted([q for q in LAM if q[0]<=smeet],reverse=True)): TOFF[(q[1],q[2])]=T_OUT1+.09*(n_+1)
OFFS=[T_OUT0]+[TOFF[(q[1],q[2])] for q in vis]; OPOS=[sn(T_OUT0)+95]+[q[0] for q in vis]; print('LAMPS',len(LAM),'visible',nv,'OUT',[round(q,2) for q in OFFS])
open(HERE+'/f4_lamps.txt','w').write(repr(dict(off=OFFS,pos=OPOS)))
def onoff(o,key,ener=None):
    a=TOFF[key]; ev=[(0,1),(a-.17,0),(a-.10,1),(a,0),(END+3,0)]
    for t,k in ev:
        if ener: o.data.energy=ener*k; o.data.keyframe_insert('energy',frame=round(F(t)))
        else: o.hide_render=not k; o.keyframe_insert('hide_render',frame=round(F(t)))
    if ener: lin(o.data,'CONSTANT')
SODW=430; LY=(YC+1.25,YC-2.05); LZ=4.75; shade_=lathe_('shade',[(.16,.03),(.13,.07),(.05,.15),(.0,.21)],iron,20); bulb_=lathe_('bulb',[(.0,.15),(-.05,.12),(-.075,.05),(-.08,.004)],sod,18); bulbd=lathe_('bulbd',[(.0,.15),(-.05,.12),(-.075,.05),(-.08,.004)],deadg,18)
near=lambda s: next((q/FPS for q in range(0,int(END*FPS)) if sn(q/FPS)>s-105),0)
for i,s in enumerate(LS):
    for k_,sd in enumerate((-1,1)):
        M=PL(s+(1.9 if k_ else 0),LY[k_],LZ+.10*nz_(i*3.1,k_+5,1)); TUN.append(add('shade',shade_,env,M)); TUN.append(add('rod',boxm('rod',(-.01,-.01,.15),(.01,.01,1.35),iron),env,M))
        if (i,k_) in DEAD: TUN.append(add('lamp dead',bulbd,env,M)); continue
        g_=add('lamp lit',bulb_,env,M); onoff(g_,(i,k_)); l=spot('sodium',(0,0,0),(0,0,-1),(1,.43,.085),SODW,158,env,.13,.55); l.matrix_basis=M@Matrix.Translation((0,0,-.10)); onoff(l,(i,k_),SODW)
        a_=max(2,round(F(max(0,near(s)))))
        for f_,h_ in((1,True),(a_,False),(N+3,False)): l.hide_render=h_; l.keyframe_insert('hide_render',frame=f_)
# portal: dark stone, a dim sign, green arrow and red cross
stone=mat('Portal stone',(.10,.092,.08),.9,bump=(3,.8,.05),vary=.4); ZT=8.6; YR,YL=YC+8.4,YC-8.4; PM=PL(sp,0); inn=list(prof_)
def outer(y,z):
    if z<=2.7: return (YR if y>YC else YL,z)
    a=math.atan2(z-2.6,y-YC); c,s_=math.cos(a),math.sin(a); k=min((8.4/abs(c)) if abs(c)>1e-6 else 1e9,((ZT-2.6)/s_) if s_>1e-6 else 1e9); return (YC+c*k,2.6+s_*k)
out=[outer(y,z) for y,z in inn]; v=[(0,y,z) for y,z in inn]+[(0,y,z) for y,z in out]+[(-.9,y,z) for y,z in inn]; f=[]; n=len(inn)
for j in range(n-1): f+=[(j,j+n,j+n+1,j+1),(j,j+1,j+2*n+1,j+2*n)]
POR=[add('portal',mesh('portal',v,f,stone),env,PM)]
rim_=mat('Rim white',(.20,.195,.18),.8,vary=.4); v=[];f=[]
for j,(y,z) in enumerate(inn): a=math.atan2(max(0,z-2.6),y-YC); v+=[(.05,y,z),(.05,y+.30*math.cos(a),z+.30*math.sin(a)*(z>2.6)),(-.3,y,z)]
for j in range(n-1): f+=[(3*j,3*j+1,3*j+4,3*j+3),(3*j,3*j+3,3*j+5,3*j+2)]
POR.append(add('arch rim',mesh('arch rim',v,f,rim_),env,PM))
sg=tex('Tunnel sign','sign_tunnel.png',.16,.5,.5); POR.append(add('tunnel sign',quadx('ts',YC-1.7,YC+1.7,6.6,7.56,sg,.09),env,PM)); g1=tex('Lane go','lane_go.png',9,.5,0); g2=tex('Lane x','lane_x.png',9,.5,0)
for y,m in((.12,g1),(-3.56,g2)): POR.append(add('lane light',quadx('ln',y-.27,y+.27,4.70,5.24,m,-.01),env,PM))
only(POR,T_PORT-9,T_PORT+.9)
s2=min(LS,key=lambda q:abs(q-sp-58)); M2=PL(s2-1.2,0)      # a second pair of lane signals inside; they die with their lamp
for y,m in((.12,g1),(-3.56,g2)): o=add('lane light 2',quadx('ln',y-.27,y+.27,4.55,5.09,m,-.01),env,M2); onoff(o,next(k for k in((LS.index(s2),0),(LS.index(s2),1)) if k in TOFF))
for o in TUN: o.hide_render=False
only(TUN,T_PORT-9,END+3)
