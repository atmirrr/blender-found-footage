# bd_close.py: Blender -b in.blend -P bd_close.py -- out.blend beads|dash [grey] : close-up cameras for the breakdown reel, 30 pictures a second (frame map 100 -> 200, so picture n = film frame n/2)
import bpy,sys,math
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; K=A[1]; S=bpy.context.scene; D=bpy.data; FPS=15; F=lambda t:1+t*FPS
cd=D.cameras.new('close'); cam=D.objects.new('close',cd); S.collection.objects.link(cam); S.camera=cam; cd.clip_start=.01; cd.clip_end=3000
def key(t,p,q,lens,fs=None):
    p,q=Vector(p),Vector(q); cam.location=p; cam.rotation_mode='QUATERNION'; r=(q-p).to_track_quat('-Z','Y'); cam.rotation_quaternion=r; cd.lens=lens; cd.dof.focus_distance=(q-p).length
    for o,d in((cam,'location'),(cam,'rotation_quaternion'),(cd,'lens')): o.keyframe_insert(d,frame=F(t))
    cd.dof.keyframe_insert('focus_distance',frame=F(t))
if K=='beads':      # the truck goes by at 23.4 and pushes them
    cd.dof.use_dof=True; cd.dof.aperture_fstop=1.6; key(21.8,(-.045,.165,1.152),(-.434,.002,1.140),46); key(24.6,(-.092,.080,1.136),(-.434,.002,1.138),46)
if K=='dash':       # over the fur, down to the worn centre stack
    cd.dof.use_dof=True; cd.dof.aperture_fstop=2.8; key(18.4,(-.10,.335,1.075),(-.50,.190,.955),30); key(20.1,(-.075,.165,1.022),(-.455,.050,.882),30); key(22.0,(-.085,.080,.985),(-.450,.004,.848),30)
S.display.shading.use_dof=True; S.render.frame_map_old=100; S.render.frame_map_new=200; S.frame_start=1; S.frame_end=S.frame_end*2
bpy.ops.wm.save_as_mainfile(filepath=A[0],compress=True); print('CLOSE',K,'saved')
