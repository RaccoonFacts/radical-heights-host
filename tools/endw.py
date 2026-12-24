from h3 import *
hmine=[H.q(a+0x3a0) for a in ha if a and H.cls(a)=='ShooterPlayerController' and H.r(a+0x98,1)[0]==1][0]
import subprocess
t0=time.time(); last=None
while time.time()-t0<560:
    try:
        w,a=world(H); gs=H.q(w+0x58); r=(H.i(gs+0x8f4),round(H.f(hp+0x1144)),round(Gs.f(gp+0x1144)),H.r(hp+0x1140,1)[0]&1,round(H.f(hmine+0x1144)),Gs.i(Gs.q(world(Gs)[0]+0x58)+0x8f4))
    except Exception as e: r=('err',str(e)[:60])
    if r!=last: print(int(time.time()-t0),'alive,guest hp host/guest,guest dying,host player hp,alive as guest sees',r,flush=True); last=r
    if 'WINNER' in open('mod/rhhost.log').read().split('rhhost loaded')[-1]: print('winner logged'); break
    time.sleep(3)
