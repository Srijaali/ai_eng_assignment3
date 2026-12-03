"""Controlled failure tests: mocked LLM/session, never presented as live inference."""
import copy
import json
from types import SimpleNamespace as NS
import pytest
from client.agent import execute_action, grounded_final, run_agent, validate_action, one_shot

SCHEMA={'type':'object','properties':{'query':{'type':'string'},'top_k':{'type':'integer','minimum':1,'maximum':7}},'required':['query']}
TOOLS=[NS(name='search',description='Find cafe evidence',input_schema=SCHEMA)]
TEXT='[1] source: faq.txt (distance: 0.2)\nDogs are welcome on the small terrace.'

class Session:
    def __init__(self,text=TEXT,error=False,throws=False): self.text=text; self.error=error; self.throws=throws; self.calls=[]
    async def call_tool(self,name,args):
        self.calls.append((name,args))
        if self.throws: raise RuntimeError('controlled MCP failure')
        return NS(is_error=self.error,content=[NS(type='text',text=self.text)] if self.text is not None else [])

def action(name='search',args=None):
    return {'message':{'role':'assistant','content':'','tool_calls':[{'function':{'name':name,'arguments':args if args is not None else {'query':'dogs'}}}]}}

def final():
    return {'message':{'role':'assistant','content':json.dumps({'evidence':[{'source':'faq.txt','quote':'Dogs are welcome on the small terrace.'}],'unavailable':[]})}}

class ScriptedLLM:
    def __init__(self,responses): self.responses=iter(responses); self.histories=[]
    async def __call__(self,messages,tools):
        self.histories.append(copy.deepcopy(messages))
        response=next(self.responses)
        if isinstance(response,Exception): raise response
        return response

@pytest.mark.parametrize('name,args',[
 ('bad',{}),('search','{'),('search',{}),('search',{'query':3}),
 ('search',{'query':'x','top_k':True}),('search',{'query':'x','top_k':0}),
 ('search',{'query':'x','top_k':8}),('search',{'query':'x','extra':1}),
 ('search',{'query':'  '}),('search',[]),
])
def test_invalid_action(name,args):
    with pytest.raises(Exception): validate_action(name,args,{'search':SCHEMA})

@pytest.mark.asyncio
@pytest.mark.parametrize('session',[Session(text=''),Session(text=None),Session(text='[]'),Session(error=True),Session(throws=True)])
async def test_mcp_errors_and_empty(session):
    result=await execute_action(session,'search',{'query':'x'},{'search':SCHEMA},set(),{})
    assert result['ok'] is False

@pytest.mark.asyncio
async def test_duplicate_not_executed_twice():
    session=Session(); seen=set(); sources={}
    assert (await execute_action(session,'search',{'query':'dogs'},{'search':SCHEMA},seen,sources))['ok']
    assert not (await execute_action(session,'search',{'query':'dogs'},{'search':SCHEMA},seen,sources))['ok']
    assert len(session.calls)==1

@pytest.mark.asyncio
async def test_history_multiple_iterations_and_stop():
    llm=ScriptedLLM([action(),action(args={'query':'terrace'}),final()])
    result=await run_agent(Session(),TOOLS,'Question',llm)
    assert result['iterations']==3 and result['stopping_condition']=='final'
    assert len(llm.histories[2])==6
    assert llm.histories[2][-1]['role']=='tool'
    assert llm.histories[2][-1]['tool_name']=='search'

@pytest.mark.asyncio
async def test_premature_final_repaired():
    llm=ScriptedLLM([final(),action(),final()])
    result=await run_agent(Session(),TOOLS,'Question',llm)
    assert result['iterations']==3 and 'Premature final' in result['trace'][0]['error']
    assert result['stopping_condition']=='final'

@pytest.mark.asyncio
async def test_max_steps():
    result=await run_agent(Session(),TOOLS,'Question',ScriptedLLM([action()]),max_steps=1)
    assert result['stopping_condition']=='max_steps'
    assert 'could not obtain enough verified evidence' in result['answer']

@pytest.mark.asyncio
async def test_llm_failure():
    result=await run_agent(Session(),TOOLS,'Question',ScriptedLLM([RuntimeError('controlled LLM failure')]))
    assert result['stopping_condition']=='llm_failure'

@pytest.mark.asyncio
async def test_repeated_errors_stop():
    result=await run_agent(Session(),TOOLS,'Question',ScriptedLLM([action('bad')]*3))
    assert result['stopping_condition']=='repeated_errors'

@pytest.mark.asyncio
async def test_multiple_requested_actions_deferred_and_matched():
    response=action(); response['message']['tool_calls'].append(action(args={'query':'food'})['message']['tool_calls'][0])
    session=Session(); result=await run_agent(session,TOOLS,'Question',ScriptedLLM([response,action(args={'query':'food'}),final()]))
    assert len(session.calls)==2
    tool_messages=[m for m in result['history'] if m['role']=='tool']
    assert len(tool_messages)==3 and 'Deferred' in tool_messages[1]['content']

