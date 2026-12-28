# bd_wire.py: Blender -b rough4.blend -P bd_wire.py -- out.blend : the breakdown reel's first layer. Every surface dark, every triangle edge a thin line, fading with distance
import bpy,sys
A=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; D=bpy.data; PX=float(A[1]) if len(A)>1 else 1.0
m=D.materials.new('BD wire'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
out=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); wf=N.new('ShaderNodeWireframe'); wf.use_pixel_size=True; wf.inputs[0].default_value=PX; cd=N.new('ShaderNodeCameraData'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35
def M(op,a,b=None,c=None):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b,c)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: L.new(q,n.inputs[i])
    return n.outputs[0]
fade=M('EXPONENT',M('MULTIPLY',cd.outputs['View Distance'],-.022)); near=M('MINIMUM',M('ADD',M('MULTIPLY',cd.outputs['View Distance'],.30),.16),1.0)   # the cabin is dense and close: thinner there
line=M('MULTIPLY',M('MULTIPLY',wf.outputs[0],fade),near); face=M('ADD',.010,M('MULTIPLY',lw.outputs['Facing'],M('MULTIPLY',.030,fade)))
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.55,.62,.62,1); mx.inputs[7].default_value=(.86,.83,.74,1); L.new(wf.outputs[0],mx.inputs[0]); L.new(mx.outputs[2],em.inputs[0]); L.new(M('ADD',face,line),em.inputs[1]); L.new(em.outputs[0],out.inputs[0])
S.view_layers[0].material_override=m
# dense meshes would fill in solid white: fewer triangles for the drawing only
def thin(o,r):
    if o.type!='MESH' or len(o.data.polygons)<400: return 0
    k=o.modifiers.new('bd','DECIMATE'); k.ratio=r; return len(o.data.polygons)
seen=set()
for o in D.objects:
    if o.type!='MESH' or o.data.name in seen: continue
    n=o.name
    if n.startswith('B '): thin(o,.035 if len(o.data.polygons)>20000 else .12)
    elif n.startswith('FLAT twin'): thin(o,.055)
    elif n.startswith('FLAT static'): thin(o,.14)
    elif n.startswith('FLAT Peykan'): thin(o,.30)
    elif n.startswith('P '): thin(o,.05)
    elif n.startswith('Driver'): thin(o,.06)
S.animation_data_clear(); S.render.engine='CYCLES'; c=S.cycles; c.max_bounces=0; c.samples=12; c.use_denoising=False; S.render.use_compositing=False; S.render.use_motion_blur=False; S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0; S.render.film_transparent=False
if len(A)>2 and A[2]=='apply':      # bake the thinned meshes, or every frame thins them again
    dg=bpy.context.evaluated_depsgraph_get(); done={}
    for o in D.objects:
        if o.type=='MESH' and 'bd' in o.modifiers:
            me=D.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); old=o.data; o.modifiers.remove(o.modifiers['bd']); done[old.name]=me; o.data=me
    for o in D.objects:
        if o.type=='MESH' and o.data.name in done: o.data=done[o.data.name]
w=S.world; w.use_nodes=True; b=w.node_tree.nodes.get('Background')
w.node_tree.animation_data_clear()
if b: b.inputs[0].default_value=(.0,.0,.0,1); b.inputs[1].default_value=0
bpy.ops.wm.save_as_mainfile(filepath=A[0],compress=True); print('WIRE saved')
