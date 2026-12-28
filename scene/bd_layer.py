# bd_layer.py: Blender -b film4_flat.blend -P bd_layer.py -- out.blend mat|night|fog|raw : one layer of the breakdown reel, same camera and same frames as the film
#   mat   real materials under a plain white sky | night: only the lamps, clear air | fog: lamps in fog, clean glass, no lens | raw: everything Blender does (dirty glass, glow, rays)
import bpy,sys
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; K=A[1]; S=bpy.context.scene; D=bpy.data
isfog=lambda o:o.type=='MESH' and any(m and m.node_tree and any(n.type=='VOLUME_SCATTER' for n in m.node_tree.nodes) for m in o.data.materials)
def cleanglass():
    for m in D.materials:
        if m.name.startswith('12 ') and m.node_tree: m.node_tree.animation_data_clear(); [setattr(n.inputs[4],'default_value',0) for n in m.node_tree.nodes if n.type=='MAP_RANGE']
def fixedexp(e):
    S.animation_data_clear(); S.view_settings.exposure=e
c=S.cycles; c.samples=24; c.use_denoising=True; c.denoising_use_gpu=True; c.volume_bounces=1; c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; S.render.use_persistent_data=True
if K in('mat','night'): [D.objects.remove(o,do_unlink=True) for o in list(D.objects) if isfog(o)]
if K!='raw': cleanglass(); S.render.use_compositing=False
if K=='mat':
    for o in list(D.objects):
        if o.type=='LIGHT': D.objects.remove(o,do_unlink=True)
    w=S.world.node_tree; w.animation_data_clear(); b=w.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=.95; fixedexp(.15); S.render.use_motion_blur=False; c.diffuse_bounces=2
    l=D.lights.new('k','AREA'); l.energy=9; l.size=.5; o=D.objects.new('k',l); S.collection.objects.link(o); o.location=(.1,.1,1.28); o.rotation_euler=(Vector((-.6,.1,.82))-Vector(o.location)).to_track_quat('-Z','Y').to_euler(); o.visible_glossy=False; o.visible_camera=False
if K=='night': fixedexp(float(A[2]) if len(A)>2 else 1.6)
bpy.ops.wm.save_as_mainfile(filepath=A[0],compress=True); print('LAYER',K,'saved')
