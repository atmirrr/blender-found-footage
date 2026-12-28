# flatten.py: Blender -b --factory-startup -P flatten.py -- in.blend out.blend [rough] [twin-prefix=Anchor empty name]
# Joins every mesh/curve that moves with the same empty into one mesh (the Peykan film: 1631 objects -> 103, same picture). "rough" makes the Workbench version for the rough cut.
# twin-prefix: collection instancers whose name starts with the prefix are replaced by one linked copy of that anchor's joined mesh.
import bpy,sys,time
from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]; rough='rough' in A[2:]; twins=[a.split('=',1) for a in A[2:] if '=' in a]; t0=time.time(); I=Matrix()
bpy.ops.wm.open_mainfile(filepath=A[0]); D=bpy.data; S=bpy.context.scene; S.frame_set((S.frame_start+S.frame_end)//2); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
curves=lambda o:[fc for L in o.animation_data.action.layers for s in L.strips for cb in s.channelbags for fc in cb.fcurves] if o.animation_data and o.animation_data.action else []
vis=lambda o:tuple((int(k.co.x),int(k.co.y)) for fc in curves(o) if fc.data_path=='hide_render' for k in fc.keyframe_points)
inst={o.instance_collection for o in D.objects if o.instance_type=='COLLECTION' and o.instance_collection and not any(o.name.startswith(p) for p,_ in twins)}
kept={x for c in inst for x in c.all_objects}; G={}; before=sum(o.type in('MESH','CURVE') for o in D.objects)
for o in list(D.objects):
    if o.type not in('MESH','CURVE') or o in kept or not o.users_collection or any(fc.data_path!='hide_render' for fc in curves(o)): continue
    if any(m and m.node_tree and any(n.type.startswith('VOLUME') or n.type=='PRINCIPLED_VOLUME' for n in m.node_tree.nodes) for m in getattr(o.data,'materials',[])): continue
    p=o.parent; ok=True
    while p and p.type!='EMPTY': ok&=not [fc for fc in curves(p) if fc.data_path!='hide_render']; p=p.parent
    if not ok or (o.hide_render and not vis(o)): continue
    G.setdefault((p.name if p else '',vis(o)),[]).append(o)
made={}
for (anchor,vk),objs in G.items():
    par=D.objects[anchor] if anchor else None; inv=(par.evaluated_get(dg).matrix_world if par else I).inverted(); P=[]
    for o in objs:
        ev=o.evaluated_get(dg); me=D.meshes.new_from_object(ev,depsgraph=dg)
        if not me or not len(me.polygons): continue
        me.transform(inv@ev.matrix_world)
        if me.uv_layers: me.uv_layers[0].name='UVMap'
        q=D.objects.new('j',me); S.collection.objects.link(q); P.append(q)
    if not P: continue
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in P]; bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join(); r=bpy.context.view_layer.objects.active; r.name='FLAT '+(anchor or 'static'); r.parent=par; r.matrix_parent_inverse=I.copy(); r.matrix_basis=I.copy()
    for f,h in vk: r.hide_render=bool(h); r.keyframe_insert('hide_render',frame=f)
    made.setdefault(anchor,r)
for pre,anchor in twins:
    T=[o for o in D.objects if o.instance_type=='COLLECTION' and o.name.startswith(pre)]
    if T and anchor in made:
        t=D.objects.new('FLAT '+pre,made[anchor].data); S.collection.objects.link(t); t.parent=T[0].parent; t.matrix_parent_inverse=I.copy(); t.matrix_basis=T[0].matrix_basis.copy()
        for f,h in vis(T[0]): t.hide_render=bool(h); t.keyframe_insert('hide_render',frame=f)
        [D.objects.remove(o,do_unlink=True) for o in T]
for objs in G.values(): [D.objects.remove(o,do_unlink=True) for o in objs]
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
if rough:
    for o in D.objects:
        if o.type=='MESH' and any(m and m.node_tree and any(n.type.startswith('VOLUME') for n in m.node_tree.nodes) for m in o.data.materials): o.hide_render=True
    for o in D.objects:      # see-through glass: drop faces whose material is mostly transparent
        if o.type=='MESH':
            bad={i for i,m in enumerate(o.data.materials) if m and m.node_tree and any(n.type=='BSDF_TRANSPARENT' for n in m.node_tree.nodes)}
            if bad:
                import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in bad],context='FACES'); bm.to_mesh(o.data); bm.free()
    S.render.engine='BLENDER_WORKBENCH'; h=S.display.shading; h.light='STUDIO'; h.color_type='MATERIAL'; S.render.use_motion_blur=False; S.view_settings.view_transform='Standard'; 
    for fc in curves(S):
        if 'exposure' in fc.data_path:
            for k in fc.keyframe_points: k.co.y=k.handle_left.y=k.handle_right.y=0
    S.view_settings.exposure=0
    for m in D.materials:
        b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
        if b: m.diffuse_color=b.inputs['Base Color'].default_value
S.render.use_persistent_data=True      # faster from picture to picture. Only for rendering in one go: after a jump, lamps that are already off can stay lit
S.frame_set(S.frame_start); bpy.ops.wm.save_as_mainfile(filepath=A[1],compress=True); print('FLAT',before,'->',sum(o.type in('MESH','CURVE') for o in D.objects),'meshes in %.0f s'%(time.time()-t0))
