import sys,struct,re,bisect,pickle,os
from capstone import *
EXE=r'C:\Program Files (x86)\Steam\steamapps\common\RNR\ShooterGame\Binaries\Win64\RadicalHeights.exe'
d=open(EXE,'rb').read()
S=[(0x1000,0x4020000,0x1000,0x4020000),(0x4026000,0x733400,0x4024a00,0x733400),(0x475b000,0x214200,0x4758000,0x214200)]
def off(r):
    for va,vs,ro,rs in S:
        if va<=r<va+rs: return ro+r-va
def rva(o):
    for va,vs,ro,rs in S:
        if ro<=o<ro+rs: return va+o-ro
def funcs():
    if os.path.exists('fn.pkl'): return pickle.load(open('fn.pkl','rb'))
    o=0x4758000; L=[]
    pe=struct.unpack_from('<I',d,60)[0]; ex,sz=struct.unpack_from('<II',d,pe+24+112+24)
    print('exception dir',hex(ex),hex(sz)); o=off(ex)
    if o is None: return []
    for i in range(0,sz,12):
        b,e,u=struct.unpack_from('<III',d,o+i)
        if b and e>b and e<0x4a00000: L.append((b,e,u))
    L.sort(); pickle.dump(L,open('fn.pkl','wb')); return L
F=funcs(); K=[f[0] for f in F]
def root(r):
    i=bisect.bisect_right(K,r)-1
    if i<0 or r>=F[i][1]: return None
    b,e,u=F[i]
    for _ in range(8):
        o=off(u)
        if o is None: break
        if (d[o]>>3)&4:
            n=d[o+2]; n+=n&1; b2,e2,u=struct.unpack_from('<III',d,o+4+2*n)
            b=b2
        else: break
    return b,F[i]
def s(r):
    o=off(r)
    if o is None: return None
    m=re.match(rb'(?:[\x20-\x7e]\0){2,}',d[o:o+400])
    if m: return 'L"'+m.group()[::2].decode()+'"'
    m=re.match(rb'[\x20-\x7e]{4,}',d[o:o+200])
    if m: return '"'+m.group().decode()+'"'
md=Cs(CS_ARCH_X86,CS_MODE_64); md.detail=False
def dis(a,b):
    for i in md.disasm(d[off(a):off(b)],a):
        t=i.op_str; m=re.search(r'\[rip ([+-]) (0x[0-9a-f]+|\d+)\]',t); c=''
        if m:
            v=i.address+i.size+int(m.group(2),0)*(1 if m.group(1)=='+' else -1); c=' ; '+hex(v)+' '+str(s(v) or '')
        print(hex(i.address),i.mnemonic,t,c)
if __name__=='__main__':
    print(len(F))
    for a in sys.argv[1:]:
        r=int(a,16); x=root(r); print('\n==',a,'root',x and (hex(x[0]),[hex(y) for y in x[1]]))
def win(a,lo,hi):
    b=root(a)[1][0]; e=root(a)[1][1]
    import io,contextlib
    f=io.StringIO()
    with contextlib.redirect_stdout(f): dis(b,e)
    for l in f.getvalue().split('\n'):
        if l and lo<=int(l.split()[0],16)<=hi: print(l)
