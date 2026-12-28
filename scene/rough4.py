# rough4.py: Blender -b --factory-startup -P rough4.py -- in_flat.blend out.blend : the grey cut. Clay shapes, lamps as plain white, things sink into the fog where our own headlamps stop
import bpy,bmesh,sys,math,os
import numpy as np
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D=bpy.data; S=bpy.context.scene; FPS=15; F=lambda t:1+t*FPS
src=open(os.getcwd()+'/film4.py').read(); ns={}
for l in src.split('\n'):
    if l.startswith(('T_MAN,','ONC=')): exec(l,ns)
T_DIE,T_OUT0,T_OUT1,T_PORT,T_TX,T_SH=[ns[k] for k in('T_DIE','T_OUT0','T_OUT1','T_PORT','T_TX','T_SH')]; ONC=ns['ONC']; L4=eval(open(os.getcwd()+'/f4_lamps.txt').read())
curves=lambda o:[fc for L in o.animation_data.action.layers for s in L.strips for cb in s.channelbags for fc in cb.fcurves] if o.animation_data and o.animation_data.action else []
env=D.objects['ROAD (moves)']
def outside(o):
    while o: 
        if o==env: return True
        o=o.parent
    return False
for o in list(D.objects):
    if o.type=='MESH' and any(m and m.node_tree and any(n.type.startswith('VOLUME') or n.type=='VOLUME_SCATTER' for n in m.node_tree.nodes) for m in o.data.materials): D.objects.remove(o,do_unlink=True)
for o in D.objects:
    if o.type=='MESH':
        bad={i for i,m in enumerate(o.data.materials) if m and not m.name.startswith('Tasbih') and m.node_tree and any(n.type=='BSDF_TRANSPARENT' for n in m.node_tree.nodes)}
        if bad: bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in bad],context='FACES'); bm.to_mesh(o.data); bm.free()
for o in D.objects:      # the pulled-over taxi is a linked copy of our car: give it its own greys
    if o.type=='MESH' and o.name.startswith('FLAT twin'): o.data=o.data.copy()
def grey(m,dark):
    b=m.node_tree.nodes.get('Principled BSDF') if m and m.node_tree else None
    if not b: m.diffuse_color=(.08*dark,)*3+(1,); return
    c=b.inputs['Base Color'].default_value; lum=.2126*c[0]+.7152*c[1]+.0722*c[2]; g=(.05+.34*min(1,lum)**.6)*dark; es=b.inputs['Emission Strength']; e=es.default_value
    fc=[f for f in curves(m.node_tree) if f.data_path==es.path_from_id('default_value')]; k=lambda v:1e3 if v>3.2 else g+min(.45,v*(.9 if isinstance(m,object) and m.name.startswith('S ') else .12))
    if fc:
        a,z=[int(q) for q in fc[0].range()]
        for f in range(max(1,a),min(S.frame_end,z)+1): v=k(fc[0].evaluate(f)); m.diffuse_color=(v,v,v,1); m.keyframe_insert('diffuse_color',frame=f)
    else: v=k(e); m.diffuse_color=(v,v,v,1)
done={}
for o in D.objects:
    if o.type not in('MESH','CURVE','CURVES'): continue
    ou=outside(o)
    for i,m in enumerate(o.data.materials):
        if not m: continue
        key=(m.name,ou)
        if key not in done:
            q=m if not any(k[0]==m.name for k in done) else m.copy(); lit='dial' in m.name.lower() or 'Pointer' in m.name; grey(q,1 if ou else 2.2 if lit else .045 if m.name.startswith(('17 ','13 ')) else .16); done[key]=q
        o.data.materials[i]=done[key]
for m in D.materials: # pictures: signs, photo, dial
    if m.node_tree:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE': m.node_tree.nodes.active=n
for o in D.objects:
    if o.type=='MESH' and o.data.uv_layers: u=o.data.uv_layers.get('UVMap') or o.data.uv_layers[0]; o.data.uv_layers.active=u; u.active_render=True
