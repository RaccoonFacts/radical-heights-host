from watch import *
import ctypes
U=ctypes.windll.user32; U.SetForegroundWindow.argtypes=[W.HWND]
s=Ctl(); s.index(True); pc=s.one('ShooterPlayerController'); ch=s.q(pc+0x3a0); m=s.q(ch+0x400); h=s.wnd()
def focus(): U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(h); U.keybd_event(0x12,0,2,0); time.sleep(.5); print('focused',U.GetForegroundWindow()==h)
def track(go,end=None,T=1.6):
    z=loc(s,ch)[2]; t=time.time(); go(); P=[]; ended=False
    while time.time()-t<T:
        if end and not ended and time.time()-t>.12: end(); ended=True
        P.append((round(time.time()-t,2),round(loc(s,ch)[2]-z),s.get(m,'MovementMode'),s.get(ch,'bPressedJump'),round(s.f(m+0x11c)))); time.sleep(.01)
    top=max(P,key=lambda p:p[1]); print('  peak cm',top[1],'at',top[0],'modes',sorted({p[2] for p in P}),'pressed seen',any(p[3] for p in P),'end z',P[-1][1]); return P
if __name__=='__main__':
    print('hp',s.f(ch+0x1144),'dying',s.r(ch+0x1140,1)[0]&1,'mode',s.get(m,'MovementMode'),'gravZ raw',struct.unpack('<f',struct.pack('<i',s.call(m,'GetGravityZ')))[0],'CanJump',s.call(ch,'CanJump'))
    focus()
    sp=lambda:U.keybd_event(0x20,0x39,0,0); up=lambda:U.keybd_event(0x20,0x39,2,0)
    print('space, stock'); track(sp,up)
    s.set(m,'JumpZVelocity',500.0); print('space, 500'); track(sp,up)
    print('Jump() call, 500'); P=track(lambda:s.call(ch,'Jump'),lambda:s.call(ch,'StopJumping')); print(P[::8])
