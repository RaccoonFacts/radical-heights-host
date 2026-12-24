from two import *
from gp import V
import ctypes,math
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]
P=[Two(p) for p in pids()]; H=[s for s in P if s.q(world(s)[0]+0xf8)][0]; Gs=[s for s in P if s is not H][0]
hw,ha=world(H); hpc=[a for a in ha if a and H.cls(a)=='ShooterPlayerController' and H.r(a+0x98,1)[0]==2][0]; hp=H.q(hpc+0x3a0)
gw,ga=world(Gs); gpc=[a for a in ga if a and Gs.cls(a)=='ShooterPlayerController'][0]; gp=Gs.q(gpc+0x3a0); h=Gs.wnd()
def focus(): 
    U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.5); r=W.RECT(); U.GetWindowRect(h,C.byref(r)); U.SetCursorPos((r.left+r.right)//2,(r.top+r.bottom)//2); print('focused',U.GetForegroundWindow()==h)
def key(vk,t):
    sc=U.MapVirtualKeyW(vk,0); U.keybd_event(vk,sc,0,0); time.sleep(t); U.keybd_event(vk,sc,2,0)
def st(s,p): m=s.q(p+0x1120); x=s.q(m+0x100) if m else 0; return s.cls(x) if x else None
def dist(a,b): return round(math.dist(a,b)/100,1)
def wp(s,p): w=s.q(p+0xc48); return (s.cls(w),s.i(w+0xb2c)) if w else None
if __name__=='__main__':
    focus(); a,b=V(Gs,gp),V(H,hp); key(0x57,3); time.sleep(.5); a2,b2=V(Gs,gp),V(H,hp); print('walk 3s: guest sees',dist(a,a2),'m; host sees',dist(b,b2),'m; disagreement',dist(a2,b2),'m')
    H.index(True); spots=[o for o in H.index()['LootBoxPickup_C'] if 'Default__' not in H.name(o) and H.q(o+0x178)]; l=V(H,spots[33])
    H.call(hp,'K2_TeleportTo',struct.pack('<3f',l[0]+100,l[1],l[2]+120),struct.pack('<3f',0,0,0)); time.sleep(6)
    print('at loot: guest pos',V(Gs,gp),'host pos',V(H,hp),'guest gun',wp(Gs,gp),'host gun',wp(H,hp),'inv',Gs.i(gp+0xbd8),H.i(hp+0xbd8))
    for i in range(3):
        U.mouse_event(2,0,0,0,0); time.sleep(.25); print('trigger: guest',st(Gs,gp),'host',st(H,hp),end=' '); U.mouse_event(4,0,0,0,0); time.sleep(.8); print('ammo guest',wp(Gs,gp),'host',wp(H,hp))
