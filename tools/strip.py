from props import *
from rdis import root,d,off,md
g=G()
def resolve(ex,vt):
    # follow exec thunk: last non-engine call
    r=root(ex); 
    if not r: return ex,'leaf'
    last=None
    import f,io,contextlib
    z=io.StringIO()
    with contextlib.redirect_stdout(z): f.show(r[0])
    for l in z.getvalue().split('\n'):
        m=re.search(r'call qword ptr \[r\w+ \+ (0x[0-9a-f]+)\]',l)
        if m: last=g.q(vt+int(m[1],16))-g.base
        m=re.search(r'(call|jmp) (0x[0-9a-f]+)$',l.strip())
        if m:
            t=int(m[2],16)
            if (m[1]=='call' or not r[0]<=t<r[0]+0x400) and not t in(0x729860,): last=t
    return last,'ok'
def empty(a):
    b=d[off(a):off(a)+6]
    return b[:1]==b'\xc3' or b[:2]==b'\xc2\x00' or b[:3] in(b'\x32\xc0\xc3',b'\x33\xc0\xc3',b'\xb0\x01\xc3')
cdo={}
for o in g.objs():
    if g.name(o).startswith('Default__'): cdo[g.q(o+0x10)]=o
E_=[];N=[]
for c,o in cdo.items():
    if not g.path(c).startswith('/Script/ShooterGame'): continue
    vt=g.q(o); p=g.q(c+0x38)
    while p:
        if g.cls(p)=='Function' and re.match('Server|Spawn|Force|Start|Give|Add',g.name(p)):
            ex=g.q(p+0xb0)-g.base
            try:
                if ex==0x22f3c60 or empty(ex): E_.append(g.name(c)+'::'+g.name(p)+'(thunk)')
                else:
                    t,_=resolve(ex,vt); (E_ if t and 0x1000<t<0x4021000 and empty(t) else N).append(g.name(c)+'::'+g.name(p)+(' '+hex(t) if t else ' ?'))
            except Exception as e: N.append(g.name(p)+' err '+str(e))
        p=g.q(p+0x28)
print('EMPTY',len(E_)); print(', '.join(sorted(E_))); print('\nPRESENT',len(N)); print(', '.join(sorted(N)))
