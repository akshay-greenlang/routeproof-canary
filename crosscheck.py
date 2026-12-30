"""Repeatable differential check on small invented examples. No I/O beyond stdout.
An arithmetic reference evaluates address ranges; canary uses subnet_of().
The reference was developed alongside the model and is not independent validation.
"""
from canary import classify, normal, ip_network, V, I, N, STATES, digest
import random
from collections import Counter
def alternative(route,raw):
    r,a=route
    n=ip_network(r)
    width=n.max_prefixlen
    base=int(n.network_address)
    end=base+(1<<(width-n.prefixlen))
    matches=0;covered=0
    for p,m,b in raw:
        v=ip_network(p)
        if v.version!=n.version:continue
        first=int(v.network_address)
        last=first+(1<<(width-v.prefixlen))
        if first<=base and end<=last:
            covered+=1
            matches+=int(a!=0 and b==a and n.prefixlen<=m)
    return V if matches else I if covered else N

def generate(rng,version):
    root=ip_network('192.0.2.0/24' if version==4 else '2001:db8::/32')
    subnet=list(root.subnets(prefixlen_diff=4))[rng.randrange(16)]
    a=rng.choice((64496,64497,64498))
    route=(str(subnet),a)
    raw=[('2001:db8:ff::/48',48,64510) if version==4 else ('203.0.113.0/24',24,64510)]
    for _ in range(rng.randrange(0,9)):
        extra=rng.randrange(5)
        p=list(root.subnets(prefixlen_diff=extra))[rng.randrange(1<<extra)] if extra else root
        m=rng.randint(p.prefixlen,root.prefixlen+5)
        raw.append((str(p),m,rng.choice((a,64496,64497,64498,0))))
    return route,raw

def check():
    rng=random.Random(20261230)
    rows=[]
    for version in (4,6):
        for _ in range(512):
            route,raw=generate(rng,version)
            x=classify(route,normal(raw))[0]
            y=alternative(route,raw)
            rows.append((version,x,y))
    for f in (4,6):
        sample=[r for r in rows if r[0]==f]
        print('IPv'+str(f),len(sample),'expected',dict(sorted(Counter(r[2] for r in sample).items())),
              'agreements',sum(x==y for v,x,y in sample))
    print('Output digest',digest(rows))
    if any(x!=y for v,x,y in rows):raise SystemExit(1)
if __name__=='__main__':check()
