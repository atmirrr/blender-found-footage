# f4_cabin.py: the radio, the driver's hand and the wheel of film3, played faster and only as dark shapes low in the frame; the prayer beads swing with the road
T5=5.1; TC=lambda f: (1.55+(f-1)/FPS*1.45) if (f-1)/FPS<T5 else 1.55+T5*1.45+((f-1)/FPS-T5)      # film second -> second of the old radio scene
R_ON,R_LOCK=(2.62-1.55)/1.45,(6.95-1.55)/1.45; T_OFFF=T_DIE+.30; DRV_END=T_SH-6.0                  # radio clicks on, station found (film seconds)
C3=open(HERE+'/f3_cabin.py').read()
C3=C3[:C3.index('# ================= mirror:')]+C3[C3.index('# ================= the driver'):C3.index("for t in(0,2.62,4.05")]
C3='\n'.join((l.replace('T_OFF','T_OFFF') if 'keyval(' in l else l) for l in C3.split('\n'))
C3=C3.replace('wang((f-1)/FPS)','wang(@)').replace('(f-1)/FPS','TC(f)').replace('wang(@)','wang((f-1)/FPS)').replace('7.75,87.45','7.75,%.3f'%(1.55+T5*1.45+T_OFFF-T5)).replace('DEND=47.0','DEND=DRV_END').replace('only([o],0,46.7)','only([o],0,DRV_END)')
a_=C3.index('(41.3,.70)'); b_=C3.index('(END+2,.69)'); C3=C3[:a_]+C3[b_:].replace('(END+2,.69)','(END+9,.70)',1)
C3=C3.replace("(39.8,1),(42.2,.86),(43.0,1.05),(43.2,.7),(44.0,1),","").replace("*smooth((t-41)/.6)*(1-smooth((t-44)/.6))","*0")
C3=C3.replace("only([o],0,DRV_END)","away(o)")
def away(o):
    for f,h in((1,False),(round(F(T_MAN-3.4)),True),(round(F(T_MAN+4.3)),False),(round(F(DRV_END)),True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
exec(compile(C3,'f3_cabin(warped)','exec'))
for o in D.objects:      # lamps are for lighting only: their own shapes showed as a white bar in the windscreen and a white square in the door window
    if o.type=='LIGHT' and not o.parent and (o.data.type=='AREA' or o.name.startswith(('dial','gauge'))): o.visible_glossy=False; o.visible_camera=False
print('RADIO on %.2f song %.2f'%(R_ON,R_LOCK))
