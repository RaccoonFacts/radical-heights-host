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
bots=[c for c in s.index(True)['BP_PlayerSimController_C'] if s.q(c+0x3a0) and not s.r(s.q(c+0x3a0)+0x1140,1)[0]&1]; b=s.q(bots[0]+0x3a0)
import math
for k in range(4):
    if s.r(b+0x1140,1)[0]&1: break
    l=loc(s,b); print('tp to bot',tp(ch,(l[0]-500,l[1],l[2]+60))); time.sleep(1)
    p=loc(s,ch); l=loc(s,b); yaw=math.degrees(math.atan2(l[1]-p[1],l[0]-p[0])); s.call(pc,'SetControlRotation',struct.pack('<3f',0,yaw,0)); time.sleep(.3)
    h0=s.f(b+0x1144); U.mouse_event(2,0,0,0,0); 
    for _ in range(10):
        p=loc(s,ch); l=loc(s,b); yaw=math.degrees(math.atan2(l[1]-p[1],l[0]-p[0])); pit=math.degrees(math.atan2(l[2]-p[2]-20,math.hypot(l[0]-p[0],l[1]-p[1]))); s.call(pc,'SetControlRotation',struct.pack('<3f',pit,yaw,0)); time.sleep(.2)
    U.mouse_event(4,0,0,0,0); w=s.q(ch+0xc48); print('fired; clip',s.i(w+0xb2c),'bot hp',h0,'->',s.f(b+0x1144),'my hp',s.f(ch+0x1144))
os.system('powershell -File shot.ps1 -Out shots/shoot'); snap(s)
print('my kills',s.call(s.q(pc+0x3b8),'GetKills'))
