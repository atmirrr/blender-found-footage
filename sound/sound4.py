# sound4.py: the sound of film4. A car radio, the car, everything that passes it, the tunnel, and then all of it through one cheap phone microphone.
#
#   blender -b -P sound/sound4.py                                              sound/film4.m4a, without a song: the radio finds a station and it stays quiet
#   blender -b -P sound/sound4.py -- --song my-song.mp3 --stop 116.7           sound/film4-song.m4a, with your song on the radio. Second 116.7 of it falls on the moment the headlamps die, and there it stops
#
# It runs inside Blender only because Blender brings numpy along; any Python with numpy works too:  python3 sound/sound4.py --song ...
# Needs ffmpeg. The effects from mixkit.co are downloaded the first time, their licence doesn't allow keeping them in a repository.
# The times come from scene/film4.py and scene/f4_*: move something in the film, and its sound moves with it.
import argparse,math,os,re,shutil,subprocess,sys,tempfile,urllib.request
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); SCENE=os.path.join(HERE,'..','scene')
ap=argparse.ArgumentParser(); ap.add_argument('--song'); ap.add_argument('--stop',type=float); ap.add_argument('--out')
A=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [] if 'blender' in os.path.basename(sys.argv[0]).lower() else sys.argv[1:])
A.out=A.out or os.path.join(HERE,'film4-song.m4a' if A.song else 'film4.m4a')
if A.song and A.stop is None: sys.exit('Say with --stop at which second of the song it should stop, on a beat at best')
if not shutil.which('ffmpeg'): sys.exit('ffmpeg not found. Get it from https://ffmpeg.org/download.html')
# ================= the film's clock
text=lambda n: open(os.path.join(SCENE,n),encoding='utf-8').read(); F4=text('film4.py')
for l in F4.split('\n'):
    if l.startswith(('T_MAN,','ONC=','VK=')): exec(l)
