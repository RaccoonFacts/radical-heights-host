from inp import *
print('--- unlocking')
for n in('SetLockPrimaryFire','SetLockMovement','SetLockSpawnAnimation','SetLockAltFire'): s.call(ch,n,0)
w=s.q(ch+0xc48); print('clip',s.i(w+0xb2c)); U.mouse_event(2,0,0,0,0); L=[]
for i in range(12): time.sleep(.12); L.append((s.cls(s.q(sm+0x100))[13:],s.i(w+0xb2c)))
U.mouse_event(4,0,0,0,0); print(L); time.sleep(.5)
z=loc(s,ch)[2]; U.keybd_event(0x20,0x39,0,0); mz=0
for i in range(25): time.sleep(.03); mz=max(mz,loc(s,ch)[2]-z)
U.keybd_event(0x20,0x39,2,0); print('jump rise cm',round(mz),s.r(ch+0x1430,8).hex())
