from two import *
def V(s,a): 
    r=s.q(a+0x178); return tuple(round(s.f(r+0x160+4*i)) for i in range(3)) if r else None
def info():
    for p in pids():
        s=Two(p); w,ac=world(s); host=s.q(w+0xf8)!=0
        for a in ac:
            if a and s.cls(a)=='ShooterPlayerController':
                pw=s.q(a+0x3a0); print('HOST ' if host else 'GUEST','pc role',s.r(a+0x120,1)[0],'remote',s.r(a+0x98,1)[0],'pc',V(s,a),'pawn',hex(pw))
                if pw: 
                    m=s.q(pw+0x400); print('      role',s.r(pw+0x120,1)[0],'remote',s.r(pw+0x98,1)[0],'at',V(s,pw),'vel',[round(s.f(m+0x114+4*i)) for i in range(3)],'mode',s.r(m+s.i(s.prop(m,'MovementMode')[1]+0x50),1)[0],'weapon',s.cls(s.q(pw+0xc48)) if s.q(pw+0xc48) else None,'state',s.cls(s.q(s.q(pw+0x1120)+0x100)) if s.q(pw+0x1120) and s.q(s.q(pw+0x1120)+0x100) else None,'canmove',s.r(pw+0x1430,2).hex())
if __name__=='__main__':
    info(); time.sleep(3); print(); info()
