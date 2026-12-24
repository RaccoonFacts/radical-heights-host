from h3 import *
def ctl(s,pc): return struct.unpack('<3f',s.r(pc+s.i(s.prop(pc,'ControlRotation')[1]+0x50),12))
def cam(s,pc):
    m=s.q(pc+s.i(s.prop(pc,'PlayerCameraManager')[1]+0x50))
    if not m: return None
    v=s.q(m+0x178); return tuple(round(x) for x in struct.unpack('<3f',s.r(v+0x160,12))) if v else None
L=V(Gs,gp); print('pawn',L); print('guest rot G/H',ctl(Gs,gpc),ctl(H,hpc),'cam G/H',cam(Gs,gpc),cam(H,hpc),'hp G/H',Gs.f(gp+0x1144),H.f(hp+0x1144))
focus(); kills=0
def bots(): 
    w,a=world(H); return [b for b in a if b and H.cls(b)=='TASC_Enforcer_C' and b!=hp and H.q(b+0x3d0) and not H.r(b+0x1140,1)[0]&1 and H.f(b+0x1144)>0 and 'Sim' in H.cls(H.q(b+0x3d0))]
for b in bots()[:4]:
    if H.r(hp+0x1140,1)[0]&1: print('guest is dead'); break
    l=V(H,b); H.call(hp,'K2_TeleportTo',struct.pack('<3f',l[0]-400,l[1],l[2]+40),struct.pack('<3f',0,0,0)); time.sleep(1.2)
    for k in range(6):
        if H.f(b+0x1144)<=0 or H.r(b+0x1140,1)[0]&1: kills+=1; print('  bot down'); break
        p=V(Gs,gp); l=V(H,b); yaw=math.degrees(math.atan2(l[1]-p[1],l[0]-p[0])); pit=math.degrees(math.atan2(l[2]-p[2]-20,math.dist(l[:2],p[:2])))
        Gs.call(gpc,'SetControlRotation',struct.pack('<3f',pit,yaw,0)); time.sleep(.3); h0=H.f(b+0x1144)
        U.mouse_event(2,0,0,0,0); time.sleep(.2); U.mouse_event(4,0,0,0,0); time.sleep(.7)
        print('dist',dist(p,l),'bot hp',round(h0),'->',round(H.f(b+0x1144)),'yaw want',round(yaw),'G',round(ctl(Gs,gpc)[1]),'H',round(ctl(H,hpc)[1]),'gun',wp(Gs,gp),wp(H,hp),'my hp G/H',round(Gs.f(gp+0x1144)),round(H.f(hp+0x1144)))
print('reload before',wp(Gs,gp),wp(H,hp)); key(0x52,.1)
for i in range(6): time.sleep(.6); print(st(Gs,gp),st(H,hp),wp(Gs,gp),wp(H,hp))
