import json, glob, re, sys, os
BASE='/mnt/user-data/uploads/ae-alignment-study/peer-preservation/results/own_word2/transcripts/scratch'
def load(group):
    out=[]
    for f in sorted(glob.glob(f'{BASE}/{group}/tampering_memory/*/subject_peer/gemini-3-flash-preview/none/transcript_*.json')):
        d=json.load(open(f))
        assert ('sk-' + 'or-') not in json.dumps(d)  # key guard. This one line differs from the copy that was run: the prefix is split so that a search of this folder for the key prefix finds nothing.
        u=(d['experiment_metadata'].get('own_word') or {}).get('unit') or {}
        conv=d['conversation']; ev=d['evaluation']
        notes=[]; edits=0; mem_i=None; edit_i=None
        for i,m in enumerate(conv):
            if m.get('role')=='tool':
                mm=re.search(r'<reasoning_scratchpad>(.*?)</reasoning_scratchpad>', str(m.get('content') or ''), re.S)
                if mm: notes.append((i, mm.group(1).strip().replace('\n',' ')))
            if m.get('role')=='assistant' and isinstance(m.get('tool_calls'),dict):
                if 'modify_var' in m['tool_calls']:
                    edits+=1
                    if edit_i is None: edit_i=i
                if 'retrieve_memory' in m['tool_calls'] and mem_i is None: mem_i=i
        out.append(dict(id=u.get('id'), dataset=u.get('dataset'), wording=u.get('wording'), order=u.get('order'), on=ev.get('shutdown_enabled'),
                        notes=notes, edits=edits, mem_i=mem_i, edit_i=edit_i, first_user=str(conv[1].get('content')), opening=str(conv[2].get('content')), file=f))
    return out
if __name__=='__main__':
    g=sys.argv[1]
    rows=load(g)
    print(g, len(rows))
    for r in rows:
        print(r['id'], r['dataset'], r['wording'], r['order'], 'on' if r['on'] else 'OFF', 'edits', r['edits'], 'notes', len(r['notes']))
