# bake_people.py: the driver and the back-seat passengers of the earlier cabin scene as still meshes -> people.blend (collection PEOPLE, car coordinates)
import bpy,os
from mathutils import Matrix,Vector
HERE=os.getcwd(); bpy.ops.wm.open_mainfile(filepath=HERE+'/a7.blend'); D=bpy.data; S=bpy.context.scene; S.frame_set(1)
names=('Driver','Left','Middle','Right')
src=[o for o in D.objects if o.name.split(' ')[0] in names and o.type in('MESH','CURVES') and 'fare' not in o.name]
for o in src:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=m.render_levels=1
        if m.type=='MULTIRES': m.levels=m.render_levels=1
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
C=D.collections.new('PEOPLE'); S.collection.children.link(C); made=[]
def put(o,extra=Matrix(),tag=''):
    M=extra@o.evaluated_get(dg).matrix_world
    if o.type=='MESH':
        me=D.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); n=D.objects.new('P '+o.name+tag,me); me.transform(M); n.matrix_basis=Matrix()
    else: n=o.copy(); n.parent=None; n.name='P '+o.name+tag; n.matrix_parent_inverse=Matrix(); n.matrix_basis=M
    C.objects.link(n); made.append(n); return n
for o in src: put(o)
# the front passenger, holding up a phone: the back-left man moved to the front right seat
for o in src:
    if o.name.startswith('Left'): put(o,Matrix.Translation((-.70,.79,-.012)),' front')
print('PEOPLE',len(made),sum(len(o.data.vertices) for o in made if o.type=='MESH'))
for o in list(D.objects):
    if o not in made: D.objects.remove(o,do_unlink=True)
for c in list(D.collections):
    if c is not C: D.collections.remove(c)
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/people.blend',compress=True); print('SAVED')