def test_hallucinated_quote_and_wrong_source_rejected():
    for source,quote in [('faq.txt','Cats are welcome on the terrace.'),('menu_food.txt','Dogs are welcome on the small terrace.')]:
        with pytest.raises(ValueError):
            grounded_final(json.dumps({'evidence':[{'source':source,'quote':quote}],'unavailable':[]}),{'faq.txt':[TEXT]})

@pytest.mark.asyncio
async def test_one_shot_exactly_one_action():
    session=Session(); result=await one_shot(session,TOOLS,'dogs?',ScriptedLLM([action(),final()]))
    assert len(session.calls)==1 and result['status']=='final'

@pytest.mark.asyncio
async def test_malformed_llm_call_structure():
    bad={'message':{'role':'assistant','tool_calls':[{'function':None}]}}
    result=await run_agent(Session(),TOOLS,'Question',ScriptedLLM([bad]))
    assert result['stopping_condition']=='llm_failure'


def test_default_arguments_are_canonicalized():
    schema=copy.deepcopy(SCHEMA); schema['properties']['top_k']['default']=5
    assert validate_action('search',{'query':'dogs'},{'search':schema})==validate_action('search',{'query':'dogs','top_k':5},{'search':schema})

@pytest.mark.asyncio
async def test_timeout_observation(monkeypatch):
    import client.agent as module
    async def timeout(coro,timeout):
        coro.close()
        raise TimeoutError('controlled timeout')
    monkeypatch.setattr(module.asyncio,'wait_for',timeout)
    result=await execute_action(Session(),'search',{'query':'dogs'},{'search':SCHEMA},set(),{})
    assert not result['ok'] and 'TimeoutError' in result['error']

@pytest.mark.asyncio
async def test_final_rejected_when_requested_actions_still_deferred():
    response=action(); response['message']['tool_calls'].append(action(args={'query':'food'})['message']['tool_calls'][0])
    result=await run_agent(Session(),TOOLS,'Question',ScriptedLLM([response,final(),action(args={'query':'food'}),final()]))
    assert result['iterations']==4 and result['stopping_condition']=='final'
    assert 'previously requested but deferred' in result['trace'][1]['error']

@pytest.mark.asyncio
async def test_planning_failure_safe_stop():
    async def plan(question): raise RuntimeError('controlled planning failure')
    result=await run_agent(Session(),TOOLS,'question',ScriptedLLM([]),plan_question=plan)
    assert result['stopping_condition']=='planning_failure' and result['iterations']==0


def test_food_safety_context_has_separate_allergen_provenance():
    from server.config import CONFIG
    from server.retrieval import section_chunks
    from client.agent import remember_sources, observation_message
    chunk=section_chunks(CONFIG['documents_path']/'menu_food.txt')[0]
    record={'metadata':chunk['metadata'],'text':chunk['text']}
    raw=json.dumps([record]); sources={}
    remember_sources('search_chunks',{},raw,sources)
    quote='we cannot describe any item as free from traces of the things listed above.'
    obj={'evidence':[{'source':'allergens.txt','quote':quote}],'unavailable':[]}
    assert 'allergens.txt' in grounded_final(json.dumps(obj),sources)
    obj['evidence'][0]['source']='menu_food.txt'
    with pytest.raises(ValueError): grounded_final(json.dumps(obj),sources)
    assert 'SOURCE: allergens.txt' in observation_message('search_chunks',{'ok':True,'text':raw})

@pytest.mark.asyncio
async def test_provider_budget_fallback_keeps_public_fields_only(monkeypatch):
    import ollama
    from client.assignment import make_llm
    class FakeClient:
        def __init__(self): self.calls=[]
        async def chat(self,**kwargs):
            self.calls.append(kwargs)
            return NS(done_reason='length' if len(self.calls)==1 else 'stop',eval_count=2400 if len(self.calls)==1 else 20,
                      prompt_eval_count=100,message=ollama.Message(role='assistant',content='' if len(self.calls)==1 else '{}',thinking='private'))
    client=FakeClient()
    monkeypatch.setattr(ollama,'AsyncClient',lambda **kwargs:client)
    monkeypatch.setenv('RAG_DECISION_THINK','true')
    result=await make_llm()([{'role':'user','content':'question'}],[{'type':'function'}])
    assert [call['think'] for call in client.calls]==[True,False]
    assert len(result['statistics'])==2
    assert client.calls[0]['messages']==[{'role':'user','content':'question'}]
    assert client.calls[1]['messages'][0]['content']=='/no_think'
    assert 'thinking' not in result['message']

@pytest.mark.asyncio
async def test_identical_calls_in_same_batch_do_not_leave_deferred_work():
    response=action(); response['message']['tool_calls'].append(copy.deepcopy(response['message']['tool_calls'][0]))
    session=Session()
    result=await run_agent(session,TOOLS,'Question',ScriptedLLM([response,final()]))
    assert result['stopping_condition']=='final' and len(session.calls)==1
    assert 'already completed' in result['trace'][0]['calls'][1]['observation']['error']


