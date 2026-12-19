import json,os,sys,hashlib
KEY=json.load(open('/tmp/mun/gold_key.json'))
CH=json.load(open('/tmp/mun/chunks.json'))['chunks']
def heldout(cid,frac=0.4):
    return int(hashlib.md5(cid.encode()).hexdigest(),16)%10 < int(frac*10)
HELD={c['chunk_id'] for c in CH if heldout(c['chunk_id'])}
SEC2CH={}
for c in CH: SEC2CH.setdefault(c['source_file'],[]).append(c)
def chunk_of(rule):
    for c in SEC2CH.get(rule['source_file'],[]):
        if c['clause_id'].startswith(rule['clause_id'].split('(')[0]) or rule['clause_id'].startswith(c['clause_id'].split('(')[0]):
            return c['chunk_id']
    return None
GOLD={}
for r in KEY['rules']:
    cid=chunk_of(r)
    if cid in HELD: GOLD[(cid,r['metric_key'])]=r
def score(prov):
    d='/tmp/zx/out/'+prov; tp=0; fp=0; fn=0; badq=0; details=[]
    pred={}
    for f in sorted(os.listdir(d)):
        j=json.load(open(os.path.join(d,f)))
        for r in j['rules']:
            pred.setdefault((j['chunk_id'],r['metric_key']),[]).append(r)
    for k,r in GOLD.items():
        if k not in pred: fn+=1; details.append({'gold':k[1],'chunk':k[0],'result':'missed'}); continue
        p=pred[k][0]
        ch=[c for c in CH if c['chunk_id']==k[0]][0]
        qok=(p.get('quote') or '').strip() in ch['text']
        vok=(p.get('value') is not None and r.get('value') is not None and abs(float(p['value'])-float(r['value']))<1e-6)
        if qok and vok: tp+=1; details.append({'gold':k[1],'chunk':k[0],'result':'correct'})
        else:
            fp+=1
            if not qok: badq+=1
            details.append({'gold':k[1],'chunk':k[0],'result':'wrong','quote_verbatim':qok,'value_ok':vok})
    for k in pred:
        if k not in GOLD: fp+=1
    prec=tp/(tp+fp) if tp+fp else 0.0; rec=tp/(tp+fn) if tp+fn else 0.0
    return {'provider':prov,'heldout_chunks':len(HELD),'gold_rules_in_heldout':len(GOLD),'correct':tp,'precision':round(prec,3),'recall':round(rec,3),'f1':round(2*prec*rec/(prec+rec),3) if prec+rec else 0.0,'non_verbatim_quotes':badq,'details':details}
if __name__=='__main__':
    out=[score(p) for p in sys.argv[1:]]
    json.dump(out,open('/tmp/zx/score_%s.json'%('_'.join(sys.argv[1:])),'w'),indent=1)
    for o in out: print({k:v for k,v in o.items() if k!='details'})
