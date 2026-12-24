from h3 import *
hm=H.q(hp+0x400); cm=Gs.q(gp+0x400); focus()
for vk,n in((0x57,'W'),(0x53,'S'),(0x44,'D')):
    a=V(Gs,gp); sc=U.MapVirtualKeyW(vk,0); U.keybd_event(vk,sc,0,0); tr=[]
    for i in range(8): time.sleep(.25); m=H.r(hm+0xb9d8,0x2c); tr.append((round(math.hypot(Gs.f(cm+276),Gs.f(cm+280))),round(math.hypot(H.f(hm+276),H.f(hm+280))),m[1],round(H.f(hm+0xbb64),3)))
    U.keybd_event(vk,sc,2,0); time.sleep(.3); print(n,'moved',dist(a,V(Gs,gp)),'m, apart',dist(V(Gs,gp),V(H,hp)),'(guest speed, host speed, dt, budget)',tr)
