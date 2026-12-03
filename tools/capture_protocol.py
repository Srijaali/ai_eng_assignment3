"""Capture actual complete JSON-RPC lines; no synthetic SDK debug messages."""
import json
import subprocess
import sys
import selectors
from pathlib import Path


def main() -> None:
    out=Path('evidence/part_b'); out.mkdir(parents=True,exist_ok=True)
    proc=subprocess.Popen([sys.executable,'-m','server.main'],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
    selector=selectors.DefaultSelector(); selector.register(proc.stdout,selectors.EVENT_READ)
    with (out/'wire.jsonl').open('w') as log:
        def send(message: dict) -> None:
            line=json.dumps(message,ensure_ascii=False)
            log.write(json.dumps({'direction':'client_to_server','message':message})+'\n'); log.flush()
            proc.stdin.write(line+'\n'); proc.stdin.flush()
        def receive(request_id: int) -> dict:
            while True:
                if not selector.select(timeout=120): raise TimeoutError('MCP wire read timed out')
                line=proc.stdout.readline()
                if not line: raise RuntimeError('MCP process exited')
                message=json.loads(line)
                log.write(json.dumps({'direction':'server_to_client','message':message})+'\n'); log.flush()
                if message.get('id')==request_id: return message
        try:
            send({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-06-18','capabilities':{},'clientInfo':{'name':'assignment-wire-client','version':'1.0'}}})
            print(json.dumps(receive(1),indent=2))
            send({'jsonrpc':'2.0','method':'notifications/initialized'})
            send({'jsonrpc':'2.0','id':2,'method':'tools/list'})
            result=receive(2); (out/'tools.json').write_text(json.dumps(result['result'],indent=2))
            print('Tools:',[t['name'] for t in result['result']['tools']])
            for request_id,name,args in [(3,'search',{'query':'can I bring a dog','top_k':1}),
                                         (4,'list_documents',{}),
                                         (5,'get_document',{'name':'faq.txt'}),
                                         (6,'search_chunks',{'query':'nut allergy','top_k':1})]:
                send({'jsonrpc':'2.0','id':request_id,'method':'tools/call','params':{'name':name,'arguments':args}})
                result=receive(request_id); assert not result['result'].get('isError',False)
                print(name, 'returned',len(json.dumps(result)),'JSON characters')
        finally:
            proc.stdin.close()
            try: proc.wait(timeout=15)
            except subprocess.TimeoutExpired: proc.terminate(); proc.wait(timeout=5)
            selector.close()

if __name__=='__main__': main()
