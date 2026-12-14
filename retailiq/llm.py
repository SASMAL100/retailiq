
import os,time,httpx
def name():
    if os.getenv("RIQ_API_KEY") or os.getenv("GROQ_API_KEY"):return os.getenv("RIQ_MODEL","llama-3.3-70b-versatile")
    if os.getenv("ANTHROPIC_API_KEY"):return os.getenv("RIQ_MODEL","claude-sonnet-4-6")
def _ask(s,u,n=700):
    k=os.getenv("RIQ_API_KEY") or os.getenv("GROQ_API_KEY")
    if k:
        for i in range(30):
            try:r=httpx.post(os.getenv("RIQ_BASE_URL","https://api.groq.com/openai/v1")+"/chat/completions",headers={"Authorization":"Bearer "+k},json={"model":name(),"max_tokens":n+int(os.getenv("RIQ_EXTRA","0")),"temperature":0,**({"reasoning_effort":os.getenv("RIQ_EFFORT")} if os.getenv("RIQ_EFFORT") else {}),"messages":[{"role":"system","content":s},{"role":"user","content":u}]},timeout=float(os.getenv('RIQ_TIMEOUT','60')))
            except httpx.TransportError:time.sleep(5*(i+1));continue
            if r.status_code in (429,500,502,503,504):time.sleep(min(10*(i+1),60));continue
            r.raise_for_status();time.sleep(float(os.getenv("RIQ_DELAY","0")));return r.json()["choices"][0]["message"].get("content") or ""
        raise RuntimeError("rate limited: wait a few minutes and re-run")
    k=os.getenv("ANTHROPIC_API_KEY")
    if not k:return None
    import anthropic
    r=anthropic.Anthropic(api_key=k).messages.create(model=name(),max_tokens=n,system=s,messages=[{"role":"user","content":u}])
    return r.content[0].text

import json,hashlib
def ask(s,u,n=700):
    f=".llm_cache.json"
    try:c=json.load(open(f))
    except Exception:c={}
    h=hashlib.md5((str(name())+s+u).encode()).hexdigest()
    if h in c:return c[h]
    t=_ask(s,u,n)
    if t:c[h]=t;json.dump(c,open(f,"w"))
    return t
