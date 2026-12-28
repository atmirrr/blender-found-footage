# expo4.py: Blender -b film4_flat.blend -P expo4.py -- [step] [percent] [samples] : the phone's own exposure, measured instead of guessed.
# Renders the film tiny, looks at every picture at several exposures through the phone look, finds the exposure that gives the brightness of the reference clip
# (its pictures stay at .17-.30, middle .23), then lets a slow, slightly late camera follow it. Writes f4_expo.txt = [[second, exposure], ...], read by f4_camera.py.
import bpy,sys,os,time,re,tempfile
import numpy as np
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; ST=int(A[0]) if A else 4; PC=int(A[1]) if len(A)>1 else 20; SM=int(A[2]) if len(A)>2 else 8; HERE=os.getcwd(); S=bpy.context.scene; FPS=15
P=bpy.context.preferences.addons['cycles'].preferences
for k in('METAL','OPTIX','CUDA','HIP','ONEAPI'):
    try: P.compute_device_type=k
    except TypeError: continue
    P.refresh_devices(); G=[d for d in P.devices if d.type!='CPU']
    if G: [setattr(d,'use',d.type!='CPU') for d in P.devices]; break
c=S.cycles; c.device='GPU'; c.samples=SM; c.use_denoising=True; c.denoising_use_gpu=True; c.volume_bounces=1; c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; S.render.resolution_percentage=PC; S.render.image_settings.file_format='PNG'; S.render.use_persistent_data=True; S.render.use_motion_blur=False
if S.animation_data and S.animation_data.action:       # the exposure keys would fight with the test exposures
    for L in S.animation_data.action.layers:
        for s in L.strips:
            for cb in s.channelbags:
                for fc in list(cb.fcurves):
                    if 'exposure' in fc.data_path: cb.fcurves.remove(fc)
# ---- the phone look, only its light part (curve of look.txt and the glow around lamps)
def spl(pts,x):
    X,Y=np.array(pts,float).T; n=len(X); h=np.diff(X); M=np.zeros((n,n)); r=np.zeros(n); M[0,0]=M[-1,-1]=1
    for i in range(1,n-1): M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i]; r[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    m=np.linalg.solve(M,r); i=np.clip(np.searchsorted(X,x)-1,0,n-2); a=(X[i+1]-x)/h[i]; b=(x-X[i])/h[i]; return np.clip(a*Y[i]+b*Y[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*h[i]**2/6,0,1)
LK=open(HERE+'/../phone/look.txt').read(); cv=[[tuple(float(q) for q in p.split('/')) for p in m.split()] for m in re.findall(r"curves=all='([^']+)'",LK)]; OP=float(re.search(r'all_opacity=([\d.]+)',LK)[1])
LUT0=spl(cv[0],np.linspace(0,1,1024)); LUT1=spl(cv[1],np.linspace(0,1,1024))
def blur(a,s):
    n=int(3*s)+1; k=np.exp(-np.arange(-n,n+1)**2/(2*s*s)); k/=k.sum()
    for ax in(0,1): a=np.apply_along_axis(lambda q: np.convolve(np.pad(q,n,'edge'),k,'valid'),ax,a)
    return a
def seen(px): a=LUT0[(px*1023).astype(int)]; g=np.stack([blur(LUT1[(a[...,i]*1023).astype(int)],10*PC/67) for i in range(3)],-1); a=1-(1-a)*(1-g*OP); Y=a@np.array([.2126,.7152,.0722]); return float(Y.mean()),float(np.percentile(Y,95)),float(np.percentile(Y,99))
EV=[-1.5,-.6,.3,1.2,2.1,3.0]; R=[]; tmp=os.path.join(tempfile.gettempdir(),'expo4.png'); t0=time.time()
F0,F1=(int(A[3]),int(A[4])) if len(A)>4 else (1,S.frame_end)          # optional: measure only these frames again and put them into the old table
for f in range(F0,F1+1,ST):
    S.frame_set(f); bpy.ops.render.render(); row=[]
    for e in EV:
        S.view_settings.exposure=e; bpy.data.images['Render Result'].save_render(tmp); im=bpy.data.images.load(tmp,check_existing=False); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); row.append(seen(np.clip(a.reshape(h,w,4)[...,:3],0,1)))
    R.append((f,row))
    if len(R)%20==1: print('EXPO %.1f s:'%((f-1)/FPS),' '.join('%.3f/%.2f'%q[:2] for q in row),'| %.1f s per picture'%((time.time()-t0)/len(R)),flush=True)
fr,yy=np.array([r[0] for r in R]),np.array([r[1] for r in R])
if len(A)>4: z=np.load(HERE+'/f4_expo_raw.npz'); k=~np.isin(z['f'],fr); fr=np.concatenate([z['f'][k],fr]); yy=np.concatenate([z['y'][k],yy]); o_=np.argsort(fr); fr,yy=fr[o_],yy[o_]
np.savez(HERE+'/f4_expo_raw.npz',f=fr,ev=np.array(EV),y=yy); print('EXPO done',len(R),'pictures %.0f s'%(time.time()-t0))
