from rdis import *
import sys,numpy as np
c=np.frombuffer(d,dtype=np.uint8); lo=off(0x1000)
for t in sys.argv[1:]:
    t=int(t,16)
    n=0x4020000; a=np.frombuffer(d[lo:lo+n+4],dtype=np.uint8)
    idx=np.where((a[:n]==0xE8)|(a[:n]==0xE9))[0]
    rel=a[idx+1].astype(np.int64)|(a[idx+2].astype(np.int64)<<8)|(a[idx+3].astype(np.int64)<<16)|(a[idx+4].astype(np.int64)<<24)
    rel=np.where(rel>=1<<31,rel-(1<<32),rel); hit=idx[(idx+0x1000+5+rel)==t]
    print(hex(t),'called from',[(hex(h+0x1000),hex((root(h+0x1000) or [0])[0])) for h in hit])
