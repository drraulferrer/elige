"""Selector, historial y cortes, con clientes simulados. Sin red ni cambios fuera de una carpeta temporal.
Sin argumentos hace todo. Con "rutas" o "resto" hace solo esa parte, para lanzarlas a la vez."""
from concurrent.futures import ThreadPoolExecutor
import itertools, json, os, pathlib, signal, subprocess, sys, tempfile, time

PARTE = (sys.argv[1:] or ['todo'])[0]
assert PARTE in ('todo', 'rutas', 'resto')
S = pathlib.Path(__file__).resolve().parent/'elige/scripts'
TIPOS = 'simple visual texto profesional codigo proyecto experto'.split()
FALSO = '''#!%s
import json,os,pathlib,subprocess,sys,time
h=pathlib.Path(sys.argv[0]).name; v=sys.argv; caso=os.environ.get("CASO","ok")
assert "PRUEBA" in sys.stdin.read()
if h=="codex":
    assert "features.shell_tool=false" in v and "features.unified_exec=false" in v and "features.apps=false" in v and "features.code_mode_host=false" in v and "--ignore-rules" in v
    assert any(x.startswith("model_reasoning_effort=") for x in v) and "--ignore-user-config" in v
else:
    assert v[v.index("--tools")+1]=="" and "--safe-mode" in v and "--effort" in v
if caso in ("lento","terco"):
    if caso=="terco": import signal; signal.signal(signal.SIGTERM, signal.SIG_IGN)
    n=subprocess.Popen(["/bin/sleep","60"]); pathlib.Path(os.environ["PIDS"]).write_text("%%d %%d"%%(os.getpid(),n.pid)); time.sleep(60)
if caso=="error":
    print("detalle: cuota agotada",file=sys.stderr); sys.exit(3)
if h=="codex":
    if caso=="herramienta": print(json.dumps({"type":"item.completed","item":{"type":"herramienta_nueva"}}))
    pathlib.Path(v[v.index("-o")+1]).write_text("OK codex")
    if caso!="truncada": print(json.dumps({"type":"turn.completed","usage":{"input_tokens":10,"output_tokens":2}}))
else:
    print(json.dumps({"type":"result","is_error":caso=="fallo","result":"sin sesión" if caso=="fallo" else "OK claude","total_cost_usd":0.5,
      "modelUsage":{"claude-real-9":{"inputTokens":10,"cacheReadInputTokens":5,"outputTokens":2}}}))
''' % sys.executable


