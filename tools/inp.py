from watch import *
import ctypes
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]; U.GetWindowRect.argtypes=[W.HWND,C.c_void_p]
s=Ctl(); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); h=s.wnd(); sm=s.q(ch+0x1120)
U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.3); r=W.RECT(); U.GetWindowRect(h,C.byref(r)); U.SetCursorPos((r.left+r.right)//2,(r.top+r.bottom)//2); time.sleep(.3)
def snapm(): return s.r(ch,0x2000),s.r(sm,0x200),s.r(pc,0xc00)
def diff(a,b): return [sorted({hex(i&~3) for i in range(len(x)) if x[i]!=y[i]}) for x,y in zip(a,b)]
a=snapm(); time.sleep(.3); b=snapm(); noise=diff(a,b)
for nm,dn,up in(('LMB',lambda:U.mouse_event(2,0,0,0,0),lambda:U.mouse_event(4,0,0,0,0)),('space',lambda:U.keybd_event(0x20,0x39,0,0),lambda:U.keybd_event(0x20,0x39,2,0)),('RMB',lambda:U.mouse_event(8,0,0,0,0),lambda:U.mouse_event(16,0,0,0,0)),('MMB',lambda:U.mouse_event(32,0,0,0,0),lambda:U.mouse_event(64,0,0,0,0))):
    a=snapm(); dn(); time.sleep(.3); b=snapm(); st=s.cls(s.q(sm+0x100)); up(); time.sleep(.7)
    print(nm,'down state',st,[[x for x in d if x not in n] for d,n in zip(diff(a,b),noise)])
print('fg',U.GetForegroundWindow()==h)
