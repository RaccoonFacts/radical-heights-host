from h3 import *
cm=Gs.q(gp+0x400); acc=[(n,Gs.i(q+0x50)) for o,n,t,q in fields(Gs,Gs.q(cm+0x10)) if n in('Acceleration','MaxWalkSpeed','AnalogInputModifier','LastUpdateLocation','Velocity')]; print(acc)
ci=[(n,Gs.i(q+0x50)) for o,n,t,q in fields(Gs,Gs.q(gp+0x10)) if 'InputVector' in n]; print(ci)
focus(); sc=U.MapVirtualKeyW(0x57,0); U.keybd_event(0x57,sc,0,0)
for i in range(6):
    time.sleep(.15); print({n:[round(Gs.f(cm+o+4*k),1) for k in range(3 if n in('Acceleration','Velocity') else 1)] for n,o in acc},{n:[round(Gs.f(gp+o+4*k),2) for k in range(3)] for n,o in ci},'mode',Gs.r(cm+Gs.i(Gs.prop(cm,'MovementMode')[1]+0x50),1)[0],'pos',V(Gs,gp))
U.keybd_event(0x57,sc,2,0)
ho=[a for a in ha if a and H.cls(a)=='ShooterPlayerController' and H.r(a+0x98,1)[0]==1][0]; hown=H.q(ho+0x3a0); hm=H.q(hown+0x400)
A,Bb=H.r(hm,0x900),Gs.r(cm,0x900); print('movement comp diffs small ints:',[(hex(i),A[i],Bb[i]) for i in range(0x100,0x900) if A[i]!=Bb[i] and A[i]<4 and Bb[i]<4][:60])
A,Bb=H.r(ho+0x398,0xc0),Gs.r(gpc+0x398,0xc0); print('pc diffs',[(hex(0x398+i),A[i],Bb[i]) for i in range(0xc0) if A[i]!=Bb[i] and A[i]<4 and Bb[i]<4])