L4=eval(text('f4_lamps.txt')); SW=eval(re.search(r"SW=(\[2\.2.*?\])",text('f4_camera.py'))[1])
SR=24000; TOT=T_DIE+3.2; N=int(TOT*SR); t=np.arange(N)/SR; rng=np.random.default_rng(5)
# ================= tools
def rd(p,sr=SR):
    r=subprocess.run(['ffmpeg','-v','error','-nostdin','-i',p,'-af','pan=mono|c0=c0','-ar',str(sr),'-f','f32le','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if r.returncode: sys.exit(r.stderr.decode(errors='replace'))
    return np.frombuffer(r.stdout,np.float32).astype(np.float64)
def eq(x,fn): X=np.fft.rfft(x); return np.fft.irfft(X*fn(np.fft.rfftfreq(len(x),1/SR)),len(x))
hp=lambda fc,o=2: lambda f: 1/np.sqrt(1+(fc/np.maximum(f,1e-3))**(2*o)); lp=lambda fc,o=3: lambda f: 1/np.sqrt(1+(f/fc)**(2*o)); db=lambda v:10**(np.asarray(v,float)/20)
bp=lambda x,a,b,o=3: eq(x,lambda f:hp(a,o)(f)*lp(b,o)(f))
def conv(x,h): n=len(x)+len(h)-1; L=1<<int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(h,L),L)[:n]
def fit(x,n=N): x=x[:n]; return np.pad(x,(0,n-len(x)))
curve=lambda K:np.interp(t,*zip(*K)); act=lambda x: np.sqrt(np.mean(np.sort((x[:len(x)//240*240].reshape(-1,240)**2).mean(1))[-max(1,len(x)//720):])+1e-15); band=lambda x: bp(x,300,4000,4)
def sm(K,x):
    K=np.array(K,float); i=np.clip(np.searchsorted(K[:,0],x)-1,0,len(K)-2); u=np.clip((x-K[i,0])/(K[i+1,0]-K[i,0]),0,1); return K[i,1]+(K[i+1,1]-K[i,1])*u*u*(3-2*u)
def effect(n):
    for f in (n+'.mp3',n+'.wav'):
        if os.path.exists(os.path.join(HERE,'effects',f)): return rd(os.path.join(HERE,'effects',f))
    f=os.path.join(HERE,'effects','mixkit',n+'.mp3')
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f),exist_ok=True); print('downloading effect',n,'from mixkit.co')
        with urllib.request.urlopen(urllib.request.Request('https://assets.mixkit.co/active_storage/sfx/%s/%s-preview.mp3'%(n,n),headers={'User-Agent':'Mozilla/5.0'})) as r, open(f+'.part','wb') as o: o.write(r.read())
        os.replace(f+'.part',f)
    return rd(f)
CAR=lambda n: rd(os.path.join(HERE,'car',n+'.wav'))
# ================= the record, one piece. It stops dead at TS, on the last flash of the headlamps
R_ON,R_LOCK=.74,3.72; EB,E1=-16,-12; TS=T_DIE+.50
if A.song:
    MARA=rd(A.song); OFF=A.stop-TS; raw=np.interp((t+OFF)*SR,np.arange(len(MARA)),MARA,left=0,right=0)*(t>=.7)
    CUT=np.clip((TS+.012-t)/.014,0,1); song=bp(raw,170,4300,2); lev=np.sqrt(conv(song**2,np.ones(int(.7*SR))/(.7*SR))[int(.35*SR):int(.35*SR)+N]+1e-9); song=song/np.maximum(lev,.018)**.66*.12; song=bp(song,150,4300,2)*CUT; song=np.tanh(song*1.4)/1.4
else: CUT=np.clip((TS+.012-t)/.014,0,1); song=np.zeros(N)
QUIET=.0893,.0358,.800      # without a song the radio is set by these, measured in the film's own mix, or its static would be turned up to the level of a song
level=lambda x: act(x[int(8*SR):int(20*SR)])
# reception: static, one whistle, the station
on=(t>=R_ON)*CUT; vol=np.interp(t,[0,R_ON,R_ON+.05,R_ON+.5,99],[0,0,.35,1,1])
rec=np.interp(t,[0,1.7,2.05,2.3,2.75,3.05,3.35,3.72,99],[0,0,.25,.08,.55,.35,.8,1,1]); dip=np.interp(t,[T_PORT-1.2,T_PORT+.6,T_PORT+2.2,T_OUT0-.2,T_OUT1,T_OUT1+.5,99],[1,.80,.86,.90,.96,1,1]); rec*=dip
nz=rng.normal(0,1,N); hiss=bp(nz,260,3600,2); hiss/=act(hiss); cr_=np.zeros(N); k=rng.integers(0,N,2200); cr_[k]=rng.normal(0,1,2200)*rng.gamma(1.2,1,2200); crack=conv(cr_,np.exp(-np.arange(400)/45)*rng.normal(0,1,400))[:N]; crack=bp(crack,300,3600,2); crack/=act(crack)
real=np.concatenate([effect('1446')[int(.3*SR):int(9*SR)],effect('1448')[int(.4*SR):int(9.6*SR)]]); real=bp(np.tile(real,8)[:N],240,3700,2); real/=act(real); quiet=1-np.clip(rec,0,1)
stat=(.55*hiss+.55*real+.5*crack)*(.050*quiet**.8+.0065+.003*np.sin(t*.9)**2)
f_=np.interp(t,[1.2,2.0,2.5,3.1,3.7],[2600,900,1500,420,30]); wh=np.sin(2*np.pi*np.cumsum(f_)/SR)*np.interp(t,[1.2,1.7,2.4,3.2,3.7],[0,1,.7,.8,0])*.016
radio=(song/(level(song) if A.song else 1)*.105*rec+stat+wh)*on*vol
pop=lambda at,g: fit(np.concatenate([np.zeros(int(at*SR)),g*np.exp(-np.arange(900)/90)*np.sin(np.arange(900)*2*np.pi*95/SR)])); radio+=pop(R_ON,.10)
HZ=T_TX-11+11/15*np.arange(9,20)
for a in HZ: i=int(a*SR); g=.04*np.exp(-((a-T_TX)/1.5)**2); radio[i:i+160]+=g*rng.normal(0,1,160)*np.exp(-np.arange(160)/30)      # the taxi's hazard relay clicks in our radio
# ================= car noise
xf=SR//2; w=np.linspace(0,1,xf)
def loop(z):
    o=z.copy()
    while len(o)<N: o=np.concatenate([o[:-xf],o[-xf:]*(1-w)**.5+z[:xf]*w**.5,z[xf:]])
    return o[:N]
v=sm(VK,t)/10.4; sp=np.clip((v-.35)/.65,0,1); noise=loop(CAR('30kph_noise'))*(1-sp)**.5+loop(CAR('50kph_noise'))*sp**.5; noise=eq(noise,lambda f:hp(95)(f)); RN=act(band(noise[:int(9*SR)])); noise/=RN
D_=T_DIE; eng=np.interp(t,[0,.12,D_,D_+.12,D_+.2,D_+.36,TS-.04,TS+.10],[0,1,1,.45,.8,.35,.45,0]); ir=rng.normal(0,1,int(1.6*SR))*np.exp(-np.arange(int(1.6*SR))/(.46*SR)); ir=bp(ir,90,1500,2); ir/=np.sqrt((ir**2).sum()); tun=np.interp(t,[T_PORT-.4,T_PORT+.3,99],[0,1,1]); noise=noise*(1+.05*tun)+conv(noise,ir)[:N]*.85*tun; noise*=eng*(1+.10*np.interp(t,np.arange(0,TOT+1,.45),rng.normal(0,1,int((TOT+1)/.45)+1)))
# ================= effects: level = dB above the car noise
fx=np.zeros(N)
def cue(name,at,lvl,s0=0,dur=None,a=60,b=6000,fi=.01,fo=.05,rate=1,env=None,rev=0):
    x=effect(name)[int(s0*SR):]; x=x[:int(dur*SR*rate)] if dur else x
    if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    x=bp(x,a,b,2); L=len(x); e=np.minimum(1,np.minimum((np.arange(L)+1)/(fi*SR),(L-np.arange(L))/(fo*SR))); x=x*e/act(x)*db(lvl)
    if env: x=x*db(np.interp(np.arange(L)/SR,*zip(*env)))
    if rev: x=np.concatenate([x,np.zeros(int(1.3*SR))]); x=x+conv(x,ir)[:len(x)]*rev
    i=int(at*SR); j=max(0,-i); i=max(0,i); m=min(N-i,len(x)-j); fx[i:i+m]+=x[j:j+m]
CL,PC,SMALL,OLD='switch','passing-car','small-car','old-auto'
cue(CL,R_ON-.035,20,1.36,.22,250,9000,.002,.05); cue('3096',R_ON-.06,8,.16,.5,200,8000)
for i in range(18): a=1.75+i*.105; cue('2585',a,-7 if i%3 else -4,0,.05,900,6000,.001,.03)          # the tuning knob, tooth by tooth
# cars from the other side: tyre hiss that swells and drops, the truck with engine, air and a push of wind
def passby(tp,lvl,rate=1): cue(PC,tp-2.49/rate,lvl,0,None,90,3800,.4,.6,rate)
for tp,kind in ONC:
    if kind=='truck': passby(tp,14,.80); cue('1627',tp-8.04*1.0,12,0,None,45,1500,.8,1.0,1.0); cue(PC,tp-.45,11,2.0,1.3,50,500,.25,.5,.8); cue('720',tp-1.25,8,.08,.75,180,2400,.02,.12,.94,None,.35)
    elif kind=='flash': passby(tp,10,1.06)
    else: passby(tp,9.5 if kind!='oneeye' else 11,{'sedan':1.08,'oneeye':.96,'sedan2':1.0}[kind])
    if kind=='oneeye': cue(SMALL,tp-1.4,2,60,2.8,70,900,.7,.9,.9)
for a in SW: cue('1898',a+.05,-1,.55,.65,220,2600,.1,.15,1.15); cue('1898',a+.76,-2,.5,.6,200,2200,.1,.15,1.0)      # wipers
bd=[t0+q for t0 in(17.5,23.5,29.5,38.1) for q in(.1,.32,.55,.9)]
for a in bd: cue('2585',a,rng.uniform(-7,-3),0,.03,2200,9000,.001,.02,1.5)                                            # prayer beads on the mirror
# the taxi: hazard relay, its engine idling, the man's step on gravel, then we pull away
for a in HZ: g=11*np.exp(-((a-T_TX)/1.4)**2)-6; cue('2585',a,g,0,.06,700,5000,.001,.03,.8); cue('2585',a+.40,g-3,0,.05,600,4000,.001,.03,.7)
cue(OLD,T_TX-2.2,3,8.2,3.2,60,700,1.0,1.2,.8); cue(PC,T_MAN-.55,4,2.0,1.1,70,900,.35,.45,1.0); cue(PC,T_TX-.6,4.5,2.0,1.3,70,900,.35,.45,.9)
for a,l_ in((T_MAN+2.45,4),(T_SH+1.6,3)): cue(OLD,a,l_,2.9,3.7,60,1300,.5,1.0)
# the hejleh: its small generator and the hum of the bulbs
cue('2138',T_SH-5.0,4,12,8.0,95,1500,2.6,1.6,1.0,[(0,-12),(5.0,0),(8.0,-16)]); cue(SMALL,T_SH-3.0,2,30,5.0,60,500,1.4,1.4,1.25,[(0,-10),(3,0),(5,-12)]); cue(PC,T_SH-.55,4,2.0,1.1,70,900,.35,.45,1.0)
# forest and mountain wind behind everything, the breath of the tunnel at the mouth
cue('1267',2.0,-1,2,29,140,1800,1.5,2.5); cue('1267',29.0,-1,8,T_SH-26.5,140,1800,2.5,1.5); cue('1175',T_SH+2.2,1,1,4.6,150,2400,1.2,.6,1,[(0,-8),(4,1)]); cue('1164',T_PORT-.6,4,1.4,5.0,80,1400,.25,2.0); cue('778',T_PORT-.2,4,0,2.2,70,1100,.01,.6)
# the lamps: every one has its own heavy clack, far ones dull, near ones hard. The first takes the whole far end with it
ds=np.concatenate([[0],np.cumsum(sm(VK,np.arange(1,int(75*15))/15)/15)]); sn=lambda q: np.interp(q,np.arange(len(ds))/15,ds)
for i,(a,s) in enumerate(zip(L4['off'],L4['pos'])):
    d=max(3,s-sn(a)); u=1-min(1,d/95); lv=11+13*u+(4 if i==0 else 0); cut=1300+2600*u
    cue('2858',a-.035,lv,.205,.34,60,cut,.002,.12,.74+.10*u,None,1.0-.25*u); cue('201',a-.02,lv-5,.10,.42,45,650,.003,.22,.62,None,.9)
for i in range(3): cue('2858',T_OUT1+.09*(i+1)-.035,15-3*i,.205,.3,60,1800,.002,.12,.7,None,.9)
cue('2138',T_PORT+.4,0,8,T_OUT1-T_PORT-.4,90,1200,1,.05,1)
cue(OLD,D_+.02,5,3.5,.50,50,700,.05,.2,.62)
# ================= into the cabin and through the phone: the radio plays from the door speakers, measured in a real car
sp1=.8*CAR('speaker2')+.5*CAR('speaker1'); dry=np.tanh(radio*1.7)/1.7; wet=conv(dry,sp1)[:N]; dry=eq(dry,lambda f:hp(240)(f)*lp(4300,2)(f)); q1,q2=(level(dry),level(wet)) if A.song else QUIET[:2]
s=.72*dry/q1+.46*wet/q2; s=eq(s,lambda f:1+.55/(1+((f-2300)/1300)**2)); ref=act(band(s[int(8*SR):int(20*SR)])) if A.song else QUIET[2]
TR=next(q for q,k in ONC if k=='truck'); LV=curve([(0,14),(3.2,14),(4.2,18.5),(T_MAN-2.75,18),(T_MAN-.55,14.5),(T_MAN+1.25,14.5),(T_MAN+3.25,18),(TR-1.1,18.5),(TR-.3,16),(TR+.7,16),(TR+1.7,18.5),(T_SH-2.3,18),(T_SH-.7,16.5),(T_SH+.7,16.5),(T_SH+2.7,18.5),(T_PORT,20.5),(T_PORT+3,19.5),(T_OUT0-.3,18.5),(T_OUT0+.2,17),(T_OUT0+1.2,19.5),(T_OUT1-.2,21),(T_OUT1+.6,22.5),(T_DIE,23),(TOT,23)])
s=s/ref*db(LV)
# the echo: the song stops, a breath of nothing, then its last syllable comes back from the tunnel three times, softer and duller each time
big=conv(s,ir)[:N]*.40*np.interp(t,[T_PORT-.3,T_PORT+.6,99],[0,1,1])*db(np.interp(t,[0,TS-.02,TS+.05,TS+.5,TS+1.2,TS+1.9],[0,0,EB,EB-7,EB-20,-60])); send=s*np.clip((t-TS+.25)/.04,0,1)*np.clip((TS+.01-t)/.05,0,1); ec=np.zeros(N); DLY=.42
for k,(g_,c_) in enumerate(((E1,3200),(E1-10,2300),(E1-21,1700),(E1-33,1300)),1): i=int(k*DLY*SR); ec[i:]+=bp(send,200,c_,2)[:N-i]*db(g_)
ec=ec+conv(ec,ir)[:N]*.30
fx*=np.clip((TS+.06-t)/.08,0,1); ec*=(t>TS-.02); duck=db(np.interp(t,[0,T_OUT0+1.0,T_OUT0+1.8,T_OUT1+.3,T_OUT1+1.0,99],[0,0,-3,-4,-7,-7])); mix=(noise+fx)*duck+s+big+ec
# the phone: automatic level, a small microphone that clips, 32 kbit/s
h=SR//200; mm=mix*db(-41.5); d=20*np.log10(np.sqrt(np.convolve(mm**2,np.ones(h*2)/(h*2),'same')[::h]+1e-12)); g=np.zeros_like(d); st=0; ca,cr=np.exp(-1/2.4),np.exp(-1/110)
for i,q_ in enumerate(d): q=min(0,(-33-q_)*(1-1/1.7)); st=ca*st+(1-ca)*q if q<st else cr*st+(1-cr)*q; g[i]=st
y=mm*db(np.interp(np.arange(N),np.arange(len(g))*h,g)+12); y=np.tanh(y*1.25)/1.25; y=eq(y,lambda f:hp(110,2)(f)*lp(7400,4)(f))*.9
def ff(*a,data=None): r=subprocess.run(['ffmpeg','-y','-v','error',*a],input=data,stderr=subprocess.PIPE); r.returncode and sys.exit(r.stderr.decode(errors='replace'))
RAW=['-f','f32le','-ar',str(SR),'-ac','1','-i','-']
with tempfile.TemporaryDirectory() as T:
    ph=os.path.join(T,'phone.m4a'); ff(*RAW,'-ar','16000','-c:a','aac','-b:a','32k',ph,data=y.astype(np.float32).tobytes()); f=fit(rd(ph))
f*=np.interp(t,[0,.05,99],[0,1,1])*db(np.interp(t,[0,TS+1.5,TS+2.0,TS+2.4],[0,0,-14,-90])); f=f*db(1.5); pk=.84; f=np.where(np.abs(f)>pk*.8,np.sign(f)*(pk*.8+pk*.2*np.tanh((np.abs(f)-pk*.8)/(pk*.2))),f)
wav=A.out.lower().endswith('.wav'); ff(*RAW,'-ar','44100',*([] if wav else ['-c:a','aac','-b:a','160k']),A.out,data=f.astype(np.float32).tobytes()); print(A.out,'%.1f s'%TOT)
