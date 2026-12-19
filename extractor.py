import json,os,re,sys,hashlib
sys.path.insert(0,'/tmp/zx')
import providers as P
OUT='/tmp/zx/out'; os.makedirs(OUT,exist_ok=True)
SCHEMA=json.load(open('/tmp/zx/schema.json'))
PV='v1'
PROMPT_HEAD=("You are extracting zoning rules from one chunk of the Austin Land Development Code.\n"
 "Return JSON only, matching this schema exactly: "+json.dumps(SCHEMA['chunk_output'])+"\n"
 "Rules: "+" ".join(SCHEMA['rules_for_models'])+"\n"
 "Chunk id: {cid}\nClause id: {clause}\nBreadcrumb: {crumb}\n----\n{text}\n----\nJSON:")
def build_prompt(ch):
    return PROMPT_HEAD.format(cid=ch['chunk_id'],clause=ch['clause_id'],crumb=' > '.join(ch['breadcrumb']),text=ch['text'])
NUM=re.compile(r'(\b\d[\d,]*(?:\.\d+)?\s*(?:feet|foot|percent|%|square feet|sq ft|stories|story|dwelling units|entrances)\b)')
def stub(ch):
    """Offline deterministic extractor: crude regex over the chunk. Proves the pipeline, not the model."""
    rules=[]; text=ch['text']
    for line in text.split('\n'):
        s=line.strip()
        m=re.match(r'^\|\s*([A-Z][A-Z \-\(\)/]+):\s*\|(.+)$',s)
        if m:
            label=m.group(1).strip(); cells=[c.strip() for c in m.group(2).split('|')]
            if len(cells)>5:
                c=cells[5]
                if c and c!='—':
                    rules.append({'metric':label,'metric_key':'other','value':c.replace('%',''),'unit':'percent' if '%' in c else 'feet','clause_id':ch['clause_id'],'conditions':[],'quote':s})
            continue
        mm=re.search(r'(minimum|maximum)\s+([a-z \-]{3,40}?)\s+(?:is|of)\s+(?:the greater of\s+)?(\d[\d,]*(?:\.\d+)?)\s*(feet|foot|percent|square feet)',s,re.I)
        if mm:
            rules.append({'metric':(mm.group(1)+' '+mm.group(2)).strip(),'metric_key':'other','value':mm.group(3).replace(',',''),'unit':mm.group(4).lower(),'clause_id':ch['clause_id'],'conditions':[],'quote':s})
    return json.dumps({'chunk_id':ch['chunk_id'],'clause_id':ch['clause_id'],'rules':rules[:12]})
def normalize(raw,ch):
    try:
        d=json.loads(raw)
    except Exception:
        m=re.search(r'\{.*\}',raw,re.S)
        d=json.loads(m.group(0)) if m else {}
    out={'chunk_id':ch['chunk_id'],'clause_id':d.get('clause_id') or ch['clause_id'],'rules':[]}
    for r in (d.get('rules') or []):
        v=r.get('value')
        try: v=float(str(v).replace(',','').replace('%','')) if v not in (None,'','—') else None
        except Exception: v=None
        out['rules'].append({'metric':r.get('metric'),'metric_key':r.get('metric_key') or 'other','value':v,
            'unit':r.get('unit'),'clause_id':r.get('clause_id') or ch['clause_id'],
            'conditions':r.get('conditions') or [],'quote':r.get('quote') or ''})
    return out
def run(provider,chunks,verbose=True):
    st={'cached':0,'new':0,'failed':0,'errors':[]}
    d=os.path.join(OUT,provider); os.makedirs(d,exist_ok=True)
    for ch in chunks:
        hit=P.cached(provider,ch['chunk_id'],provider,PV)
        if hit is not None:
            st['cached']+=1
            json.dump(hit,open(os.path.join(d,ch['chunk_id']+'.json'),'w'),indent=1)
            continue
        try:
            if provider in ('stub','stub_b'):
                raw=stub(ch)
                if provider=='stub_b':
                    dd=json.loads(raw)
                    for i,r in enumerate(dd['rules']):
                        try:
                            if i%5==0 and r.get('value'): r['value']=str(float(str(r['value']).replace(',',''))+1)
                        except Exception: pass
                        if i%7==0: r['clause_id']=r['clause_id']+'('+str(i)+')'
                        if i%11==0: r['quote']=r['quote']+' (paraphrased)'
                    raw=json.dumps(dd)
            else: raw=P.call_with_backoff(provider,build_prompt(ch))
        except Exception as e:
            st['failed']+=1; st['errors'].append({'chunk':ch['chunk_id'],'error':str(e)[:120]})
            continue
        norm=normalize(raw,ch)
        P.store(provider,ch['chunk_id'],provider,PV,{'raw':raw,'norm':norm})
        json.dump(norm,open(os.path.join(d,ch['chunk_id']+'.json'),'w'),indent=1)
        st['new']+=1
    if verbose: print(provider,st['cached'],'cached',st['new'],'new',st['failed'],'failed')
    return st
if __name__=='__main__':
    chunks=json.load(open('/tmp/mun/chunks.json'))['chunks']
    prov=sys.argv[1] if len(sys.argv)>1 else 'stub'
    st=run(prov,chunks)
    json.dump(st,open('/tmp/zx/status_%s.json'%prov,'w'),indent=1)
