from mpc import *
import os
col=[o for o in I['MaterialParameterCollection'] if H.name(o)=='RnrGlobalShaderSettings'][0]; w=world(H)[0]
off=H.i(H.prop(col,'ScalarParameters')[1]+0x50); d=H.q(col+off); fn=[H.q(d+i*32) for i in range(H.i(col+off+8)) if nm(H.i(d+i*32))=='GlobalMapClosureEffect'][0]
lib=H.cdo('KismetMaterialLibrary')
print(H.call(lib,'GetScalarParameterValue',w,col,struct.pack('<Q',fn)))
for v in(0.0,0.12,0.25,1.0):
    H.call(lib,'SetScalarParameterValue',w,col,struct.pack('<Q',fn),v); time.sleep(1); os.system(f'powershell -ExecutionPolicy Bypass -File shotp.ps1 -Out shots/pk{int(v*100)} -Id {H.pid}')
