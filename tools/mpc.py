from h3 import *
def nm(i):
    t=H.q(H.base+0x3c9f658); e=H.q(H.q(t+8*(i>>14))+8*(i&0x3fff)); return H.r(e+16,64).split(b'\0')[0].decode('latin1') if e else '?'
H.index(True); I=H.index()
if __name__=='__main__':
  for o in I.get('MaterialParameterCollection',[]):
    if 'Default__' in H.name(o): continue
    print('MPC',H.name(o))
    for f,es in(('ScalarParameters',32),('VectorParameters',40)):
        off=H.i(H.prop(o,f)[1]+0x50); d=H.q(o+off); n=H.i(o+off+8)
        print('  ',f,[(nm(H.i(d+i*es)),*[round(x,2) for x in struct.unpack('<%df'%((16 if es==40 else 4)//4),H.r(d+i*es+24,16 if es==40 else 4))]) for i in range(n)])
