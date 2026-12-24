from j5 import *
print('JumpZ before',s.f(m+0x1a8)); focus(); sp=lambda:U.keybd_event(0x20,0x39,0,0); up=lambda:U.keybd_event(0x20,0x39,2,0)
time.sleep(1); print('tap space'); P=track(sp,up); print(P[::6])
print('hold space 2.5s'); P=track(sp,None,2.5); up(); print('  jumps',sum(1 for a,b in zip(P,P[1:]) if a[2]!=3 and b[2]==3))
print('tap again'); track(sp,up); time.sleep(.5)
W_=lambda d:U.keybd_event(0x57,0x11,0 if d else 2,0)
a=loc(s,ch); W_(1); time.sleep(.5); track(sp,up); W_(0); c=loc(s,ch); print('  while running moved m',round(((a[0]-c[0])**2+(a[1]-c[1])**2)**.5/100,1),'hp',s.f(ch+0x1144))
U.keybd_event(0x43,0x2e,0,0); time.sleep(.1); U.keybd_event(0x43,0x2e,2,0); time.sleep(.8); print('crouched'); track(sp,up); U.keybd_event(0x43,0x2e,0,0); time.sleep(.1); U.keybd_event(0x43,0x2e,2,0)
