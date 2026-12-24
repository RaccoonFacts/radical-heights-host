from h3 import *
hm=H.q(hp+0x400); g=H.q(hm+0x8c0) 
focus(); a=H.r(hm,0xa00); time.sleep(1); b=H.r(hm,0xa00); noise={i for i in range(0xa00) if a[i]!=b[i]}
sc=U.MapVirtualKeyW(0x57,0); U.keybd_event(0x57,sc,0,0); time.sleep(.6); c=H.r(hm,0xa00); time.sleep(.2); d=H.r(hm,0xa00); U.keybd_event(0x57,sc,2,0)
print('idle changing',[hex(i) for i in sorted({i&~3 for i in noise})]); print('when moving',[hex(i) for i in sorted({i&~3 for i in range(0xa00) if (b[i]!=c[i] or c[i]!=d[i]) and i not in noise})])
print('accel',struct.unpack('<3f',c[688:700]),'vel',struct.unpack('<3f',c[276:288]))
sd=[(n,hex(H.i(q+0x50)),val(H,hm,t,q)) for o,n,t,q in fields(H,H.q(hm+0x10)) if re.search('server|time|client|predict|netw|sim',n,re.I) and t.endswith('Property')]; print(sd)
