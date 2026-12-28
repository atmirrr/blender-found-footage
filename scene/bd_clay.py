# bd_clay.py: Blender -b rough4.blend -P bd_clay.py -- out.blend : the grey cut again, in clear air and lighter, so the whole model can be read
import bpy,sys
A=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; D=bpy.data; S.render.use_compositing=False; S.world.color=(.035,.036,.037)
for m in D.materials:
    m.animation_data_clear() if False else None
    c=m.diffuse_color
    if c[0]>50: continue
curves=lambda o:[fc for L in o.animation_data.action.layers for s in L.strips for cb in s.channelbags for fc in cb.fcurves] if o.animation_data and o.animation_data.action else []
K=lambda v: v if v>50 else min(.72,.10+1.35*v**.75)
for m in D.materials:
    f=[q for q in curves(m) if q.data_path=='diffuse_color']
    if f:
        for q in f:
            if q.array_index<3:
                for k in q.keyframe_points: v=K(k.co.y); k.co.y=v; k.handle_left.y=v; k.handle_right.y=v
                q.update()
    else: c=m.diffuse_color; m.diffuse_color=(K(c[0]),K(c[1]),K(c[2]),1)
h=S.display.shading; h.show_shadows=True; h.shadow_intensity=.35; h.cavity_ridge_factor=.9; h.cavity_valley_factor=1.2; S.display.light_direction=(-.45,.35,.82)
bpy.ops.wm.save_as_mainfile(filepath=A[0],compress=True); print('CLAYB saved')
