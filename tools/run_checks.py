"""Run original tests on a throwaway DB, assignment tests on the demo DB."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def main() -> None:
    out=Path('evidence'); out.mkdir(exist_ok=True)
    outcomes=[]
    for name,folder in [('original','tests'),('assignment','tests_assignment')]:
        with tempfile.TemporaryDirectory(prefix='kettle-tests-') as temp:
            env=dict(os.environ)
            if name=='original': env['RAG_CHROMA_PATH']=temp
            command=[sys.executable,'-m','pytest',folder,'-v']
            result=subprocess.run(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            text='COMMAND: '+repr(command)+'\n'+result.stdout+f'\nEXIT CODE: {result.returncode}\n'
            (out/f'{name}_tests.txt').write_text(text); print(text); outcomes.append(result.returncode)
    sys.exit(1 if any(code != 0 for code in outcomes) else 0)

if __name__=='__main__': main()
