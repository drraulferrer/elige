import os,subprocess,sys,tempfile,pathlib,itertools
p=str(pathlib.Path(__file__).resolve().parent/'elige/scripts/elegir.py')
count=0
with tempfile.TemporaryDirectory() as d:
 for installed in [('codex','claude'),('codex',),('claude',)]:
  for h in ('codex','claude'):
   f=pathlib.Path(d)/h
   if h not in installed:
    f.unlink(missing_ok=True)
    continue
   f.write_text('#!'+sys.executable+'\nimport sys,pathlib\nassert "PRUEBA" in sys.stdin.read()\nimport json\nif sys.argv[1]=="exec": print(json.dumps(dict(type="item.completed",item=dict(type="agent_message",text="OK codex")))+chr(10)+json.dumps(dict(type="turn.completed")))\nelse: print(json.dumps(dict(type="result",subtype="success",is_error=False,result="OK claude")))\n')
   f.chmod(0o700)
  for origin,mode,t in itertools.product(installed,['auto','local','codex','claude'],'simple visual texto profesional codigo proyecto experto'.split()):
   res=subprocess.run([sys.executable,p,origin,t,mode,'--ejecutar'],env={'PATH':d,'HOME':d,'ELIGE_SIN_RED':'1','CODEX_THREAD_ID':'test-a','CLAUDE_CODE_SESSION_ID':'test-b'},input='PRUEBA',text=True,capture_output=True)
   if mode in ('codex','claude') and mode not in installed:
    assert res.returncode and 'Falta' in res.stderr
   else:
    target=origin if mode=='local' else mode
    if mode=='auto':
     target=origin if len(installed)==1 else {'visual':'codex','texto':'codex','proyecto':'claude'}.get(t,origin)
    assert 'OK '+target in res.stdout,res
   count+=1
 import json
 files=list(pathlib.Path(d).glob('.local/state/elige/*.jsonl'))
 assert len(files)==1
 raw=files[0].read_text()
 assert 'PRUEBA' not in raw and 'OK claude' not in raw
 rows=[json.loads(line) for line in raw.splitlines()]
 assert sum(r['estado']=='respuesta' for r in rows)==98
 report=str(pathlib.Path(p).with_name('historial.py'))
 env={'HOME':d}
 assert 'Total 98 ' in subprocess.check_output([sys.executable,report],env=env,text=True)
 assert 'Total 0 ' in subprocess.check_output([sys.executable,report],env=env,cwd=d,text=True)
 for host,key,tid in [('codex','CODEX_THREAD_ID','test-a'),('claude','CLAUDE_CODE_SESSION_ID','test-b')]:
  for sid,number in [(tid,49),('otra',0)]:
   out=subprocess.check_output([sys.executable,report,'--chat',host],env={**env,key:sid},text=True)
   assert 'Total '+str(number)+' ' in out
print(count,'OK')
