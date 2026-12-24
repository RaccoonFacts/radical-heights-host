from rdis import *
import re,struct
c,m=[[int(x,16) for x in l.split()] for l in open('jvt.txt').read().split('\n')]
def users(disp,lo=0x1000,hi=0x2c21000):
    z=struct.pack('<I',disp); i=off(lo); o=set()
    while 0<=(i:=d.find(z,i))<off(hi):
        x=root(rva(i)); 
        if x: o.add(x[0])
        i+=1
    return o
A=users(0x4b0)&users(0x4ac); B_=users(0x4a4)&users(0x4a0)
print('count+max',[hex(a) for a in A]); print('hold+flags',[hex(a) for a in B_])
for a in A|B_:
    s_=[('CH',hex(8*i)) for i,v in enumerate(c) if v==a]+[('MV',hex(8*i)) for i,v in enumerate(m) if v==a]; print(hex(a),s_)
J=users(0x1a8)&users(0x11c); print('jumpz+velz',[(hex(a),[hex(8*i) for i,v in enumerate(m) if v==a]) for a in J])
