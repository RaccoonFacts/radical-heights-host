from h3 import *
hm=H.q(hp+0x400); print('budget',H.f(hm+0xbb64),'lastmove',H.r(hm+0xb9d8,0x2c).hex(),'fixed',H.r(hm+0xbb78,1))
focus(); sc=U.MapVirtualKeyW(0x57,0); U.keybd_event(0x57,sc,0,0); 
for i in range(5): time.sleep(.12); m=H.r(hm+0xb9d8,0x2c); print('budget',H.f(hm+0xbb64),'dt',m[1],'disp',struct.unpack('<3f',m[0x10:0x1c]),struct.unpack('<3f',m[0x1c:0x28]),m[:0x10].hex())
U.keybd_event(0x57,sc,2,0)
