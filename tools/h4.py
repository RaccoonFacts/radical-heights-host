from h3 import *
focus(); U.mouse_event(2,0,0,0,0); time.sleep(.1); U.mouse_event(4,0,0,0,0); time.sleep(.5)
Gs.w(gp+0x145d,b'\0')
a,b=V(Gs,gp),V(H,hp); key(0x57,2); time.sleep(.5); a2,b2=V(Gs,gp),V(H,hp); print('walk 2s: guest',dist(a,a2),'m; host',dist(b,b2),'m; apart',dist(a2,b2))
print('swap', H.call(hp,'ClientSwapToDesiredWeapon',1)); time.sleep(1.5); print('guest',wp(Gs,gp),'host',wp(H,hp))
if wp(Gs,gp)[0]=='Weap_Fists_C': key(0x31,.1); time.sleep(1.5); print('after key 1: guest',wp(Gs,gp),'host',wp(H,hp))
for i in range(3):
    Gs.w(gp+0x145d,b'\0'); U.mouse_event(2,0,0,0,0); time.sleep(.25); print('trigger: guest',st(Gs,gp),'host',st(H,hp),end=' '); U.mouse_event(4,0,0,0,0); time.sleep(.8); print('ammo guest',wp(Gs,gp),'host',wp(H,hp))
