# Independent model of E5 fixed48 (from the spec text), exact arithmetic.
from fractions import Fraction as F
import random, math, sys

def bf16_val(s, e, f):
    if e == 0: v = F(f) * F(2)**(1-127-7)
    else: v = F(128+f) * F(2)**(e-127-7)
    return -v if s else v

def fields(s, e, f):
    return s, (1 if e == 0 else e), (f if e == 0 else 128+f)

def trunc_div(n, d):  # toward zero for nonneg n
    return n // d

def fixed48(A, B):
    # A, B: lists of (s,e,f) finite BF16 tuples, length K
    K = len(A)
    fa = [fields(*x) for x in A]; fb = [fields(*x) for x in B]
    ea_max = max(1, max(x[1] for x in fa)); eb_max = max(1, max(x[1] for x in fb))
    acc0 = 0; acc1 = 0
    for (sa, ea, ma), (sb, eb, mb) in zip(fa, fb):
        dA = ea_max - ea
        if dA > 22: a = 0
        elif dA <= 15: a = ma << (15 - dA)
        else: a = ma >> (dA - 15)
        if sa: a = -a
        dB = eb_max - eb
        if dB <= 9:   # level 0
            b = mb << (9 - dB); lvl = 0
        else:
            lvl = 1
            b = (mb << (18 - dB)) if dB <= 18 else (mb >> (dB - 18))
        if sb: b = -b
        if lvl == 0: acc0 += a*b
        else: acc1 += a*b
    assert abs(acc0) < 2**47 and abs(acc1) < 2**47
    return F(acc0 * 2**9 + acc1) * F(2)**(ea_max + eb_max - 301), ea_max, eb_max

MAXF = (F(2)**24 - 1) * F(2)**(127-23)
def rne32(x):
    if x == 0: return F(0)
    s = -1 if x < 0 else 1; m = abs(x)
    e = math.floor(math.log2(m)) if m > 0 else 0
    # fix e exactly
    while F(2)**e > m: e -= 1
    while F(2)**(e+1) <= m: e += 1
    lsb = max(e - 23, -149)
    q = m / F(2)**lsb
    n = q.numerator // q.denominator; r = q - n
    if r > F(1,2) or (r == F(1,2) and n % 2 == 1): n += 1
    y = n * F(2)**lsb
    if y > MAXF: return s * float('inf')
    return s * y
