from rdis import *
import numpy as np,sys
code=np.frombuffer(d[0x1000:0x2c21000],dtype=np.uint8).astype(np.int64)
disp=(code[:-3]|code[1:-2]<<8|code[2:-1]<<16|code[3:]<<24); disp=np.where(disp>=1<<31,disp-(1<<32),disp)
tg=disp+np.arange(len(disp))+0x1000+4
def refs(r): return [int(p)+0x1000 for p in np.nonzero(tg==r)[0]]
def strs(t):
    z=t.encode('utf-16le'); i=0; o=[]
    while (i:=d.find(z,i))>=0: o.append(rva(i)); i+=2
    return o
if __name__=='__main__':
    for t in sys.argv[1:]:
        for r in strs(t):
            q=r
            while off(q-2) and d[off(q-2)+1]==0 and 32<=d[off(q-2)]<127: q-=2
            for a in refs(q)[:8]:
                x=root(a); print(t,'|',(s(q) or '')[:120],'ref',hex(a),'fn',x and hex(x[0]))
