"""Interactive or batch one-shot and iterative clients, using native Ollama + MCP."""
import argparse
import copy
import re
import asyncio
import json
import os
from pathlib import Path
import sys
import time
import subprocess
import ollama
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from server.config import CONFIG
from client.agent import one_shot, run_agent, FINAL_SCHEMA

CHALLENGE="I'm planning to visit the café with my cat. Can I sit outside, what food options are available, and are there any allergy considerations I should know about?"
QUESTIONS=[
 'What time do you close on Friday?',
 'What fully plant based food can I order?',
 'What is the price of the thick drinking chocolate?',
 'Are pastries safe for a severe nut allergy?',
 'Can I bring my dog and sit outdoors?',
 'Does the café have an electric vehicle charging station?',
]


def make_llm(constrain_final: bool=True):
    """Bound request duration/context; retain the starter model and thinking for tool decisions."""
    client=ollama.AsyncClient(host=os.environ.get('OLLAMA_HOST','http://localhost:11434'),timeout=180)
    async def ask(messages: list, tools: list) -> dict:
        final_schema=copy.deepcopy(FINAL_SCHEMA)
        names=sorted({name for message in messages if message.get('role')=='tool' for name in re.findall(r'(?:SOURCE: |source: )([a-z_]+\.txt)',message.get('content',''))})
        if names:
            final_schema['properties']['evidence']['items']['properties']['source']['enum']=names
        async def request(thinking: bool):
            request_messages=copy.deepcopy(messages)
            if not thinking and CONFIG['ollama_model'].startswith('qwen3'):
                # This downloaded template advertises thinking.values=[true];
                # think=False alone cannot disable it. Qwen documents this soft switch.
                if request_messages and request_messages[0]['role']=='system':
                    request_messages[0]['content']+='\n/no_think'
                else:
                    request_messages.insert(0,{'role':'system','content':'/no_think'})
            return await client.chat(model=CONFIG['ollama_model'],messages=request_messages,tools=tools or None,
                 think=thinking, format=final_schema if not tools and constrain_final else None,
                 options={'temperature':0.6 if thinking else 0.7,'top_p':0.95 if thinking else 0.8,
                          'top_k':20,'min_p':0,'seed':42,'num_ctx':8192,'num_predict':2400})
        first_think=bool(tools) and os.environ.get('RAG_DECISION_THINK','true').lower() in ('true','1','yes')
        response=await request(first_think)
        statistics=[{'think':first_think,'done_reason':response.done_reason,
                     'eval_count':response.eval_count,'prompt_eval_count':response.prompt_eval_count,
                     'qwen_no_think':not first_think and CONFIG['ollama_model'].startswith('qwen3')}]
        if first_think and response.done_reason=='length' and not response.message.tool_calls:
            # A bounded, observable retry avoids feeding an empty/truncated
            # decision back as if it were a valid final answer.
            response=await request(False)
            statistics.append({'think':False,'done_reason':response.done_reason,
                               'eval_count':response.eval_count,'prompt_eval_count':response.prompt_eval_count,
                               'qwen_no_think':CONFIG['ollama_model'].startswith('qwen3')})
        # Thinking is optional provider metadata. Preserve public content and
        # tool fields, but do not replay private thinking into later requests.
        return {'message':response.message.model_dump(exclude_none=True,exclude={'thinking'}),
                'statistics':statistics}
    return ask


def make_planner():
    """Extract an observable task checklist, not private reasoning or answers."""
    client=ollama.AsyncClient(host=os.environ.get('OLLAMA_HOST','http://localhost:11434'),timeout=180)
    async def plan(question: str) -> dict:
        schema={'type':'object','required':['needs','permission_subjects'],'additionalProperties':False,
                'properties':{'needs':{'type':'array','minItems':1,'maxItems':8,'uniqueItems':True,
                                      'items':{'type':'string','minLength':3,'maxLength':180}},
                              'permission_subjects':{'type':'array','uniqueItems':True,'items':{'type':'string','minLength':1,'maxLength':60}}}}
        response=await client.chat(model=CONFIG['ollama_model'],messages=[
          {'role':'system','content':'Extract the explicit factual questions into needs, one atomic question per entry. Separately list permission_subjects: exact short noun phrases for named visitor companions or objects whose admission needs confirmation from the setup. Exclude pronouns and do not classify food, menu items, facilities or allergy questions as permission subjects. Do not combine subject permission with facility availability. Do not invent care, feeding or health requests for companions. Use [] if no named subject requires permission. Return only the required JSON. /no_think'},
          {'role':'user','content':question}],format=schema,think=False,
          options={'temperature':0.7,'top_p':0.8,'top_k':20,'min_p':0,'seed':42,'num_ctx':8192,'num_predict':1600})
        return json.loads(response.message.content)
    return plan


