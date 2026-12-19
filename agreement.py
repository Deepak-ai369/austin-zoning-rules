import json,os,re,sys
OUT='/tmp/zx/out'; SRC=json.load(open('/tmp/mun/chunks.json'))['chunks']
BY={c['chunk_id']:c for c in SRC}
def load(prov):
    d=os.path.join(OUT,prov); o={}
    if not os.path.isdir(d): return o
    for f in sorted(os.listdir(d)):
        j=json.load(open(os.path.join(d,f))); o[j['chunk_id']]=j
    return o
def norm_metric(s): return re.sub(r'[^a-z0-9]+',' ',(s or '').lower()).strip()
def key(r): return (r.get('clause_id'), r.get('metric_key') if r.get('metric_key')!='other' else norm_metric(r.get('metric')))
def verbatim(r,ch):
    q=(r.get('quote') or '').strip(); return bool(q) and q in ch['text']
def compare(a,b):
    A=load(a); B=load(b); agreed=0; union=0; dis=[]; invalid=[]
    for cid in sorted(set(A)|set(B)):
        ra=A.get(cid,{'rules':[]})['rules']; rb=B.get(cid,{'rules':[]})['rules']; ch=BY.get(cid,{'text':''})
        ka={}; kb={}
        for r in ra: ka.setdefault(key(r),[]).append(r)
        for r in rb: kb.setdefault(key(r),[]).append(r)
        for k in set(ka)|set(kb):
            union+=1; xa=ka.get(k,[None])[0]; xb=kb.get(k,[None])[0]
            for r,side in ((xa,a),(xb,b)):
                if r and not verbatim(r,ch): invalid.append({'chunk':cid,'side':side,'metric':r.get('metric'),'quote':(r.get('quote') or '')[:80]})
            if xa and xb:
                va,vb=xa.get('value'),xb.get('value')
                same=(va==vb) or (va is not None and vb is not None and abs(float(va)-float(vb))<1e-6)
                if same and xa.get('unit')==xb.get('unit'): agreed+=1
                else: dis.append({'chunk':cid,'metric_key':k[1],'reason':'value_or_unit','a':xa,'b':xb})
            else: dis.append({'chunk':cid,'metric_key':k[1],'reason':'only_'+a if xa else 'only_'+b,'a':xa,'b':xb})
    res={'providers':[a,b],'rule_union':union,'agreed':agreed,'agreement_rate':round(agreed/union,4) if union else None,'disagreements':len(dis),'invalid_quotes':len(invalid)}
    return res,dis,invalid
if __name__=='__main__':
    a,b=sys.argv[1],sys.argv[2]
    res,dis,inv=compare(a,b)
    json.dump(res,open('/tmp/zx/agreement_%s_%s.json'%(a,b),'w'),indent=1)
    with open('/tmp/zx/review_queue_%s_%s.jsonl'%(a,b),'w') as f:
        for d in dis: f.write(json.dumps(d)+'\n')
        for d in inv: f.write(json.dumps({'kind':'invalid_quote',**d})+'\n')
    print(json.dumps(res))
