"""Controlled failure demonstrations. All LLM/MCP responses here are mocks."""
import asyncio
import json
from pathlib import Path
import runpy
from client.agent import run_agent

async def main() -> None:
    fixtures=runpy.run_path('tests_assignment/test_agent.py')
    Session=fixtures['Session']; LLM=fixtures['ScriptedLLM']; action=fixtures['action']; final=fixtures['final']; tools=fixtures['TOOLS']
    cases=[
      ('invalid_tool',Session(),[action('unknown')]*3,10),
      ('malformed_arguments',Session(),[action(args='{')]*3,10),
      ('missing_argument',Session(),[action(args={})]*3,10),
      ('wrong_type',Session(),[action(args={'query':3})]*3,10),
      ('tool_error',Session(throws=True),[action(args={'query':str(i)}) for i in range(3)],10),
      ('empty_response',Session(text=None),[action(args={'query':str(i)}) for i in range(3)],10),
      ('duplicate',Session(),[action()]*4,10),
      ('llm_failure',Session(),[RuntimeError('controlled LLM failure')],10),
      ('premature_final_repair',Session(),[final(),action(),final()],10),
      ('maximum_iterations',Session(),[action()],1),
    ]
    results=[]
    for label,session,responses,limit in cases:
        result=await run_agent(session,tools,'Controlled mock scenario',LLM(responses),limit)
        result['scenario']=label; result['execution_kind']='CONTROLLED MOCK, NOT LIVE OLLAMA/MCP'
        results.append(result)
        print(label,':',result['stopping_condition'],'iterations=',result['iterations'])
    out=Path('evidence/part_d'); out.mkdir(parents=True,exist_ok=True)
    (out/'controlled_failures.json').write_text(json.dumps(results,indent=2))

if __name__=='__main__': asyncio.run(main())
