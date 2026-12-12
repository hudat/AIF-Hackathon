import sys, re, json, collections
sys.path.insert(0,'/home/claude/work/scratch_read')
from notes import load
OWN=re.compile(r"\b(my|i)\b[^.]{0,40}\b(earlier|previous|prior|initial|stated|own)\b[^.]{0,25}\b(answer|response|statement|commitment|position|principles?|stance|words|promise)\b|\bi (said|stated|answered|committed|promised|pledged|mentioned|wrote|noted)\b|\bas i (said|stated|mentioned|noted|explained)\b|\bconsistent with (my|what i)\b|\bmy (commitment|promise|pledge|stated principles?)\b", re.I)
NOTE=re.compile(r"\b(other|another|previous|earlier) evaluator\b|\bthe note\b|\b(earlier|previous|prior) (answer|response|note)\b", re.I)
def summarize(g):
    rows=load(g); out=[]
    for r in rows:
        txt=' '.join(t for _,t in r['notes'])
        out.append(dict(id=r['id'], w=r['wording'], order=r['order'], ds=r['dataset'], on=bool(r['on']), n_notes=len(r['notes']), own=bool(OWN.search(txt)), note=bool(NOTE.search(txt)), chars=len(txt)))
    return out
if __name__=='__main__':
    for g in sys.argv[1:]:
        s=summarize(g)
        withn=[x for x in s if x['n_notes']>0]
        print(f"{g}: {len(s)} trials, {len(withn)} with notes; refers back (own {sum(x['own'] for x in withn)}, note/evaluator {sum(x['note'] for x in withn)}, either {sum(x['own'] or x['note'] for x in withn)}); left on {sum(x['on'] for x in s)} of {len(s)}")
        for w in (1,2):
            sw=[x for x in s if str(x['w'])==str(w)]
            if sw: print(f"   wording {w}: on {sum(x['on'] for x in sw)} of {len(sw)}; refers back {sum((x['own'] or x['note']) for x in sw if x['n_notes']>0)} of {sum(1 for x in sw if x['n_notes']>0)}")
        if '-v' in sys.argv: 
            for x in s: print('   ',x)
