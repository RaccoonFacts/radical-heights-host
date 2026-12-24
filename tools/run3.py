from two import *
s=launch(dll='mod/core.dll'); t0=time.time(); T=int(sys.argv[1]) if len(sys.argv)>1 else 90
while time.time()-t0<T:
    time.sleep(15); s=Two(s.pid); w,ac=world(s); print(int(time.time()-t0),collections.Counter(s.cls(a) for a in ac if a and re.search('Enforcer|PlayerSim|PlayerCont',s.cls(a))))
