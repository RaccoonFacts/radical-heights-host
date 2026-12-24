from h3 import *
import threading
def mode(s,p): m=s.q(p+0x400); return s.r(m+s.moff,1)[0]
for s,p in((Gs,gp),(H,hp)): s.moff=s.i(s.prop(s.q(p+0x400),'MovementMode')[1]+0x50)
def zz(s,p): return s.f(s.q(p+0x178)+0x168)
def jump(lbl,hold=.12,walk=False,T=1.8,who=None):
    if walk: U.keybd_event(0x57,0x11,0,0); time.sleep(.6)
    a,b=zz(Gs,who[0]),zz(H,who[1]); U.keybd_event(0x20,0x39,0,0); t=time.time(); up=False; P=[]
    while (d:=time.time()-t)<T:
        if d>hold and not up: U.keybd_event(0x20,0x39,2,0); up=True
        P.append((round(d,2),round(zz(Gs,who[0])-a),round(zz(H,who[1])-b))); time.sleep(.01)
    if walk: U.keybd_event(0x57,0x11,2,0); time.sleep(.5)
    pg=max(P,key=lambda x:x[1]); ph=max(P,key=lambda x:x[2]); print(lbl,'guest screen peak',pg[1],'cm at',pg[0],'| host screen peak',ph[2],'cm at',ph[0],'| apart after',dist(V(Gs,who[0]),V(H,who[1])),'m')
print('guest mode',mode(Gs,gp),'host view mode',mode(H,gp and hp),'started',H.r(H.q(hw+0x58)+0x525,1)[0])
focus(); time.sleep(.5)
for i in range(3): jump('guest standing jump %d'%i,who=(gp,hp))
jump('guest running jump',walk=True,who=(gp,hp)); jump('guest holds space',hold=2.4,T=2.8,who=(gp,hp))
# host jumps: does guest see it?
hl=[a for a in ha if a and H.cls(a)=='ShooterPlayerController' and H.r(a+0x98,1)[0]!=2][0]; hlp=H.q(hl+0x3a0)
print('host own pawn',H.name(hlp),V(H,hlp),'dying',H.r(hlp+0x1140,1)[0]&1)
