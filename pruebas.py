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
   f.write_text('#!'+sys.executable+'\nimport sys,pathlib\nassert "PRUEBA" in sys.stdin.read()\nif "-o" in sys.argv: pathlib.Path(sys.argv[sys.argv.index("-o")+1]).write_text("OK codex")\nelse: print("OK claude")\n')
   f.chmod(0o700)
  for origin,mode,t in itertools.product(installed,['auto','local','codex','claude'],'simple visual texto profesional codigo proyecto experto'.split()):
   res=subprocess.run([sys.executable,p,origin,t,mode,'--ejecutar'],env={'PATH':d},input='PRUEBA',text=True,capture_output=True)
   if mode in ('codex','claude') and mode not in installed:
    assert res.returncode and 'Falta' in res.stderr
   else:
    target=origin if mode=='local' else mode
    if mode=='auto':
     target=origin if len(installed)==1 else {'visual':'codex','texto':'codex','proyecto':'claude'}.get(t,origin)
    assert 'OK '+target in res.stdout,res
   count+=1
print(count,'OK')
