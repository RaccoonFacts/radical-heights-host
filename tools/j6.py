import re,io,contextlib
from rdis import *
c,m=[[int(x,16) for x in l.split()] for l in open('jvt.txt').read().split('\n')]
def txt(a):
    r=root(a); f=io.StringIO()
    with contextlib.redirect_stdout(f): dis(r[0],r[1][1]) if r and r[0]==a else dis(a,a+0x40)
    return f.getvalue()
seen=set()
for nm,v in(('CH',c),('MV',m)):
    for i,a in enumerate(v):
        if not 0x1000<a<0x4020000 or a in seen or i>=(0x160 if nm=='MV' else 0x1b0): continue
        seen.add(a)
        try: t=txt(a)
        except Exception: continue
        if re.search(r'\+ 0x1a8\]' if nm=='MV' else r'\+ 0x(4ac|4b0|e61|9ac|9a8|1a8)\]',t): print(nm,hex(8*i),hex(a),len(t.split('\n')),[l.split(' ',1)[1] for l in t.split('\n') if re.search(r'\+ 0x(1a8|4ac|4b0|e61|9ac|9a8)\]',l)][:4])