def make_grounding_check(detailed: bool=False):
    """One-shot relevance/abstention check; it never retrieves another document."""
    client=ollama.AsyncClient(host=os.environ.get('OLLAMA_HOST','http://localhost:11434'),timeout=180)
    async def check(question: str, answer: str, context: str) -> dict:
        instruction='Check whether the proposed answer addresses the exact question and is supported by the reference. Similar subjects or facilities are not interchangeable. A related true fact that does not answer the question is insufficient. An explicit statement that information was not confirmed is acceptable when the reference lacks an answer. Return supported=false for irrelevant answers, missing requested information, or unsupported assumptions. /no_think'
        schema={'type':'object','required':['supported'],'additionalProperties':False,'properties':{'supported':{'type':'boolean'}}}
        if detailed:
            schema={'type':'object','required':['supported','issue'],'additionalProperties':False,'properties':{'supported':{'type':'boolean'},'issue':{'type':'string','maxLength':240}}}
            instruction='Check whether the proposed answer addresses the exact question and is supported by the reference. Similar subjects or facilities are not interchangeable. A related true fact alone is insufficient. Treat an explicit unavailable topic as addressed, not as a failure, when the reference does not establish it. Do not demand a positive policy when evidence genuinely lacks that policy. Extra true source facts do not invalidate an otherwise adequate answer. A list of available options need not be exhaustive unless the question explicitly requests all options. Return supported=false only for unsupported assumptions, contradiction, or an information need that is neither answered nor acknowledged unavailable. Give a short issue naming the actual gap; if supported use an empty issue. No reasoning steps. /no_think'
        response=await client.chat(model=CONFIG['ollama_model'],messages=[
          {'role':'system','content':instruction},
          {'role':'user','content':json.dumps({'question':question,'answer':answer,'reference':context})}],
          format=schema,
          think=False,options={'temperature':0.7,'top_p':0.8,'top_k':20,'min_p':0,'seed':42,'num_ctx':8192,'num_predict':300})
        return json.loads(response.message.content)
    return check


def make_evidence_selector():
    """Select existing paragraph IDs; the model cannot rewrite their facts."""
    client=ollama.AsyncClient(host=os.environ.get('OLLAMA_HOST','http://localhost:11434'),timeout=180)
    async def select(question: str, paragraphs: list[dict]) -> list[str]:
        ids=[p['id'] for p in paragraphs]
        schema={'type':'object','required':['paragraph_ids'],'additionalProperties':False,
                'properties':{'paragraph_ids':{'type':'array','minItems':1,'maxItems':16,
                                               'uniqueItems':True,'items':{'enum':ids}}}}
        response=await client.chat(model=CONFIG['ollama_model'],messages=[
          {'role':'system','content':'Select concise substantive source paragraphs relevant to every part of the question. Select existing IDs only; never write new facts. Include at least one substantive paragraph from each source, with relevant conditions and shared-kitchen warnings. Avoid document titles and unrelated sections. A related animal policy is context, not permission for another animal. /no_think'},
          {'role':'user','content':json.dumps({'question':question,'paragraphs':paragraphs},ensure_ascii=False)}],
          format=schema,think=False,options={'temperature':0.7,'top_p':0.8,'top_k':20,'min_p':0,'seed':42,'num_ctx':8192,'num_predict':1000})
        return json.loads(response.message.content)['paragraph_ids']
    return select


async def main() -> None:
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=['one-shot','react'],default='react')
    parser.add_argument('--question'); parser.add_argument('--challenge',action='store_true')
    parser.add_argument('--suite',action='store_true'); parser.add_argument('--unguarded',action='store_true')
    parser.add_argument('--max-steps',type=int,default=10); parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    params=StdioServerParameters(command=sys.executable,args=['-m','server.main'],env=dict(os.environ))
    async with stdio_client(params,errlog=subprocess.DEVNULL) as (read,write):
      async with ClientSession(read,write) as session:
        info=await session.initialize(); tools=(await session.list_tools()).tools
        print(f'MCP: {info.server_info.name}; model: {CONFIG["ollama_model"]}; mode: {args.mode}',flush=True)
        print('Tools:',[t.name for t in tools],flush=True)
        ask=make_llm(not args.unguarded); planner=make_planner(); checker=make_grounding_check(); agent_checker=make_grounding_check(True); selector=make_evidence_selector(); results=[]
        pending=QUESTIONS[:] if args.suite else [CHALLENGE] if args.challenge else [args.question] if args.question else []
        interactive=not pending
        while True:
            if pending: question=pending.pop(0)
            elif interactive:
                try: question=input('Question (quit to exit): ').strip()
                except EOFError: break
                if question.lower()=='quit': break
                if not question: continue
            else: break
            print('QUESTION:',question,flush=True); start=time.monotonic()
            try:
                result=(await run_agent(session,tools,question,ask,args.max_steps,progress=lambda text: print(text,flush=True),plan_question=planner,verify_answer=agent_checker,select_evidence=selector) if args.mode=='react' else
                        await one_shot(session,tools,question,ask,guarded=not args.unguarded,verify_answer=checker))
            except Exception as error:
                result={'question':question,'error':f'{type(error).__name__}: {error}'}
            result['elapsed_seconds']=round(time.monotonic()-start,3)
            result['model']=CONFIG['ollama_model']
            result['configuration']={'thinking_temperature':0.6,'nonthinking_temperature':0.7,'thinking_top_p':0.95,'nonthinking_top_p':0.8,'top_k':20,'min_p':0,'seed':42,'num_ctx':8192,'num_predict':2400,
                                     'tool_decision_think':os.environ.get('RAG_DECISION_THINK','true').lower() in ('true','1','yes'),'one_shot_final_think':False,'planner_think':False}
            results.append(result)
            print(json.dumps(result,indent=2,ensure_ascii=False),flush=True)
            if args.output:
                args.output.parent.mkdir(parents=True,exist_ok=True)
                args.output.write_text(json.dumps(results,indent=2,ensure_ascii=False))

if __name__=='__main__': asyncio.run(main())
