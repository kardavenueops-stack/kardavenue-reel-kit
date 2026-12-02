import json
T=json.load(open('/home/claude/dvn1_work/tmap.json')); TM=T['tmap']; TOTAL=T['total']
def mp(t):
    for a,b,n in TM:
        if a-1e-3<=t<=b+1e-3: return round(n+t-a,2)
    r=min(TM,key=lambda r:min(abs(t-r[0]),abs(t-r[1]))); return round(r[2]+min(max(t,r[0]),r[1])-r[0],2)
