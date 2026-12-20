import sys; sys.path.insert(0, '.')
from model import *
random.seed(12345)
def rand_bf16(emax, spread, pzero=0.1, psub=0.05):
    r = random.random()
    s = random.randint(0,1)
    if r < pzero: return (s, 0, 0)
    if r < pzero+psub: return (s, 0, random.randint(1,127))
    e = max(1, min(254, emax - random.choice([0,0,1,2,random.randint(0,spread)])))
    return (s, e, random.choice([0,127,random.randint(0,127)]))
BND = F(1,2**15) + F(1,2**18)
nexact=0; worst=F(0); fails=[]; n=0; nwb5=0; ninf=0
for it in range(40000):
    K = random.choice([1,2,3,7,16,64,127,128, random.randint(1,128)])
    emaxA = random.choice([1,2,10,127,200,254, random.randint(1,254)])
    emaxB = random.choice([1,2,10,127,200,254, random.randint(1,254)])
    spA = random.choice([0,15,16,22,23,30,260]); spB = random.choice([0,9,10,18,19,26,27,260])
    same = random.random()<0.5
    A = [rand_bf16(emaxA, spA) for _ in range(K)]; B = [rand_bf16(emaxB, spB) for _ in range(K)]
    if same:
        A = [(0,x[1],x[2]) for x in A]; B=[(0,x[1],x[2]) for x in B]
    a = [bf16_val(*x) for x in A]; b = [bf16_val(*x) for x in B]
    S = sum(x*y for x,y in zip(a,b))
    St, eam, ebm = fixed48(A,B)
    As = max(abs(x) for x in a); Bs = max(abs(x) for x in b)
    # WB-1
    cond = all((x==0) or (eam - fields(*t)[1] <= 15) for x,t in zip(a,A)) and all((x==0) or (ebm - fields(*t)[1] <= 18) for x,t in zip(b,B))
    if cond:
        nexact+=1
        if St != S: fails.append(('WB1',A,B))
    if As==0 or Bs==0:
        if not (St==0 and S==0): fails.append(('WB1zero',A,B))
    # WB-2
    err = abs(St-S)
    if As*Bs>0:
        if err > BND*As*Bs: fails.append(('WB2',A,B,float(err/(BND*As*Bs))))
        worst = max(worst, err/(BND*As*Bs))
    elif err!=0: fails.append(('WB2z',))
    # WB-4/5
    y = rne32(St)
    thr = F(2)**128 - F(2)**103
    if abs(St) >= thr:
        ninf+=1
        if y not in (float('inf'), -float('inf')): fails.append(('WB4inf',))
    else:
        if isinstance(y,float): fails.append(('WB4fin',))
        e4 = abs(y-St)
        if abs(St) >= F(2)**-126:
            if e4 > F(1,2**24)*abs(St): fails.append(('WB4n',))
        else:
            if e4 > F(1,2**150): fails.append(('WB4s',))
        if abs(y-S) > BND*As*Bs + max(F(1,2**24)*abs(St), F(1,2**150)): fails.append(('WB5',))
        nwb5+=1
print('cases',it+1,'exact-cond',nexact,'inf',ninf,'wb5',nwb5,'worst WB2 ratio',float(worst),'fails',len(fails), fails[:3])
