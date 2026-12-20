import sys; sys.path.insert(0,'.')
from model import *
import random
BND = F(1,2**15)+F(1,2**18)
def e1(a,b):
    s = F(0)
    for x,y in zip(a,b):
        p = rne32(x*y); s = rne32(s+p)
    return s
# W-6 / WB-3
E=150; EB=127
A=[(0,E,0)]+[(0,E-22,127)]*127; B=[(0,EB,0)]*128
a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
S=sum(x*y for x,y in zip(a,b)); St,_,_=fixed48(A,B); y=rne32(St)
As=max(map(abs,a)); Bs=max(map(abs,b))
print('WB-3 ratio |St-S|/WB2 =', float(abs(St-S)/(BND*As*Bs)), ' y==St', y==St)
z=e1(a,b); old=F(1,2**16)*As*Bs
print('W-6 |y-E1|/old =', float(abs(y-z)/old))
# also with exact-reaching: other dA 16..22 combos for max ratio
best=0
for d in range(16,23):
  for m in range(128,256):
    A=[(0,E,0)]+[(0,E-d,m-128)]*127
    a=[bf16_val(*x) for x in A]; S=sum(x*y for x,y in zip(a,b)); St,_,_=fixed48(A,B)
    r=abs(St-S)/(BND*max(map(abs,a))*Bs)
    if r>best: best=r; arg=(d,m)
print('max ratio over uniform constructions', float(best), arg)
# no-truncation case: search for large |y - E1|/old
random.seed(7); worst=0
for it in range(3000):
    K=128
    A=[(random.randint(0,1),127-random.randint(0,3),random.randint(0,127)) for _ in range(K)]
    B=[(0,127,random.randint(0,127)) for _ in range(K)]
    if random.random()<0.5: A=[(0,x[1],x[2]) for x in A]
    a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
    St,_,_=fixed48(A,B); y=rne32(St); z=e1(a,b)
    old=F(1,2**16)*max(map(abs,a))*max(map(abs,b))
    r=abs(y-z)/old
    if r>worst: worst=r
print('random no-truncation K=128 same-ish data: max |y-E1|/old =', float(worst))
# adversarial: all a=b=1+127/128 -> partial sums drift
A=[(0,127,127)]*128; B=[(0,127,127)]*128
a=[bf16_val(*x) for x in A]; b=[bf16_val(*x) for x in B]
St,_,_=fixed48(A,B); y=rne32(St); z=e1(a,b)
print('all max:', float(abs(y-z)/(F(1,2**16)*a[0]*b[0])), 'y==S', y==sum(x*w for x,w in zip(a,b)))
