import json,os,hashlib,time,urllib.request,urllib.error
CACHE='/tmp/zx/cache'; os.makedirs(CACHE,exist_ok=True)
def key_for(*parts):
    h=hashlib.sha256('|'.join(str(p) for p in parts).encode()).hexdigest()[:32]
    return h
def cached(provider,chunk_id,model,prompt_version):
    p=os.path.join(CACHE,provider,'%s_%s_%s.json'%(chunk_id,model.replace('/','_'),prompt_version))
    if os.path.exists(p):
        return json.load(open(p))
    return None
def store(provider,chunk_id,model,prompt_version,payload):
    d=os.path.join(CACHE,provider); os.makedirs(d,exist_ok=True)
    p=os.path.join(d,'%s_%s_%s.json'%(chunk_id,model.replace('/','_'),prompt_version))
    json.dump(payload,open(p,'w'),indent=1)
def _post(url,body,headers,timeout=120):
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers=headers,method='POST')
    with urllib.request.urlopen(req,timeout=timeout) as r:
        return json.loads(r.read().decode())
def gemini(prompt,model='gemini-2.0-flash'):
    k=os.environ.get('GEMINI_API_KEY')
    if not k: raise RuntimeError('NO_KEY:GEMINI_API_KEY')
    url='https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s'%(model,k)
    body={'contents':[{'parts':[{'text':prompt}]}],'generationConfig':{'temperature':0,'responseMimeType':'application/json'}}
    r=_post(url,body,{'Content-Type':'application/json'})
    return r['candidates'][0]['content']['parts'][0]['text']
def groq(prompt,model='llama-3.3-70b-versatile'):
    k=os.environ.get('GROQ_API_KEY')
    if not k: raise RuntimeError('NO_KEY:GROQ_API_KEY')
    body={'model':model,'temperature':0,'messages':[{'role':'user','content':prompt}],'response_format':{'type':'json_object'}}
    r=_post('https://api.groq.com/openai/v1/chat/completions',body,{'Content-Type':'application/json','Authorization':'Bearer '+k})
    return r['choices'][0]['message']['content']
PROVIDERS={'gemini':gemini,'groq':groq}
def call_with_backoff(provider,prompt,attempts=3):
    for i in range(attempts):
        try:
            return PROVIDERS[provider](prompt)
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503):
                time.sleep(min(60,2**(i+2)))
                continue
            raise
    raise RuntimeError('QUOTA:%s'%provider)
