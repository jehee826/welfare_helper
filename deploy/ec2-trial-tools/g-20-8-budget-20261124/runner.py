"""검색과 근거 배분을 포착하고 답변 생성은 대역으로 차단한다."""
import dataclasses,hashlib,json,os
from pathlib import Path
from unittest.mock import patch

OUT=Path('/results')
def conv(v):
    if dataclasses.is_dataclass(v): return dataclasses.asdict(v)
    if isinstance(v,set): return sorted(v)
    if hasattr(v,'tolist'): return v.tolist()
    if hasattr(v,'isoformat'): return v.isoformat()
    raise TypeError(type(v).__name__)
def save(name,value):
    final=OUT/name
    if final.exists(): raise FileExistsError(name)
    temp=OUT/(name+'.partial')
    with temp.open('x',encoding='utf8') as f: json.dump(value,f,ensure_ascii=False,default=conv);f.flush();os.fsync(f.fileno())
    os.link(temp,final);os.unlink(temp);fd=os.open(OUT,os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)
def canonical(v): return hashlib.sha256(json.dumps(v,default=conv,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def digest(v): return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
from BackEnd.core.settings import Settings
Settings.model_config['env_file']=None
from BackEnd.main import get_chat_service,get_settings,ChatRequest
from BackEnd.documents import qa,context,contacts
from BackEnd.rag.ollama import OllamaClient
from BackEnd.core.execution import inference_request
expected={'context':'42cdc8e8334c91e90d30268b8b1808455f3e8f1bd610a6c96f2a8676028cf8b1','qa':'7523832141dd55f0b158a8bf1c0b719838997ad795e38b1b49e4ad27d5d08aac','contacts':'f29427963cbdece2ef2884e24552f78cd6f47643fff57cbd2b882cd64bafeb8c'}
for n,module in [('context',context),('qa',qa),('contacts',contacts)]:
    path=Path(module.__file__).resolve();assert str(path)=='/work/BackEnd/documents/'+n+'.py' and hashlib.sha256(path.read_bytes()).hexdigest()==expected[n]

import gzip
with gzip.open('/input/input.json.gz','rt',encoding='utf8') as f:bundle=json.load(f)
service=get_chat_service();repo=service.repo;settings=get_settings();llm=service.llm
assert not repo.document_scope and not repo.include_local_documents and settings.documents_enabled and settings.referral_records_enabled
assert (service.min_similarity,service.dense_k,service.keyword_k,service.top_n,service.core_k)==(.52,30,30,20,8)
assert settings.llm_num_ctx==30000 and settings.llm_num_predict==10000 and settings.core_evidence_k==8
assert hashlib.sha256(Path('/work/BackEnd/core/settings.py').read_bytes()).hexdigest()=='e213bd9572d3182324cf39b37bdf8f0893442436e64f618a46ef720452894c80'
assert any(getattr(m,'max_length',None)==6 for m in qa.WelfareAnswer.model_fields['source_ids'].metadata)
assert settings.ollama_llm=='qwen3:30b-a3b-instruct-2507-q4_K_M' and settings.ollama_embed=='bge-m3' and llm.embed_cpu_only
original_connect=repo._connect
def readonly():
    conn=original_connect();conn.set_session(readonly=True);return conn
repo._connect=readonly
original_snapshot=repo.snapshot;fixed=original_snapshot();assert canonical(fixed)==bundle['snapshot_canonical_sha'] and fixed.stamp==bundle['snapshot_stamp'] and len(fixed.chunks)==921
def guard():
    snap=original_snapshot();return snap.stamp==fixed.stamp and canonical(snap)==bundle['snapshot_canonical_sha'] and llm.model_digest()=='7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab' and llm.model_digest(settings.ollama_llm)=='19e422b0231392335cfc49cfd172de7034bb1aeabb08aa307cce745c60b272fe'
model_info=llm._post('/api/show',{'model':settings.ollama_llm},llm.timeout).get('model_info',{})
supported_context=min(v for k,v in model_info.items() if k.endswith('.context_length') and type(v) is int and v>0);assert supported_context>=30000
assert guard() and llm.context_limit()==30000 and llm.llm_options.get('num_predict')==10000 and llm.llm_options.get('num_ctx')==30000
assert llm.llm_options.get('temperature')==0 and llm.llm_options.get('num_thread')==8
assert (service.reranker.model,service.reranker.revision,service.reranker.max_length,service.reranker.threads)==('onnx-community/bge-reranker-v2-m3-ONNX','6f5ff65298512715a1e669753bc754d2bc8f367b',512,4)


import sys,httpx
case_id=sys.argv[1]
assert case_id in ['G01','G02','G03','G04','G05','G06','G07']
assert guard();assert service.top_n==20 and service.core_k==8
save('preflight.json' if os.environ.get('G_PREFLIGHT_ONLY')=='1' else case_id+'-preflight.json',{'case_id':case_id,'snapshot':fixed.stamp,'canonical':canonical(fixed),'models_match':True,'rerank_limit':service.top_n,'threshold':service.min_similarity,'dense_k':service.dense_k,'keyword_k':service.keyword_k,'core_k':service.core_k,'supported_context_length':supported_context,'effective_context':30000,'reserved_output':10000,'input_budget':20000,'actual_search':0,'actual_generation':0})
if os.environ.get('G_PREFLIGHT_ONLY')=='1':raise SystemExit(0)
raw=Path('/input/requests.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='4ae0344137c77640d64c0d2f995b4d011383e865b74b91a4dd7b665eb5d282b3'
inp=json.loads(raw);assert [c['id'] for c in inp]==['G01','G02','G03','G04','G05','G06','G07'] and all(set(c)=={'id','query'} for c in inp)
case=next(c for c in inp if c['id']==case_id)
request=ChatRequest.model_validate({'query':case['query'],'timeout_seconds':600});assert not request.history and not request.profile and not request.conversation_context
state={'embed':0,'rerank':0,'chat_stub':0,'actual_generation':0};capture={}
def chunk_view(chunk):
    return {k:getattr(chunk,k) for k in ('chunk_id','document_id','version','service_id','document_name','heading_context','text','parent_id','parent_text','start','end','source_url') if hasattr(chunk,k)}
original_context_limit=OllamaClient.context_limit
def checked_context_limit(self):
    assert self.llm_options.get('num_ctx')==30000 and self.llm_options.get('num_predict')==10000
    effective=original_context_limit(self);assert effective==30000
    capture['request_clone_context']={'effective':effective,'num_ctx':30000,'num_predict':10000}
    return effective
original_dense=repo.dense_search;original_complete=qa.complete_sources;original_fit=qa.fit_answer;original_embed=OllamaClient.embed;original_rerank=service.reranker;original_post=httpx.post;original_ollama_post=OllamaClient._post
def blocked_chat(self,system,user,*,schema=None,on_content=None,**kwargs):
    assert on_content is None and state['chat_stub']==0
    refs=schema['properties']['source_ids'];n=len(refs['items'].get('enum',[]));assert refs['maxItems']==min(6,n)
    state['chat_stub']+=1;capture['schema_limits']={'max_source_ids':refs['maxItems'],'prompt_reference_count':n};capture['chat']={'system':system,'user':user,'schema':schema,'kwargs':kwargs}
    return {'status':'no_evidence','text':'NO_EVIDENCE','source_ids':[],'contact_ids':[]}
def forbidden(*args,**kwargs):raise AssertionError('generation transport forbidden')
def safe_post(url,*args,**kwargs):
    assert not str(url).split('?',1)[0].rstrip('/').endswith(('/api/chat','/api/generate'))
    return original_post(url,*args,**kwargs)
def guarded_ollama_post(self,path,payload,*args,**kwargs):
    if path=='/api/show':
        assert payload=={'model':'qwen3:30b-a3b-instruct-2507-q4_K_M'}
    else:
        assert path=='/api/embed' and payload.get('model')=='bge-m3'
    result=original_ollama_post(self,path,payload,*args,**kwargs)
    if path=='/api/show':
        info=result.get('model_info',{});n=min(v for k,v in info.items() if k.endswith('.context_length') and type(v) is int and v>0)
        assert n==supported_context and n>=30000
        capture['request_clone_supported_context_length']=n
    return result
def counted_embed(self,*args,**kwargs):
    state['embed']+=1;assert state['embed']==1
    return original_embed(self,*args,**kwargs)
class CountReranker:
    def score_with_diagnostics(self,*args,**kwargs):
        state['rerank']+=1;assert state['rerank']==1
        return original_rerank.score_with_diagnostics(*args,**kwargs)
def traced_dense(*args,**kwargs):
    result=original_dense(*args,**kwargs)
    capture['dense_all']=[{'chunk_id':c.chunk_id,'rank':i,'score':c.score,'passes_threshold':c.score>=service.min_similarity,'in_dense_top30':i<=service.dense_k} for i,c in enumerate(result,1)]
    return result
def traced_complete(snapshot,selected,query=''):
    capture['core']=[chunk_view(c) for c in selected]
    expanded=original_complete(snapshot,selected,query)
    capture['expanded']=[chunk_view(c) for c in expanded]
    return expanded
def traced_fit(*args,**kwargs):
    capture['fit_documents_before']=args[3]
    prompt,included,fitted,omitted=original_fit(*args,**kwargs)
    capture['fit_documents_after']=included
    capture['fit_prompt']=prompt;capture['fit_context']=fitted;capture['fit_omitted']=omitted
    return prompt,included,fitted,omitted
service.reranker=CountReranker()
save(case_id+'-started.json',{'id':case_id,'max_actual_search':1,'actual_generation':0})
try:
    with patch.object(repo,'snapshot',return_value=fixed),patch.object(repo,'dense_search',side_effect=traced_dense),patch.object(qa,'complete_sources',side_effect=traced_complete),patch.object(qa,'fit_answer',side_effect=traced_fit),patch.object(OllamaClient,'context_limit',checked_context_limit),patch.object(OllamaClient,'embed',counted_embed),patch.object(OllamaClient,'chat',blocked_chat),patch.object(OllamaClient,'chat_text',forbidden),patch.object(OllamaClient,'_chat_before_deadline',forbidden),patch.object(OllamaClient,'_post',guarded_ollama_post),patch.object(httpx,'post',safe_post):
        with inference_request(None,settings.ollama_timeout,request.timeout_seconds):
            answer,trace=qa.answer_document(repo,service,request.query.strip(),**request.qa_options(),select_contacts=True)
    assert state['embed']==1 and state['rerank']<=1 and state['actual_generation']==0
    assert state['chat_stub'] in (0,1)
    if state['chat_stub']:assert capture['chat']['user']==capture['fit_prompt']
    save(case_id+'-result.json',{'case_id':case_id,'request':{'query':case['query'],'timeout_seconds':600},'trace':trace,'capture':capture,'counts':state,'stub_answer_kind':answer.get('kind')})
except Exception as exc:
    save(case_id+'-error.json',{'case_id':case_id,'error_type':type(exc).__name__,'error_code':str(exc) if type(exc).__name__=='DocumentError' else None,'counts':state});raise
match=guard();save(case_id+'-verified.json',{'match':match,'counts':state});assert match
save('completed.json',{'case_id':case_id,'counts':state})
