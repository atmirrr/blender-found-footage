# f3_north.py: fog side. Signs, the man with the white bag, our own taxi in the rock, the shrine with the driver's photo, a car that lights up the empty seat
sign('north','sign_north.png',at(T_SIGN2),3.72,1.55,2.8,1.68,T_SIGN2,peak=.7); sign('hezar','sign_hezar.png',at(64.6),3.35,1.5,1.9,.67,64.6,peak=.8)
old_=lambda t: 7.5 if t<4.6 else 7.5-(7.5-1.1)*min(1,(t-4.6)/3.6)**.8
FX0=sum(old_(f/FPS) for f in range(1,151))/FPS+6.9      # where he stood in the first test
exec(piece('# ================= the man with the white bag','camW=[]'))
men=stand(MB,MH,NP,face,PL(sman,2.16,0,-3),T_MAN-1.0,T_MAN+1.6,'man',.9); only(men,T_MAN-9,T_MAN+2)
exec(piece("root=D.objects['Peykan | Move car']; axis=",'# ================= the crashed twin').replace('SW=[3.2,6.6,13.8,17.5,21.1,28.4,32.0,35.3,43.0,46.7,50.4]','SW=[53.4,56.9,60.0,64.2,67.6,71.6,74.0,78.9,86.0]').replace('range(1,N2+2)','range(1,N+3)'))
# ================= the wreck
T_=piece("CC=add('CRASHED TAXI'","es=amb.node_tree"); T_=T_.replace("with D.libraries.load(HERE+'/people.blend') as (a,b): b.collections=['PEOPLE']\n",'').replace('b.collections[0]','PEO'); exec(T_)
es=amb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; f0=int(F(T_CR-10)); f1=int(F(T_CR+7))
for f in range(f0,f1+1):
    k=(f-f0)%11; e=[.55,1,1,1,.95,.35,.10,.02,0,0,0][k]; es.default_value=.03+26*e; es.keyframe_insert('default_value',frame=f)
    for o,p in hz: o.data.energy=p*e; o.data.keyframe_insert('energy',frame=f)
for o,p in hz: lin(o.data)
lin(amb.node_tree); exec(piece('# their front passenger is filming too','# ================= hejleh, after'))
only(fam(CC)+[o for o in D.objects if o.name.startswith(('bag on road','tangerine'))],T_CR-9,T_CR+3.4)
# ================= the shrine at the edge of the last bend
HJ=W(sh,2.35); toC=(npos[int(F(T_SH-2.2))-1]@Vector((-.3,.35,0))-HJ); hjA=math.atan2(toC.y,toC.x); HM=Matrix.Translation(HJ)@Matrix.Rotation(hjA,4,'Z'); HC=HM.translation.copy(); HC.z=1.45
SHIFT=0; JO=-36.4+13.0; N2=N; H_=piece("HE=add('HEJLEH'",'EX=[').replace('range(int(F(41.7))-SHIFT,N2+2)','range(int(F(T_SH-9)),int(F(T_SH+4)))').replace('for f in range(1,N2+2): S.view','for f in []: S.view'); exec(H_)
exec(piece('# a second print of the photo on the side','rf=refl.node_tree')); only(fam(HE),T_SH-9,T_SH+3.2)
rf=refl.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; keyval(rf,[(0,1.2),(T_OFF+.5,1.2),(T_OFF+.95,0),(END,0)])
oncoming(82.35,8.5,1500,5.5,-3.5); oncoming(83.75,8.5,1300,5.5,-3.4)
