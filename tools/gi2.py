from h3 import *
def dump(s,pc,p):
    for o,n,t,q in fields(s,s.q(pc+0x10)):
        if re.search('ignore|input|cinem|block|lock|freeze|spectat|loading|menu|focus|acknow',n,re.I) and t in('BoolProperty','ByteProperty','IntProperty','ObjectProperty'): print('  ',n,val(s,pc,t,q),end=';')
    print(); print('  state name', [s.nm(s.i(pc+o)) for o in(0x3a8,0x3ac,0x3b0)], 'char locks',s.r(p+0x1430,2).hex(),s.r(p+0x145c,8).hex())
print('GUEST'); dump(Gs,gpc,gp); print('HOST own'); o=[a for a in ha if a and H.cls(a)=='ShooterPlayerController' and H.r(a+0x98,1)[0]==1][0]; dump(H,o,H.q(o+0x3a0))
