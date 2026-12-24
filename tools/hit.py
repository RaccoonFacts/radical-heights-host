from watch import *
import ctypes,math
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]; U.GetWindowRect.argtypes=[W.HWND,C.c_void_p]
s=Ctl(); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); h=s.wnd(); sm=s.q(ch+0x1120)
U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.3); r=W.RECT(); U.GetWindowRect(h,C.byref(r)); U.SetCursorPos((r.left+r.right)//2,(r.top+r.bottom)//2); time.sleep(.3)
print('me dying',s.r(ch+0x1140,1)[0]&1,'hp',s.f(ch+0x1144)); s.call(ch,'SetLockPrimaryFire',0)
def st(): return s.cls(s.q(sm+0x100))[13:]
# space while running
U.keybd_event(0x57,0x11,0,0); time.sleep(.6); z=loc(s,ch); U.keybd_event(0x20,0x39,0,0); L=[]
for i in range(12): time.sleep(.06); L.append((st(),round(loc(s,ch)[2]-z[2]),s.get(s.q(ch+0x400),'MovementMode')))
U.keybd_event(0x20,0x39,2,0); U.keybd_event(0x57,0x11,2,0); print('run+space',L)
w=s.q(ch+0xc48); print(s.cls(w))
for b in [s.q(c+0x3a0) for c in s.index()['BP_PlayerSimController_C'] if s.q(c+0x3a0)]:
    if s.r(b+0x1140,1)[0]&1: continue
    l=loc(s,b); s.call(ch,'K2_TeleportTo',struct.pack('<3f',l[0]-350,l[1],l[2]+40),struct.pack('<3f',0,0,0)); time.sleep(.7)
    for k in range(4):
        cam=s.one('PlayerCameraManager') or s.q(pc+0x430)
        p=loc(s,ch); l=loc(s,b); yaw=math.degrees(math.atan2(l[1]-p[1],l[0]-p[0])); s.call(pc,'SetControlRotation',struct.pack('<3f',-3,yaw,0)); time.sleep(.12); h0=s.f(b+0x1144); lt=s.call(w,'GetLastFireTime',0)
        U.mouse_event(2,0,0,0,0); time.sleep(.15); U.mouse_event(4,0,0,0,0); time.sleep(.5); print('bot hp',h0,'->',s.f(b+0x1144),'state',st(),'lastfire int',lt,s.call(w,'GetLastFireTime',0),'clip',s.i(w+0xb2c))
    break
os.system('powershell -File shot.ps1 -Out shots/fire2')
