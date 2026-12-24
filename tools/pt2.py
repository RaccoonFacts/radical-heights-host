from h3 import *
import os
import ctypes as c
gs=H.q(world(H)[0]+0x58); a=H.q(gs+0x878); n=H.i(gs+0x880); st_=bytes(H.r(a+0xa0*i+8,1)[0] for i in range(n)); print(n,st_.hex())
arr=H.mem(struct.pack('<Qii',H.mem(st_),n,n)); at=H.base+0x257e2b; print('byte',H.r(at,1))
old=W.DWORD(); c.windll.kernel32.VirtualProtectEx(H.h,c.c_void_p(at),1,0x40,c.byref(old))
for v in(0x08,0x18,0x38):
    H.w(at,bytes([v])); H.native(H.base+0x257d00,gs,arr); time.sleep(1.2); os.system(f'powershell -ExecutionPolicy Bypass -File shotp.ps1 -Out shots/zz{v} -Id {H.pid}')
H.w(at,b'\xff')
z=H.mem(struct.pack('<Qii',H.mem(bytes(n)),n,n)); H.native(H.base+0x257d00,gs,z); time.sleep(1.5); os.system(f'powershell -ExecutionPolicy Bypass -File shotp.ps1 -Out shots/zopen -Id {H.pid}')
H.w(at,b'\x02'); H.native(H.base+0x257d00,gs,arr); time.sleep(1.5); os.system(f'powershell -ExecutionPolicy Bypass -File shotp.ps1 -Out shots/z2 -Id {H.pid}')
H.w(at,b'\xff'); H.native(H.base+0x257d00,gs,arr)
