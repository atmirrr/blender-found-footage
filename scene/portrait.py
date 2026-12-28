# portrait.py: studio portrait of the driver (same model as the film) for the photo on the hejleh -> portrait.blend
import re,os
src=open('scene.py').read()
a=src.index("import bpy"); b=src.index("# ---- clear studio"); c=src.index("col=D.collections.new('FILM')"); d=src.index("# ---- glass"); e=src.index("HAIR=mat('Hair'"); f=src.index("sk=lambda n,c")
head=src[a:b].replace("bpy.ops.wm.open_mainfile(filepath=HERE+'/../car/Peykan.blend')","bpy.ops.wm.read_factory_settings(use_empty=True)")
body=src[c:d]+src[e:f]
# facial hair must lie on top of the skin: point it down and OUT of the face, and fan it sideways
body=body.replace("d=Nn*(1-down)+np.array([0,.25,-.9])*down","d=Nn*(1-down)+(np.array([0,.25,-.9]) if nm=='hair' else np.stack([np.sign(P[:,0])*np.minimum(1,np.abs(P[:,0])/.02)*.55,np.full(n,-.22),np.full(n,-.8)],1))*down")
body=body.replace("P+d*ln+np.array([0,.2,-.6])*ln*.3","P+d*ln+(np.array([0,.2,-.6]) if nm=='hair' else np.array([0,-.02,-.35]))*ln*.3")
body=body.replace("cloth('jacket',ktop,","_v=lambda i:(vs[i].co.y<-.0 and vs[i].co.z>1.20 and abs(vs[i].co.x)<.004+(vs[i].co.z-1.20)*.33)\n    cloth('jacket',lambda i:ktop(i) and not _v(i),")
body=body.replace("0.36<vs","0.36<vs").replace("1.36<vs[i].co.z<1.49 and abs(vs[i].co.x)<.09,.010,","1.12<vs[i].co.z<1.49 and abs(vs[i].co.x)<.11,.012,")
i=body.index("cloth('collar'"); j=body.index("cloth('shirt'"); body=body[:i]+body[j:]
body=body.replace("'chest','clav.L','clav.R') and 1.12","'chest','spine','clav.L','clav.R') and 1.12")
exec(head+body)
for m in list(D.materials): pass
sk=mat('skin p',(.40,.245,.165),.48,sss=.12,bump=(700,.25,.0008),vary=.16)
suit=mat('suit',(.022,.023,.028),.9,bump=(900,.3,.001),vary=.15)
rig=person('Driver',(0,0,0),0,1,sk,suit,neck=False,grey=False,stache=True,beard=True,blen=.0022,fold=.006)
bd=D.objects['Driver body']
for m in bd.modifiers:
    if m.type=='MULTIRES': m.levels=m.render_levels=min(3,m.total_levels)
bw=D.objects['Driver brows']; bw.data.materials.clear(); bw.data.materials.append(HAIR); ra=bw.data.attributes['radius']; v=np.empty(len(ra.data),np.float32); ra.data.foreach_get('value',v); ra.data.foreach_set('value',v*2.4)
# shirt collar points and a button line
wh=mat('collar white',(.62,.61,.58),.8)
# greying: a second, sparse layer of grey strands over the dark ones
G=mat('grey strands',(.42,.41,.39),.45)
for n in ('Driver hair','Driver moustache'):
    o=D.objects.get(n)
    if not o: continue
    h=o.data; cnt=len(h.curves); g=o.copy(); g.data=h.copy(); g.name=n+' grey'; col.objects.link(g); g.data.materials.clear(); g.data.materials.append(G)
    keep=.17 if 'hair' in n else .22
    ra=g.data.attributes['radius']; v=np.empty(cnt*3,np.float32); ra.data.foreach_get('value',v); mk=np.repeat(np.random.rand(cnt)<keep,3); v[~mk]=0; ra.data.foreach_set('value',v*1.05)
aim(rig,'uarm.L',(0,-.25,-1)); aim(rig,'uarm.R',(0,.25,-1)); upd()
rig.pose.bones['head'].rotation_mode='XYZ'; rig.pose.bones['head'].rotation_euler=(math.radians(3),math.radians(-7),math.radians(-2)); upd()
hb=rig.matrix_world@rig.pose.bones['head'].head; ht=rig.matrix_world@rig.pose.bones['head'].tail; print('HEAD',hb,ht)
ctr=(hb+ht)/2
bgm=mat('backdrop',(.33,.35,.37),.95,vary=.15); me=D.meshes.new('bg'); me.from_pydata([(ctr.x+.9,-3,-2),(ctr.x+.9,3,-2),(ctr.x+.9,3,3),(ctr.x+.9,-3,3)],[],[(0,1,2,3)]); me.materials.append(bgm); add('bg',me)
def area(n,loc,e,sz,colr=(1,1,1)):
    l=D.lights.new(n,'AREA'); l.energy=e; l.size=sz; l.color=colr; o=add(n,l,loc); o.rotation_euler=(ctr-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('key',(ctr.x-1.1,ctr.y-.75,ctr.z+.75),22,.5); area('fill',(ctr.x-1.3,ctr.y+.9,ctr.z+.1),5,.9); area('rim',(ctr.x+.6,ctr.y+.7,ctr.z+.8),14,.3); area('bgl',(ctr.x+.2,ctr.y,ctr.z-.7),6,.4)
cd=D.cameras.new('p'); cd.lens=128; cam=add('p',cd,(ctr.x-1.55,ctr.y-.03,ctr.z-.02)); tgt=Vector((ctr.x,ctr.y,ctr.z-.045)); cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); S.camera=cam
w=D.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.02
S.render.engine='CYCLES'; S.cycles.samples=160; S.cycles.use_denoising=True; S.cycles.device='GPU'; S.render.resolution_x=600; S.render.resolution_y=760; S.view_settings.view_transform='AgX'; S.view_settings.look='None'; S.view_settings.exposure=.3
S.frame_start=S.frame_end=1; bpy.ops.wm.save_as_mainfile(filepath=HERE+'/portrait.blend',compress=True); print('SAVED')
