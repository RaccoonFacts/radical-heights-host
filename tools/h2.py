from go import *
from watch import snap,loc
import ctypes
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]
try: os.remove('mod/rhhost.log')
except OSError: pass
s=launch(dll='mod/core.dll')
while True:
    time.sleep(3); gs=s.one('GameState_LMS_C')
    if s.r(gs+0x525,1)[0]: break
time.sleep(28); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); h=s.wnd()
def focus():
    U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.5); print('focused',U.GetForegroundWindow()==h)
def key(vk,t):
    sc=U.MapVirtualKeyW(vk,0); U.keybd_event(vk,sc,0,0); time.sleep(t); U.keybd_event(vk,sc,2,0)
focus(); a=loc(s,ch); key(0x57,3); b=loc(s,ch); print('W held 3s, moved m',round(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/100,1))
z=loc(s,ch)[2]; U.keybd_event(0x20,U.MapVirtualKeyW(0x20,0),0,0); m=max(loc(s,ch)[2] for _ in range(30) if not time.sleep(.02)); U.keybd_event(0x20,0,2,0); print('jump height cm',round(m-z))
def tp(o,l): return s.call(o,'K2_TeleportTo',struct.pack('<3f',*l),struct.pack('<3f',0,0,0))
spots=[o for o in s.index()['LootBoxPickup_C'] if 'Default__' not in s.name(o) and s.q(o+0x178)]
l=loc(s,spots[20]); print('tp',tp(ch,(l[0]+100,l[1],l[2]+120))); time.sleep(4)
w=s.q(ch+0xc48); print('holding',s.cls(w),'items',s.i(ch+0xbd8),'clip',s.i(w+0xb2c)); os.system('powershell -File shot.ps1 -Out shots/gun')
import math
cam=s.get
def aim(b):
    cm=[o for o in s.index()['ShooterPlayerCameraManager'] if 'Default__' not in s.name(o)] if 'ShooterPlayerCameraManager' in s.index() else [o for k,v in s.index().items() if 'CameraManager' in k for o in v if 'Default__' not in s.name(o)]
    c=cm[-1]; f=s.func(c,'GetCameraLocation'); buf=s.mem(bytes(64)); s.native(s.q(s.q(c)+0x1c8),c,f,buf); o=struct.unpack('<3f',s.r(buf,12)); l=loc(s,b)
    yaw=math.degrees(math.atan2(l[1]-o[1],l[0]-o[0])); pit=math.degrees(math.atan2(l[2]+20-o[2],math.hypot(l[0]-o[0],l[1]-o[1]))); s.call(pc,'SetControlRotation',struct.pack('<3f',pit,yaw,0))
r=W.RECT(); U.GetWindowRect.argtypes=[W.HWND,C.c_void_p]; U.GetWindowRect(h,C.byref(r)); U.SetCursorPos((r.left+r.right)//2,(r.top+r.bottom)//2); s.index(True)
kills=lambda: s.call(s.q(pc+0x3b8),'GetKills')
t0=time.time()
while time.time()-t0<100 and kills()<2 and not s.r(ch+0x1140,1)[0]&1:
    for c in s.index()['BP_PlayerSimController_C']:
        b=s.q(c+0x3a0)
        if not b or 'Default__' in s.name(c) or s.r(b+0x1140,1)[0]&1 or kills()>=2: continue
        l=loc(s,b); ok=0
        for dx,dy in((-600,0),(600,0),(0,600),(0,-600)):
            s.call(ch,'K2_TeleportTo',struct.pack('<3f',l[0]+dx,l[1]+dy,l[2]+60),struct.pack('<3f',0,0,0)); time.sleep(.3)
            if s.call(pc,'LineOfSightTo',b,struct.pack('<3f',0,0,0),0): ok=1; break
        if not ok: continue
        k0=kills()
        for k in range(6):
            aim(b); time.sleep(.06); aim(b); U.mouse_event(2,0,0,0,0); time.sleep(.1); aim(b); time.sleep(.05); U.mouse_event(4,0,0,0,0); time.sleep(.9)
            if s.r(b+0x1140,1)[0]&1: break
        if kills()>k0: print('MY KILL, total',kills()); os.system('powershell -File shot.ps1 -Out shots/kill >nul')
        w=s.q(ch+0xc48)
        if s.i(w+0xb2c)==0: time.sleep(2.6); print('after waiting, clip',s.i(w+0xb2c))
print('kills',kills(),'hp',s.f(ch+0x1144),'dying',s.r(ch+0x1140,1)[0]&1); time.sleep(2); os.system('powershell -File shot.ps1 -Out shots/end'); snap(s)
