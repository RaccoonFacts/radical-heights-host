from j5 import *
from two import *
import subprocess
P=[Two(p) for p in pids()]; H=[x for x in P if x.q(world(x)[0]+0xf8)][0]; Gs=[x for x in P if x is not H][0]
hh=H.wnd(); U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(hh); U.keybd_event(0x12,0,2,0); time.sleep(.5)
_,ha=world(H); hl=[a for a in ha if a and H.cls(a)=='ShooterPlayerController' and H.r(a+0x98,1)[0]!=2][0]; hp=H.q(hl+0x3a0)
hdr=U.GetDC; g=C.WinDLL('gdi32')
for f in(U.GetWindowDC,g.CreateCompatibleDC,g.CreateCompatibleBitmap,g.SelectObject): f.restype=C.c_void_p
g.CreateCompatibleDC.argtypes=[C.c_void_p]; g.CreateCompatibleBitmap.argtypes=[C.c_void_p,C.c_int,C.c_int]; g.SelectObject.argtypes=[C.c_void_p,C.c_void_p]; U.GetWindowDC.argtypes=[W.HWND]; U.PrintWindow.argtypes=[W.HWND,C.c_void_p,C.c_uint]
g.GetDIBits.argtypes=[C.c_void_p,C.c_void_p,C.c_uint,C.c_uint,C.c_void_p,C.c_void_p,C.c_uint]
def grab(h,out):
    r=W.RECT(); U.GetWindowRect(h,C.byref(r)); w,t=r.right-r.left,r.bottom-r.top; dc=U.GetWindowDC(h); m=g.CreateCompatibleDC(dc); b=g.CreateCompatibleBitmap(dc,w,t); g.SelectObject(m,b); U.PrintWindow(h,m,2)
    hd=struct.pack('<IiiHHIIiiII',40,w,-t,1,32,0,w*t*4,0,0,0,0); bi=C.create_string_buffer(hd,64); px=C.create_string_buffer(w*t*4); g.GetDIBits(m,b,0,t,px,bi,0)
    open(out,'wb').write(b'BM'+struct.pack('<IHHI',54+len(px.raw),0,0,54)+hd+px.raw)
z=lambda:round(H.f(H.q(hp+0x178)+0x168))
z0=z(); grab(hh,'shots/ground.bmp'); time.sleep(1)
U.keybd_event(0x20,0x39,0,0); time.sleep(.36); z1=z(); grab(hh,'shots/air.bmp'); z2=z(); U.keybd_event(0x20,0x39,2,0); print('height before/after grab cm',z1-z0,z2-z0)
