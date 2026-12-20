import sys; sys.path.insert(0,'.')
from model import *
def e1(a,b):
    s=F(0)
    for x,y in zip(a,b): s=rne32(s+rne32(x*y))
    return s
best=(0,)
for nb in (16,32,48,64,80,96):
  for fa in (0,64,127):
    for db in range(0,19):
      for fs in (127,126,120,64):
        A=[(0,127,fa)]*nb+[(0,112,fs)]*(128-nb); B=[(0,127,0)]*nb+[(0,127-db,127)]*(128-nb)
        a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
        St,_,_=fixed48(A,B); S=sum(x*y for x,y in zip(a,b))
        if St!=S: continue
        y=rne32(St); z=e1(a,b); r=abs(y-z)/(F(1,2**16)*max(map(abs,a))*max(map(abs,b)))
        if r>best[0]: best=(r,nb,fa,db,fs)
print(float(best[0]),best[1:])
