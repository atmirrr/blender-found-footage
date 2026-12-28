# expo4fit.py: f4_expo_raw.npz -> f4_expo.txt. Brightness like the reference (its quiet pictures: 95 % point .50-.57, middle .23), followed the way a cheap phone does: quick when it gets bright, slow when it gets dark, never more than GMAX of gain
import numpy as np,os,sys
z=np.load('f4_expo_raw.npz'); f=z['f']; ev=z['ev']; y=z['y']; t=(f-1)/15; src=open('film4.py').read()
for l in src.split('\n'):
    if l.startswith('T_MAN,'): exec(l)
P95,MEAN,GMAX=.60,.25,2.40
def solve(col,goal):                      # exposure at which this picture reaches the goal
    out=[]
    for r in col:
        r=np.maximum.accumulate(r); 
        if goal<=r[0]: out.append(ev[0]-(r[0]-goal)*4)
        elif goal>=r[-1]: out.append(ev[-1])
        else: out.append(float(np.interp(goal,r,ev)))
    return np.array(out)
g95=np.interp(t,[0,T_SH-1.8,T_SH-.6,T_SH+.4,T_SH+1.6,T_PORT-1,T_PORT+1.5,T_OUT0,T_OUT0+2.5,T_OUT1,99],[P95,P95,.50,.50,P95,P95,.44,.42,.35,.29,.27]); GM=np.interp(t,[0,T_PORT,T_OUT0,99],[GMAX,GMAX,1.3,1.3]); e95=np.array([solve(y[i:i+1,:,1],g95[i])[0] for i in range(len(t))]); em=solve(y[:,:,0],MEAN); e=np.minimum(np.minimum(e95,em),GM)
dt=1/15; T=np.arange(0,t[-1]+dt,dt); want=np.interp(T,t,e); want=np.convolve(np.pad(want,4,'edge'),np.ones(9)/9,'valid'); g=[want[0]]
for w in want[1:]: tau=.30 if w<g[-1] else .72; g.append(g[-1]+(w-g[-1])*(1-np.exp(-dt/tau)))
g=np.array(g); k=list(range(0,len(T),2)); open('f4_expo.txt','w').write(repr([[round(float(T[i]),3),round(float(g[i]),3)] for i in k]))
mean=[float(np.interp(np.interp(a,T,g),ev,np.maximum.accumulate(r))) for a,r in zip(t,y[:,:,0])]; p95=[float(np.interp(np.interp(a,T,g),ev,np.maximum.accumulate(r))) for a,r in zip(t,y[:,:,1])]
for i in range(0,len(t),3): print('%5.1f  e %+.2f (wants %+.2f)  mean %.2f  p95 %.2f'%(t[i],np.interp(t[i],T,g),e[i],mean[i],p95[i]),end='\n' if i%6==3 else '   |   ')
m=np.sort(mean); print('\nmeans: p10 %.3f median %.3f p90 %.3f (reference .172 .233 .296)'%(m[len(m)//10],m[len(m)//2],m[9*len(m)//10]))
