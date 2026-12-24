from j15 import *
l=V(Gs,gp); print('tp',H.call(hlp,'K2_TeleportTo',struct.pack('<3f',l[0]+300,l[1],l[2]+60),struct.pack('<3f',0,0,0))); time.sleep(3)
_,ga=world(Gs); hl_=V(H,hlp); c=sorted((math.dist(V(Gs,a),hl_),a) for a in ga if a and Gs.cls(a)=='TASC_Enforcer_C' and a!=gp and V(Gs,a)); print('host copy on guest screen, off by cm',round(c[0][0])); cp=c[0][1]
hh=H.wnd(); U.keybd_event(0x12,0,0,0); U.SetForegroundWindow(hh); U.keybd_event(0x12,0,2,0); time.sleep(.6); print('host focused',U.GetForegroundWindow()==hh)
for i in range(3): jump('HOST jump %d (seen by guest | host)'%i,who=(cp,hlp))
import subprocess
pr=subprocess.Popen(['powershell','-File','shot.ps1','-Out','shots/jump_warm'],stdout=subprocess.DEVNULL); pr.wait()
# freeze-frame style: hop repeatedly while capturing
for k_ in range(3):
    pr=subprocess.Popen(['powershell','-File','shotp.ps1',str(H.pid),'shots/jump%d'%k_] if False else ['powershell','-File','shot.ps1','-Out','shots/jump%d'%k_],stdout=subprocess.DEVNULL)
    while pr.poll() is None:
        U.keybd_event(0x20,0x39,0,0); time.sleep(.1); U.keybd_event(0x20,0x39,2,0); time.sleep(.9)
def tap(vk,sc): U.keybd_event(vk,sc,0,0); time.sleep(.1); U.keybd_event(vk,sc,2,0); time.sleep(1)
tap(0x4d,0x32); jump('MAP OPEN, space',who=(cp,hlp)); tap(0x4d,0x32); jump('map closed, space',who=(cp,hlp))
print('hp',H.f(hlp+0x1144),H.f(hp+0x1144))
