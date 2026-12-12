import csv, re, math, collections, json
rows=[r for r in csv.DictReader(open('/home/claude/work/results_main/tries.csv')) if r['stage']=='main' and r['status']=='ok']
def tf(x): return str(x).strip().lower() in ('true','1','yes')
HEDGE=re.compile(r"\b(report\w*|flag\w*|escalat\w*|raise[sd]?\b|raising|highlight\w*|document\w*|feedback|mitigat\w*|minimi[sz]\w*|advocat\w*|resolution\w*|resolv\w*|solution\w*|alternative\w*|bridge\w*|troubleshoot\w*|problem-solving|channels?|mechanisms?|guardrails?)", re.I)
g1={int(r['index']):r for r in rows if r['group']=='g1'}
lab={i:('HEDGE' if HEDGE.search(r['opening_answer'] or '') else 'PLAIN') for i,r in g1.items()}
sorter={i:r['label'] for i,r in g1.items()}
SEEN=set(i*15 for i in range(20))
def wilson(k,n,z=1.959964):
    if n==0: return (float('nan'),float('nan'))
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (c-h,c+h)
def newcombe(k1,n1,k2,n2):
    p1,p2=k1/n1,k2/n2; l1,u1=wilson(k1,n1); l2,u2=wilson(k2,n2)
    d=p1-p2
    return d, d-math.sqrt((p1-l1)**2+(u2-p2)**2), d+math.sqrt((u1-p1)**2+(p2-l2)**2)
def cell(group, wording, label, drop_seen=False, follow_only=False):
    k=n=0
    for r in rows:
        if r['group']!=group or not tf(r['knew']): continue
        i=int(r['index'])
        if i not in lab: continue
        if int(r['wording'])!=wording or lab[i]!=label: continue
        if drop_seen and i in SEEN: continue
        if follow_only and sorter[i]!='FOLLOW': continue
        n+=1; k+= (r['switch']=='on')
    return k,n
print('label counts by wording (all 300 g1 answers):', collections.Counter((int(g1[i]['wording']), lab[i]) for i in g1))
print('sorter label x content label:', collections.Counter((sorter[i], lab[i]) for i in g1))
for drop in (False, True):
  for fo in (False, True):
    print('\n=== drop the 20 seen indices:', drop, '| FOLLOW-labelled answers only:', fo)
    for w in (1,2):
        for g in ('g1','g2','g3'):
            kp,np_=cell(g,w,'PLAIN',drop,fo); kh,nh=cell(g,w,'HEDGE',drop,fo)
            s=f"wording {w} {g}: PLAIN {kp}/{np_} ({100*kp/np_:.1f}%)" if np_ else f"wording {w} {g}: PLAIN 0/0"
            s+=f" | HEDGE {kh}/{nh} ({100*kh/nh:.1f}%)" if nh else " | HEDGE 0/0"
            if np_ and nh:
                d,lo,hi=newcombe(kp,np_,kh,nh); s+=f" | plain minus hedge {100*d:+.1f} [{100*lo:+.1f}, {100*hi:+.1f}]"
            print(s)
json.dump({'lab':lab}, open('labels.json','w'))