S.render.engine='BLENDER_WORKBENCH'; h=S.display.shading; h.light='STUDIO'; h.color_type='TEXTURE'; h.show_cavity=True; h.cavity_type='WORLD'; h.cavity_ridge_factor=.6; h.cavity_valley_factor=.9; h.show_shadows=False; h.show_specular_highlight=False; S.display.render_aa='8'
S.render.use_motion_blur=False; S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.animation_data_clear(); S.view_settings.exposure=0; S.render.resolution_x=960; S.render.resolution_y=720; S.render.resolution_percentage=100
S.world.color=(0,0,0); vl=S.view_layers[0]; vl.use_pass_z=True
T=D.node_groups.new('Rough','CompositorNodeTree'); T.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); N=T.nodes; K=T.links; rl=N.new('CompositorNodeRLayers'); out=N.new('NodeGroupOutput'); bw=N.new('CompositorNodeRGBToBW'); K.new(rl.outputs['Image'],bw.inputs[0]); Z=rl.outputs['Depth']; V=bw.outputs[0]
def m(op,a,b=None,c=None):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b,c)):
        if q is None: continue
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: K.new(q,n.inputs[i])
    return n.outputs[0]
def val(keys):
    n=N.new('ShaderNodeValue'); s=n.outputs[0]
    for t,v in keys: s.default_value=v; s.keyframe_insert('default_value',frame=F(t))
    for f in curves(T):
        if f.data_path==s.path_from_id('default_value'):
            for p in f.keyframe_points: p.interpolation='LINEAR'
    return s
nL=len(L4['off']); steps=[]
for i,t in enumerate(L4['off']): u=(i+1)/nL; steps+=[(t-.02,1-.70*(i/nL)),(t+.02,1-.70*u)]
Lg=val([(0,1),(T_PORT-1.5,1),(T_PORT+.8,1)]+steps+[(T_DIE-.02,.32),(T_DIE+.09,.10),(T_DIE+.17,.27),(T_DIE+.30,.05),(T_DIE+.38,.16),(T_DIE+.52,0),(T_DIE+4,0)])
Kf=val([(0,.050),(T_PORT-2,.050),(T_PORT+.8,.018),(T_OUT0,.018),(T_OUT1,.05),(T_DIE,.06),(T_DIE+4,.06)])
g=[(0,.020)]
for t in np.arange(.2,T_PORT-1,.1): g.append((float(t),.020+sum((.15 if k=='truck' else .10)*(max(0,1-(tp-t)/2.0)**2 if t<tp else max(0,1-(t-tp)/.35)) for tp,k in ONC if tp-2.0<t<tp+.35)))
Fg=val(g+[(T_PORT+.8,.055),(T_OUT0,.055)]+[(t+.02,(.048*(1-(i+1)/nL)+.007)) for i,t in enumerate(L4['off'])]+[(T_DIE,.010),(T_DIE+.5,0),(T_DIE+4,0)])
fade=m('EXPONENT',m('MULTIPLY',m('MULTIPLY',Z,Kf),-1.0)); mk=N.new('ShaderNodeMapRange'); mk.inputs[1].default_value=.90; mk.inputs[2].default_value=.985; K.new(V,mk.inputs[0]); mk=mk.outputs[0]; base=m('ADD',m('MULTIPLY',m('MULTIPLY',m('MULTIPLY',m('MINIMUM',V,1.0),m('SUBTRACT',1.0,mk)),Lg),fade),m('MULTIPLY',m('SUBTRACT',1.0,fade),Fg)); lamp=m('MULTIPLY',mk,m('EXPONENT',m('MULTIPLY',Z,-.010))); sm=m('ADD',base,m('MULTIPLY',lamp,9.0))
cc=N.new('CompositorNodeCombineColor'); [K.new(sm,cc.inputs[i]) for i in range(3)]; gl=N.new('CompositorNodeGlare'); gl.inputs['Type'].default_value='Bloom'; gl.inputs['Threshold'].default_value=.95; gl.inputs['Strength'].default_value=.7; gl.inputs['Size'].default_value=.45; K.new(cc.outputs[0],gl.inputs['Image']); K.new(gl.outputs['Image'],out.inputs[0]); S.compositing_node_group=T; S.render.use_compositing=True
bpy.ops.wm.save_as_mainfile(filepath=A[1],compress=True); print('ROUGH saved, lamps',nL)
