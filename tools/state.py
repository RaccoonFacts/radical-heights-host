from mem import *
g=G(); cc={}; cnt=collections.Counter(); found=[]
for o in g.objs():
    c=g.q(o+0x10)
    if c not in cc: cc[c]=(g.name(c),g.supers(c))
    n,sup=cc[c]
    x=g.name(o)
    if x.startswith('Default__') or n in('Class','BlueprintGeneratedClass','DynamicClass'): continue
    for w in ('GameMode','GameState','PlayerController','ShooterBotAIController','AIController','Pawn','PlayerState','GameSession','World','GameInstance','NetDriver','ShooterZone','GameData'):
        if w in sup or w==n: found.append((w,n,o)); break
    else:
        if re.search('GameData|LastManStanding|PlayerSim',n): found.append(('~',n,o))
    cnt[n]+=1
print('objects',sum(cnt.values()),'base',hex(g.base))
gp=collections.defaultdict(list)
for w,n,o in found: gp[(w,n)].append(o)
for (w,n),l in sorted(gp.items()): print(w,'|',n,len(l),[(hex(o),g.path(o)[:90]) for o in l[:3]])
for w,n,o in found:
    if w=='GameMode': print('GM',n,cc[g.q(o+0x10)][1],'MatchState',g.nm(g.i(o+0x3b0)),'bots',g.i(o+0x568))
