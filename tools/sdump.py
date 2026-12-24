# dump array-of-struct property: sdump.py <class rx> <ArrayProp>
from props import *
g=G()
def sfields(st):
    while st:
        p=g.q(st+0x38)
        while p: yield g.name(p),g.cls(p),p; p=g.q(p+0x28)
        st=g.q(st+0x30)
def show(a,st,ind,depth=0):
    for n,t,p in sfields(st):
        o=g.i(p+0x50); v=val(g,a,t,p)
        if t=='StructProperty' and depth<2:
            s2=g.q(p+0x78); print(' '*ind,n,'{',g.name(s2)); show(a+o,s2,ind+3,depth+1); continue
        if t=='ArrayProperty':
            inner=g.q(p+0x78); it=g.cls(inner); cnt=g.i(a+o+8); d0=g.q(a+o); sz=g.i(inner+0x34)
            print(' '*ind,n,'array',it,cnt)
            for k_ in range(min(cnt,4)):
                if it=='StructProperty' and depth<2: show(d0+k_*sz,g.q(inner+0x78),ind+4,depth+1); print(' '*ind,'  --')
                elif 'Object' in it or 'Class' in it: x=g.q(d0+k_*sz); print(' '*ind,'   ',g.path(x)[-90:] if 0x10000<x<0x7fffffffffff else hex(x))
            continue
        print(' '*ind,n,t,v)
for o in find(g,sys.argv[1]):
    for own,n,t,p in fields(g,g.q(o+0x10)):
        if n==sys.argv[2]: 
            a=o+g.i(p+0x50); inner=g.q(p+0x78); st=g.q(inner+0x78); sz=g.i(inner+0x34); d0=g.q(a); print(g.path(o),n,g.name(st),'count',g.i(a+8),'size',hex(sz))
            show(d0,st,2)
