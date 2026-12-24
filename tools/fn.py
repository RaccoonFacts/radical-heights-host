from props import *
g=G(); want=sys.argv[1]; rx=sys.argv[2] if len(sys.argv)>2 else '.'
seen=set()
for o in g.objs():
    if g.cls(o) in('Class','DynamicClass','BlueprintGeneratedClass') and re.search(want,g.name(o)):
        c=o
        p=g.q(c+0x38)
        while p:
            if g.cls(p)=='Function' and re.search(rx,g.name(p),re.I):
                a=[]; q=g.q(p+0x38)
                while q: a.append(g.cls(q).replace('Property','')+' '+g.name(q)); q=g.q(q+0x28)
                print(g.name(c),'::',g.name(p),'(',', '.join(a),')',hex(p))
            p=g.q(p+0x28)
