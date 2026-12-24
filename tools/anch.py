from go import *
import numpy as np
s=launch(dll='mod/a1.dll'); s=Ctl(); w=[o for o in s.index()['World'] if s.name(o)=='worldmap'][0]; pc=s.one('ShooterPlayerController')
print('world',hex(w))
d=b''.join(s.r(s.base+a,0x100000) for a in range(0x3a00000,0x3e00000,0x100000)); a=np.frombuffer(d,dtype='<u8')
print('GWorld cands',[hex(0x3a00000+int(i)*8) for i in np.where(a==w)[0]])
lv=[o for o in s.index()['Level'] if s.path(o).startswith('/Game/Maps/WorldMap/worldmap.worldmap')][0]
print('level off in world',[hex(i) for i in range(0,0x400,8) if s.q(w+i)==lv])
for off in range(0x20,0x200,8):
    p,n=s.q(lv+off),s.i(lv+off+8)
    if 50<n<100000 and p>0x10000:
        arr=struct.unpack('<%dQ'%n,s.r(p,8*n)); print('arr',hex(off),n,'has pc',pc in arr)
print('gobj hdr',[s.i(s.base+0x3ca7f20+x) for x in(8,12,16)])
print('names of offsets', {n:hex(s.i(s.prop(pc,n)[1]+0x50)) for n in('Pawn','PlayerState','Player')}, hex(s.i(s.prop(s.one('GameState_LMS_C'),'PlayerArray')[1]+0x50)))