def test_permission_subject_does_not_transfer_between_subjects():
    obj=json.loads(final()['message']['content'])
    answer=grounded_final(json.dumps(obj),{'faq.txt':[TEXT]},permission_subjects=[{'need':'Permission for cat','subject':'cat'}])
    assert 'No confirmed information was retrieved for: Permission for cat' in answer
    answer=grounded_final(json.dumps(obj),{'faq.txt':[TEXT]},permission_subjects=[{'need':'Permission for dog','subject':'dog'}])
    assert 'No confirmed information' not in answer


@pytest.mark.asyncio
async def test_permission_subjects_are_separate_from_explicit_needs():
    async def plan(question): return {'needs':['Outdoor seating'],'permission_subjects':['cat']}
    result=await run_agent(Session(),TOOLS,'visiting with my cat',ScriptedLLM([action(),final()]),plan_question=plan)
    assert result['information_needs']==['Outdoor seating','Permission for cat']
    assert result['stopping_condition']=='final' and 'No confirmed information was retrieved for: Permission for cat' in result['answer']


@pytest.mark.asyncio
async def test_one_shot_irrelevant_answer_abstains():
    async def check(question,answer,context): return {'supported':False}
    result=await one_shot(Session(),TOOLS,'unavailable facility?',ScriptedLLM([action(),final()]),verify_answer=check)
    assert result['status']=='insufficient_evidence' and 'No confirmed answer' in result['answer']

@pytest.mark.asyncio
async def test_agent_relevance_veto_causes_more_investigation():
    checks=iter([{'supported':False},{'supported':True}])
    async def check(question,answer,context): return next(checks)
    result=await run_agent(Session(),TOOLS,'compound question',ScriptedLLM([action(),final(),action(args={'query':'outside'}),final()]),verify_answer=check)
    assert result['iterations']==4 and result['stopping_condition']=='final'
    assert result['trace'][1]['semantic_check']=={'supported':False}
    assert result['trace'][2]['decision']=='tool'

@pytest.mark.asyncio
async def test_followup_then_safe_grounded_evidence_limit():
    async def check(question,answer,context): return {'supported':False,'issue':'not explicitly confirmed'}
    result=await run_agent(Session(),TOOLS,'question',ScriptedLLM([action(),final(),action(args={'query':'followup'}),final()]),verify_answer=check)
    assert result['iterations']==4 and result['stopping_condition']=='source_fallback'
    assert 'Dogs are welcome' in result['answer']
    assert result['trace'][-1]['advisory_issues']

@pytest.mark.asyncio
async def test_repeating_final_without_new_evidence_does_not_bypass_check():
    async def check(question,answer,context): return {'supported':False}
    result=await run_agent(Session(),TOOLS,'question',ScriptedLLM([action(),final(),final(),final()]),verify_answer=check)
    assert result['stopping_condition']=='repeated_errors'

@pytest.mark.asyncio
async def test_fallback_selects_only_existing_paragraph_ids():
    async def check(question,answer,context): return {'supported':False}
    async def select(question,paragraphs): return [paragraphs[0]['id']]
    result=await run_agent(Session(),TOOLS,'question',ScriptedLLM([action(),final(),action(args={'query':'followup'}),final()]),verify_answer=check,select_evidence=select)
    assert result['stopping_condition']=='selected_source_fallback'
    assert result['trace'][-1]['evidence_selection']==['faq.txt:p0']
    assert 'Dogs are welcome' in result['answer']

@pytest.mark.asyncio
async def test_invented_paragraph_id_falls_back_to_real_source():
    async def check(question,answer,context): return {'supported':False}
    async def select(question,paragraphs): return ['invented.txt:p99']
    result=await run_agent(Session(),TOOLS,'question',ScriptedLLM([action(),final(),action(args={'query':'followup'}),final()]),verify_answer=check,select_evidence=select)
    assert result['stopping_condition']=='source_fallback'
    assert 'selection_error' in result['trace'][-1]
    assert 'invented.txt' not in result['answer'] and 'Dogs are welcome' in result['answer']


def test_selected_allergen_heading_keeps_body_and_shared_warning():
    import re
    from server.config import CONFIG
    from client.agent import complete_section_ids
    parts=re.split(r'\n\s*\n',(CONFIG['documents_path']/'allergens.txt').read_text().strip())
    paragraphs=[{'id':f'allergens.txt:p{i}','source':'allergens.txt','text':p.strip()} for i,p in enumerate(parts)]
    selected=[p['id'] for p in paragraphs if p['text']=='NUTS']
    expanded=complete_section_ids(paragraphs,selected)
    text=' '.join(p['text'] for p in paragraphs if p['id'] in expanded)
    assert 'cannot promise' in text
    assert 'cannot describe any item as free from traces' in text
