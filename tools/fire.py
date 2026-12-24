from watch import *
import ctypes
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]; U.GetWindowRect.argtypes=[W.HWND,C.c_void_p]
s=Ctl(); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); h=s.wnd(); print('dying',s.r(ch+0x1140,1)[0]&1,'hp',s.f(ch+0x1144))
U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.3); r=W.RECT(); U.GetWindowRect(h,C.byref(r)); U.SetCursorPos((r.left+r.right)//2,(r.top+r.bottom)//2); time.sleep(.2)
def bst(): return s.cls(s.q(s.q(ch+0x1120)+0x100))[13:]
w=s.q(ch+0xc48); print(s.cls(w),'clip',s.i(w+0xb2c),'state',bst(),'flags',s.r(ch+0x1430,8).hex())
U.mouse_event(2,0,0,0,0); L=[]
for i in range(15): time.sleep(.1); L.append((bst(),s.i(w+0xb2c)))
U.mouse_event(4,0,0,0,0); print(L)
f=s.q(w+0x9f0); n=s.i(w+0x9f8); print('ActiveFireModes',n,s.r(f,0x20*max(1,n)).hex())
for vk,nm in((0x20,'space'),(0x11,'ctrl'),(0x02,'x')):
    z=loc(s,ch)[2]; m=s.q(ch+0x400)
    if nm=='x': break
    sc=U.MapVirtualKeyW(vk,0); U.keybd_event(vk,sc,0,0); time.sleep(.15); print(nm,'mode',s.get(m,'MovementMode'),'velz',s.f(m+0x11c),'z',round(loc(s,ch)[2]-z),bst()); U.keybd_event(vk,sc,2,0); time.sleep(.6)
print('jumpz',s.get(m,'JumpZVelocity'),s.get(ch,'bPressedJump'),s.get(ch,'JumpMaxHoldTime'))
