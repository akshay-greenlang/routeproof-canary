"""RouteProof Canary v0.1, offline educational model. Standard library only.
This deliberately has no protocol client, validator, external input or router access.
Runs on bundled synthetic objects constructed in memory. Output files go to results/.
"""
from ipaddress import ip_network
import json, hashlib, csv
from pathlib import Path

V,I,N = STATES = ('Valid','Invalid','NotFound')
ACTIONS = ['No change','Review','Indeterminate']
def serial(o):
    return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def digest(o):
    return hashlib.sha256(serial(o).encode('ascii')).hexdigest()
def normal(raw):
    if not raw:
        raise ValueError("missing or empty demonstration view")
    out=set()
    for p,m,a in raw:
        net=ip_network(p,strict=True)
        if type(m) is not int or not net.prefixlen<=m<=net.max_prefixlen:
            raise ValueError("invalid length")
        if type(a) is not int or not 0<=a<=4294967295:
            raise ValueError("invalid ASN")
        out.add((net,m,a))
    return sorted(out,key=lambda x:(x[0].version,int(x[0].network_address),x[0].prefixlen,x[1],x[2]))
def classify(route,view):
    p,a=route
    net=ip_network(p,strict=True)
    if type(a) is not int or not 0<a<=4294967295: raise ValueError("unsupported route origin")
    covers=[(s,m,b) for s,m,b in view if net.version==s.version and net.subnet_of(s)]
    matches=[x for x in covers if net.prefixlen<=x[1] and x[2]==a]
    state=V if matches else I if covers else N
    return state, [[str(n),m,b] for n,m,b in covers]
def fixture():
    # All routes are documentation prefixes, all origins are for documentation.
    blocks=['192.0.2.0/26','198.51.100.0/26','203.0.113.0/26',
            '2001:db8:1::/48','2001:db8:2::/48','2001:db8:3::/48']
    pairs=[(V,V),(V,I),(V,N),(I,V),(I,I),(I,N),(N,V),(N,I),(N,N),(V,V),(I,I),(N,N)]
    routes=[];old=[];new=[]
    for i,(s,t) in enumerate(pairs):
        net=list(ip_network(blocks[i//2]).subnets(prefixlen_diff=1))[i%2]
        a=64496+i
        routes.append((str(net),a))
        for seq,state in [(old,s),(new,t)]:
            if state!=N: seq.append((str(net),net.prefixlen,a if state==V else 64511))
    return routes,old,new
def cases():
    routes,a,b=fixture()
    return routes,{'equivalent':(a,list(reversed(a))+a[:1],True),
       'off_snapshot':(a,a+[('2001:db8:99::/48',48,64510)],True),
       'balanced':(a,b,True),'unmatched_context':(a,b,False)}
def compare(routes,a,b,aligned):
    head={'route_hash':digest(sorted(set(routes))),'baseline_raw_hash':digest(a),
          'candidate_raw_hash':digest(b),'declared_context_aligned':aligned}
    if not aligned: return {**head,'decision':ACTIONS[2],'reason':'Unmatched context','rows':[]}
    try:
        before,after=normal(a),normal(b)
        rows=[]
        for p,asn in sorted(set(routes)):
            c1,w1=classify((p,asn),before); c2,w2=classify((p,asn),after)
            rows.append({'prefix':p,'origin':asn,'before':c1,'after':c2,
                         'covering_before':w1,'covering_after':w2})
    except ValueError as e: return {**head,'decision':ACTIONS[2],'reason':str(e),'rows':[]}
    count=sum(x['before']!=x['after'] for x in rows)
    grid=[[sum(x['before']==s and x['after']==t for x in rows) for t in STATES] for s in STATES]
    return {**head,'decision':ACTIONS[int(count>0)],'vrp_set_changed':before!=after,
            'changed_pairs':count,'matrix_order':STATES,'matrix':grid,'rows':rows}
def run():
    routes,scenarios=cases()
    return {k:compare(routes,*v) for k,v in scenarios.items()}
def main():
    out=Path(__file__).resolve().parent/'results';out.mkdir(exist_ok=True)
    results=run()
    for k,report in results.items():
        print(k,report['decision'],report.get('changed_pairs','-'),digest(report)[:12])
    for name,obj in [('scenarios',cases()),('evidence',results)]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    with (out/'transitions.csv').open('w',newline='',encoding='utf-8') as f:
        wr=csv.writer(f);wr.writerow(['prefix','origin','before','after'])
        for row in results['balanced']['rows']: wr.writerow([row[k] for k in ['prefix','origin','before','after']])
    print('Deterministic report digest',digest(results))
if __name__=='__main__': main()
