import sys; from rdis import *
import bisect
cr={}
def chunks(b):
    i=bisect.bisect_left(K,b); o=[]
    while i<len(F):
        x=root(F[i][0])
        if x is None or x[0]!=b: break
        o.append(F[i][:2]); i+=1
    return o
names={0x729860:'Free',0x7058d0:'Printf',0x13264d0:'ResizeStr',0x1271570:'ResizeStr2',0x2bc46c8:'memcpy',0x1326100:'StrAlloc',0x1700dc0:'LoadMap',0x16ee6a0:'Browse',0x890370:'LoadPackage'}
def show(b):
    print('\n=====',hex(b),[ (hex(x),hex(y)) for x,y in chunks(b)])
    for lo,hi in chunks(b):
        for i in md.disasm(d[off(lo):off(hi)],lo):
            t=i.op_str; m=re.search(r'\[rip ([+-]) (0x[0-9a-f]+|\d+)\]',t); c=''
            if m:
                v=i.address+i.size+int(m.group(2),0)*(1 if m.group(1)=='+' else -1); t=t.replace(m.group(),'['+hex(v)+']'); c=s(v) or ''; c=c and '; '+c[:140]
            if i.mnemonic in('call','jmp') and t.startswith('0x') and int(t,16) in names: c=names[int(t,16)]
            if i.mnemonic=='nop' or i.mnemonic=='int3': continue
            print(hex(i.address)[2:],i.mnemonic,t,c)
if __name__=='__main__':
    for a in sys.argv[1:]:
        r=root(int(a,16))
        if r: show(r[0])
        else: print("\n===== leaf",a); dis(int(a,16),int(a,16)+0x30)
