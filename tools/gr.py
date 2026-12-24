# gr.py <regex> <lo> <hi> [ctx] : grep disassembly of all functions in range
from f import *
import re,sys,io,contextlib
rx=re.compile(sys.argv[1]); lo,hi=int(sys.argv[2],16),int(sys.argv[3],16); cx=int(sys.argv[4]) if len(sys.argv)>4 else 0
seen=set()
for b,e,u in F:
    if not lo<=b<hi: continue
    r=root(b)
    if not r or r[0] in seen: continue
    seen.add(r[0]); z=io.StringIO()
    with contextlib.redirect_stdout(z): show(r[0])
    L=z.getvalue().split('\n')
    for i,l in enumerate(L):
        if rx.search(l):
            print(hex(r[0]),'|',l.strip())
            for m in L[max(0,i-cx):i]+['>>']+L[i+1:i+1+cx] if cx else []: print('      ',m.strip())
