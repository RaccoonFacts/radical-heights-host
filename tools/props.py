from mem import *
def fields(g,c):
    """yield (owner,name,type,offset,prop) walking supers"""
    while c:
        p=g.q(c+0x38); n=0
        while p and n<3000:
            yield g.name(c),g.name(p),g.cls(p),p; p=g.q(p+0x28); n+=1
        c=g.q(c+0x30)
def find(g,rx):
    for o in g.objs():
        c=g.q(o+0x10)
        if re.search(rx,g.name(c)) and not g.name(o).startswith('Default__'): yield o
POFF=0x50
def val(g,o,t,p):
    a=o+g.i(p+POFF)
    if t=='IntProperty' or t=='UInt32Property': return g.i(a)
    if t=='FloatProperty': return round(g.f(a),3)
    if t=='BoolProperty':
        fs=g.r(p+0x78,4); return bool(g.r(a+fs[1],1)[0]&fs[2])
    if t=='ByteProperty': return g.r(a,1)[0]
    if t=='NameProperty': return g.nm(g.i(a))
    if t=='StrProperty': return repr(g.fstr(a))[:100]
    if t in('ObjectProperty','ClassProperty','AssetObjectProperty') : x=g.q(a); return g.path(x)[-70:] if x else None
    if t=='ArrayProperty': return 'array n=%d'%g.i(a+8)
    return '('+t+')'
def dump(g,o,rx='.',stop=('Actor','Object','Info')):
    print('---',g.path(o),g.supers(g.q(o+0x10)))
    for own,n,t,p in fields(g,g.q(o+0x10)):
        if own in stop: break
        if t.endswith('Property') and re.search(rx,n,re.I): print('  %-28s %-42s +0x%x = %s'%(own[:28],n,g.i(p+POFF),val(g,o,t,p)))
if __name__=='__main__':
    g=G()
    if sys.argv[1]=='cal':
        o=next(find(g,'^GameMode_LMS_C$'))
        for own,n,t,p in fields(g,g.q(o+0x10)):
            if n in('MaxPlayerSimBotCount','WarmupTime','DefaultPawnClass','MatchState'): print(own,n,t,[hex(x) for x in struct.unpack('<32i',g.r(p+0x28,128))])
    else:
        for o in find(g,sys.argv[1]): dump(g,o,sys.argv[2] if len(sys.argv)>2 else '.')
