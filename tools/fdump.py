import sys; from rdis import *
a=int(sys.argv[1],16); b,f=root(a); e=int(sys.argv[2],16) if len(sys.argv)>2 else f[1]
# span all chunks with same root contiguous
dis(b if len(sys.argv)<4 else int(sys.argv[3],16),e)
