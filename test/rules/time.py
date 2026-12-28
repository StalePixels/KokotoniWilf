#!/usr/bin/env python3
"""How long each phase takes, in frames, for the original and for the rules.
time.sh runs it on the output of compare -t."""
import math
import sys
from collections import Counter
runs=[]
for l in open(sys.argv[1]):
    v=l.split()
    if v[0]=='T':
        if v[3]=='0':runs.append(({},{}))
        runs[-1][0][int(v[3])]=int(v[1])
    elif v[0]=='F':runs[-1][1][int(v[1])]=[int(x) for x in v[2:] if x!='|']
c=Counter();a=b=n=0
for T,F in runs:
    for k,f in F.items():
        if k+2 in T and k>2 and k+1 in F and T[k+2]<1.5e6 and f[1]==1:
            t=math.ceil(T[k+2]/69888);c[(f[0],f[-1]-t)]+=1;a+=t;b+=f[-1];n+=1
for (p, d), v in sorted(c.items()):
    print('phase %d, %+d frames: %d times' % (p, d, v))
print('original %d frames, ours %d, the same in %.1f%% of the phases' % (a, b, 100.0 * sum(v for (p, d), v in c.items() if d == 0) / n))
