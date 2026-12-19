#!/usr/bin/env python3
"""Offline scorer. No network, no keys. Usage: python3 score.py <gold_key.json> <pred_dir> [--chunks chunks/chunks.json]"""
import json,sys,glob,os
def same(a,b):
    try: return abs(float(a)-float(b))<1e-6
    except (TypeError,ValueError): return str(a).strip()==str(b).strip()
def main():
    key=json.load(open(sys.argv[1])); pred_dir=sys.argv[2]
    chunks_path=sys.argv[4] if len(sys.argv)>4 and sys.argv[3]=='--chunks' else os.path.join(os.path.dirname(__file__),'chunks','chunks.json')
    CH={c['chunk_id']:c for c in json.load(open(chunks_path))['chunks']}
    gold=[r for r in key['rules']]
    preds=[]
    for f in sorted(glob.glob(os.path.join(pred_dir,'*.json'))):
        d=json.load(open(f))
        cid=d.get('chunk_id','')
        if cid not in CH:
            base=cid.rstrip('abcdefghijklmnopqrstuvwxyz')
            if base in CH: d['chunk_id']=base; cid=base
        if cid in CH: preds.append(d)
    correct=0; missed=0; wrong=0; nonverbatim=0; used=set()
    for g in gold:
        cands=[(i,r) for i,r in enumerate([x for d in preds for x in d['rules']]) if r['metric_key']==g['metric_key']]
        pick=None
        for i,r in cands:
            if i in used: continue
            if r['clause_id']==g.get('clause_id'): pick=(i,r); break
        if pick is None:
            for i,r in cands:
                if i not in used: pick=(i,r); break
        if pick is None: missed+=1; continue
        i,r=pick; used.add(i)
        cid=[c for c in CH if (r.get('quote') or '').strip() in CH[c]['text']]
        verb=bool(cid)
        if not verb: nonverbatim+=1
        if g.get('value') is None and r.get('value') is None and verb: correct+=1
        elif g.get('value') is not None and r.get('value') is not None and same(g['value'],r['value']) and verb: correct+=1
        else: wrong+=1
    total=len(gold)
    print(json.dumps({'gold_rules':total,'correct':correct,'missed':missed,'wrong':wrong,'non_verbatim':nonverbatim,
                      'score':round(correct/total,3) if total else None},indent=1))
if __name__=='__main__': main()
