import struct,sys,glob,os
for p in sorted(glob.glob(sys.argv[1]+'/*.pak')):
    f=open(p,'rb'); f.seek(-44,2); m,v,o,s=struct.unpack('<IIqq',f.read(24))
    print('#',os.path.basename(p),hex(m),'v',v,'index',o,s)