def vivo(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d).resolve()
    casa, proy = d/'casa', d/'proyecto'
    casa.mkdir(); proy.mkdir(); (proy/'.git').mkdir()

    def preparar(*instalados):
        b = d/('bin-'+'-'.join(instalados)); b.mkdir(exist_ok=True)
        for h in instalados:
            (b/h).write_text(FALSO); (b/h).chmod(0o700)
        return b

    def correr(b, *args, caso='ok', script=S/'elegir.py', **kw):
        env = dict(PATH=str(b), HOME=str(casa), CASO=caso, PIDS=str(d/'pids'),
                   CODEX_THREAD_ID='hilo-a', CLAUDE_CODE_SESSION_ID='hilo-b')
        return subprocess.run([sys.executable, str(script), *args], env=env, cwd=proy,
                              input='PRUEBA', text=True, capture_output=True, **kw)

    def ruta(caso):
        b, inst, origen, modo, t = caso
        r = correr(b, origen, t, modo, '--ejecutar')
        if modo in ('codex', 'claude') and modo not in inst:
            assert r.returncode and 'Falta' in r.stderr, r
            return 0
        esperado = origen if modo == 'local' else modo
        if modo == 'auto':
            esperado = origen if len(inst) == 1 else {'visual': 'codex', 'texto': 'codex', 'proyecto': 'claude'}.get(t, origen)
        assert r.returncode == 0 and 'OK '+esperado in r.stdout, r
        return 1

    rutas = [(preparar(*inst), inst, *x) for inst in (('codex', 'claude'), ('codex',), ('claude',))
             for x in itertools.product(inst, ('local', 'auto', 'codex', 'claude'), TIPOS)]
    if PARTE == 'resto':
        rutas = rutas[:4]
    with ThreadPoolExecutor(4) as ex:
        respuestas = sum(ex.map(ruta, rutas))
    n = len(rutas)
    print(n, 'rutas correctas')
    if PARTE == 'rutas':
        sys.exit()

    ambos = preparar('codex', 'claude')
    for origen, t in itertools.product(('codex', 'claude'), TIPOS):
        plan = json.loads(correr(ambos, origen, t).stdout)
        assert plan['destino'] == origen and not plan['cruza_proveedor'] and plan['simulacion']
        assert plan['esfuerzo'] == ('high' if t in ('proyecto', 'experto') else 'low' if t == 'simple' else 'medium')
    assert not (casa/'.local/state/elige/semanal').exists()
    print('sin modo se queda en el proveedor; simular no deja archivos de precios')

    # Con la revisión activada y pendiente, simular no debe lanzarla y ejecutar sí. El espía sustituye al trabajador.
    import shutil
    copia = d/'copia'; shutil.copytree(S.parent, copia)
    sem = casa/'.local/state/elige/semanal'; sem.mkdir(parents=True); (sem/'activado').touch()
    w = copia/'scripts/semanal.py'; codigo = w.read_text(); corte = codigo.index("if __name__ == '__main__':")
    w.write_text(codigo[:corte] + "if __name__ == '__main__':\n    (STATE/'espia').touch()\n")
    for extra, lanzada in (([], False), (['--ejecutar'], True)):
        r = correr(ambos, 'codex', 'simple', *extra, script=copia/'scripts/elegir.py')
        assert r.returncode == 0, r
        for _ in range(100 if lanzada else 10):
            if (sem/'espia').exists():
                break
            time.sleep(0.1)
        assert (sem/'espia').exists() == lanzada
    shutil.rmtree(sem); respuestas += 1
    print('simular no lanza la revisión de precios; ejecutar sí, si está activada')

    solo = preparar('codex')
    r = correr(solo, 'claude', 'texto', 'auto', '--ejecutar')
    assert r.returncode and 'por descarte' in r.stderr and 'OK' not in r.stdout
    assert 'OK codex' in correr(solo, 'claude', 'texto', 'codex', '--ejecutar').stdout
    respuestas += 1
    print('si falta el programa de este lado no se cruza por descarte')

    r = correr(ambos, 'codex', 'codigo', '--ejecutar', caso='error')
    assert r.returncode and 'cuota agotada' in r.stderr
    r = correr(ambos, 'claude', 'codigo', '--ejecutar', caso='fallo')
    assert r.returncode and 'sin sesión' in r.stderr and 'OK' not in r.stdout
    r = correr(ambos, 'codex', 'codigo', '--ejecutar', caso='herramienta')
    assert r.returncode and 'descartada' in r.stderr and 'OK codex' not in r.stdout
    r = correr(ambos, 'codex', 'codigo', '--ejecutar', caso='truncada')
    assert r.returncode and 'incompleta' in r.stderr and 'OK codex' not in r.stdout
    print('los errores se explican y una respuesta con herramientas se descarta')

    r = correr(ambos, 'claude', 'codigo', '--ejecutar', '--salida', 'nuevo.txt')
    assert (proy/'nuevo.txt').read_text() == 'OK claude\n' and 'OK claude' not in r.stdout
    r = correr(ambos, 'claude', 'codigo', '--ejecutar', '--salida', 'nuevo.txt')
    assert r.returncode and 'ya existe' in r.stderr and (proy/'nuevo.txt').read_text() == 'OK claude\n'
    print('--salida guarda la respuesta y no pisa archivos')

    def cortes(senal, caso='lento'):
        (d/'pids').unlink(missing_ok=True)
        env = dict(PATH=str(ambos), HOME=str(casa), CASO=caso, PIDS=str(d/'pids'))
        args = [sys.executable, str(S/'elegir.py'), 'claude', 'codigo', '--ejecutar']
        p = subprocess.Popen(args+([] if senal else ['--limite', '2']), env=env, cwd=proy,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        p.stdin.write('PRUEBA'); p.stdin.close()
        for _ in range(100):
            if (d/'pids').exists() and (d/'pids').read_text():
                break
            time.sleep(0.05)
        pids = [int(x) for x in (d/'pids').read_text().split()]
        if senal:
            p.send_signal(senal)
            if caso == 'terco':  # segunda señal mientras se está cerrando
                time.sleep(0.5); p.send_signal(signal.SIGINT)
        assert p.wait(15) != 0
        time.sleep(0.2)
        assert not any(vivo(x) for x in pids), 'quedan procesos vivos'
    cortes(signal.SIGTERM); cortes(signal.SIGINT); cortes(None); cortes(signal.SIGTERM, 'terco')
    print('al cortar o agotar el tiempo no queda ningún proceso vivo')

    archivo, = (casa/'.local/state/elige').glob('*.jsonl')
    crudo = archivo.read_text()
    assert not any(x in crudo for x in ('PRUEBA', 'OK claude', 'OK codex', 'cuota'))
    ultimo = {x['id']: x for x in map(json.loads, crudo.splitlines())}
    cuenta = lambda e: sum(x['estado'] == e for x in ultimo.values())
    assert (cuenta('respuesta'), cuenta('error'), cuenta('cancelada'), cuenta('iniciada')) == (respuestas+1, 5, 3, 0)
    assert any(x.get('modelo_real') == 'claude-real-9' for x in ultimo.values())
    with archivo.open('a') as f:
        f.write('basura\n' + json.dumps(dict(id='viejo', fecha='2020-01-01T00:00:00', origen='codex', destino='codex',
                tipo='simple', modelo='m', motivo='x', estado='respuesta', segundos=1)) + '\n')

    def historial(cwd, *args, **env):
        return subprocess.run([sys.executable, str(S/'historial.py'), *args], cwd=cwd, text=True,
                              capture_output=True, env=dict(HOME=str(casa), **env))
    todo = historial(proy)
    assert f'Total {len(ultimo)+1} ' in todo.stdout and 'claude-real-9' in todo.stdout and 'dañada' in todo.stderr
    assert f'Total {len(ultimo)} ' in historial(proy, '--dias', '7').stdout
    assert 'Total 0 ' in historial(d).stdout
    assert 'Total 0 ' in historial(proy, '--chat', 'claude', CLAUDE_CODE_SESSION_ID='otro').stdout
    assert historial(proy, '--chat', 'codex').returncode
    print('historial sin contenido, con modelo real, y tolera entradas antiguas o dañadas')
print('OK')
