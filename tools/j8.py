from rdis import *
from xref import refs,strs
def fn(a):
    r=root(a); print('\n==',hex(a),r and hex(r[0])); b=root(a) and r[1][1] or a+0x40; dis(a if not r else r[0],b)
fn(0x12ed900); fn(0x2d0f80); dis(0x12bf070,0x12bf110)
for r in strs('Jump\0'):
    q=off(r)
    if d[q-2:q]==b'\0\0':
        for a in refs(r)[:10]: x=root(a); print('L"Jump"',hex(r),'ref',hex(a),'fn',x and hex(x[0]))
for r in(b'\0Jump\0',):
    i=0
    while (i:=d.find(r,i))>=0:
        for a in refs(rva(i+1) or 0)[:10]: x=root(a); print('"Jump"',hex(rva(i+1)),'ref',hex(a),'fn',x and hex(x[0]))
        i+=1
