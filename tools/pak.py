import struct,sys,glob,os,zlib,re
def index(p):
    f=open(p,'rb'); f.seek(-44,2); m,v,o,s=struct.unpack('<IIqq',f.read(24)); f.seek(o); d=f.read(s); pos=0
    def rs():
        nonlocal pos
        n=struct.unpack_from('<i',d,pos)[0]; pos+=4
        if n<0: r=d[pos:pos-2*n].decode('utf-16le'); pos+=-2*n
        else: r=d[pos:pos+n].decode('latin1'); pos+=n
        return r.rstrip('\0')
    mount=rs(); cnt=struct.unpack_from('<i',d,pos)[0]; pos+=4; out={}
    for _ in range(cnt):
        n=rs(); off,sz,us,cm=struct.unpack_from('<qqqi',d,pos); pos+=28+20; bl=[]
        if cm:
            c=struct.unpack_from('<i',d,pos)[0]; pos+=4
            for i in range(c): bl.append(struct.unpack_from('<qq',d,pos)); pos+=16
        enc,bs=struct.unpack_from('<Bi',d,pos); pos+=5
        out[mount.replace('../../../','')+n]=(off,sz,us,cm,bl,enc,bs)
    return out
def read(p,e):
    off,sz,us,cm,bl,enc,bs=e; f=open(p,'rb')
    if enc: raise Exception('encrypted')
    if not cm: f.seek(off+53); return f.read(sz)
    r=b''
    for a,b in bl: f.seek(a); r+=zlib.decompress(f.read(b-a))
    return r
if __name__=='__main__':
    pk,rx=sys.argv[1:3]; ex=sys.argv[3] if len(sys.argv)>3 else None; k=0
    for p in sorted(glob.glob(pk+'/*.pak')):
        ix=index(p)
        if not ex: print('#',os.path.basename(p),len(ix),'enc',sum(1 for e in ix.values() if e[5]))
        for n,e in ix.items():
            if re.search(rx,n,re.I):
                k+=1
                if ex:
                    t=os.path.join(ex,n); os.makedirs(os.path.dirname(t),exist_ok=True); open(t,'wb').write(read(p,e))
                else: print(e[2],n)
    print('matches',k)
