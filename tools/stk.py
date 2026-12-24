from ctl import *
from rdis import root
g=G(); nt=C.WinDLL('ntdll')
class TE(C.Structure): _fields_=[('sz',W.DWORD),('u',W.DWORD),('tid',W.DWORD),('pid',W.DWORD),('a',C.c_long),('b',C.c_long),('f',W.DWORD)]
k.CreateToolhelp32Snapshot.restype=W.HANDLE; k.OpenThread.restype=W.HANDLE
sn=k.CreateToolhelp32Snapshot(4,0); t=TE(); t.sz=C.sizeof(t); best=None
ok=k.Thread32First(W.HANDLE(sn),C.byref(t))
while ok:
    if t.pid==g.pid:
        h=k.OpenThread(0x40,False,t.tid); b=(C.c_uint64*6)(); nt.NtQueryInformationThread(W.HANDLE(h),0,b,48,None)
        teb=b[1]; hi,lo=g.q(teb+8),g.q(teb+16)
        if best is None or hi-lo>best[1]-best[2]: best=(t.tid,hi,lo)
    ok=k.Thread32Next(W.HANDLE(sn),C.byref(t))
tid,hi,lo=best; print('thread',tid,hex(hi-lo))
data=g.r(lo,hi-lo) if any(g.r(lo,64)) else b''.join(g.r(a,4096) for a in range(lo,hi,4096))
qs=struct.unpack('<%dQ'%(len(data)//8),data)
c=collections.Counter(); seq=[]
for i,v in enumerate(qs):
    r=v-g.base
    if 0x1000<r<0x4021000 and root(r): c[r]+=1; seq.append(r)
print([(hex(a),hex(root(a)[0]),n) for a,n in c.most_common(40)])
m=len(seq)//2; print('mid',[hex(x) for x in seq[m:m+45]])
print('bottom',[hex(x) for x in seq[-60:]])
# UFunction pointers on stack
f=collections.Counter(v for v in qs if v>0x10000 and v<0x7ff000000000)
for v,n in f.most_common(60):
    try:
        cl=g.cls(v)
        if cl and re.match(r'^[A-Za-z_0-9]{3,}$',cl) and g.q(v)-g.base<0x5000000: print(n,cl,g.path(v))
    except Exception: pass
