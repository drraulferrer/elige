"""Fallos del puente con clientes simulados: sin red, sin cuota y sin tocar tu carpeta personal."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parent
SELECTOR = str(REPO/'elige/scripts/elegir.py')
FIN = {'type': 'turn.completed', 'usage': {'input_tokens': 10, 'output_tokens': 2}}
MENSAJE = {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'HECHO'}}


def cliente(carpeta, nombre, cuerpo):
    ruta = Path(carpeta)/nombre
    ruta.write_text('#!'+sys.executable+'\nimport json,os,subprocess,sys,time\n'+cuerpo)
    ruta.chmod(0o700)


def emite(*eventos, salida=0):
    return ('sys.stdin.read()\nopen(os.environ["HOME"]+"/args","w").write(json.dumps(sys.argv))\n'
            + ''.join('print(%r)\n' % json.dumps(e) for e in eventos) + 'sys.exit(%d)\n' % salida)


def entorno(d):
    return {'PATH': d, 'HOME': d, 'ELIGE_SIN_RED': '1'}


def elige(d, *args):
    return subprocess.run([sys.executable, SELECTOR, *args], env=entorno(d), cwd=d,
                          input='PRUEBA', text=True, capture_output=True)


def vivo(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def espera(condicion, segundos=10):
    fin = time.monotonic()+segundos
    while time.monotonic() < fin:
        if condicion():
            return True
        time.sleep(0.05)
    return False


def prueba_cruce(d):
    cliente(d, 'codex', emite(MENSAJE, FIN))
    cliente(d, 'claude', emite({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': 'HECHO'}))
    assert json.loads(elige(d, 'claude', 'texto').stdout)['destino'] == 'claude', 'sin modo no se cruza'
    assert json.loads(elige(d, 'claude', 'texto', 'auto').stdout)['destino'] == 'codex'
    (Path(d)/'claude').unlink()
    for modo in ([], ['local'], ['auto']):
        r = elige(d, 'claude', 'texto', *modo, '--ejecutar')
        assert r.returncode and not (Path(d)/'args').exists(), 'falta el anfitrión: no se envía al otro'
    assert 'HECHO' in elige(d, 'claude', 'texto', 'codex', '--ejecutar').stdout


def prueba_ordenes(d):
    cliente(d, 'codex', emite(MENSAJE, FIN))
    assert elige(d, 'codex', 'experto', 'local', '--ejecutar').returncode == 0
    args = json.loads((Path(d)/'args').read_text())
    for esperado in ('features.shell_tool=false', 'features.unified_exec=false', 'features.code_mode_host=false',
                     'features.apps=false', 'features.plugins=false', 'web_search="disabled"',
                     'model_reasoning_effort="high"', '--json', '--ignore-rules'):
        assert esperado in args, esperado
    cliente(d, 'claude', emite({'type': 'result', 'subtype': 'success', 'is_error': False, 'result': 'HECHO',
                                'usage': {'input_tokens': 1, 'cache_read_input_tokens': 4, 'output_tokens': 3},
                                'modelUsage': {'claude-haiku-9': {}}}))
    assert elige(d, 'claude', 'simple', 'local', '--ejecutar').returncode == 0
    args = json.loads((Path(d)/'args').read_text())
    assert args[args.index('--effort')+1] == 'low' and args[args.index('--tools')+1] == ''
    filas = [json.loads(x) for f in Path(d).glob('.local/state/elige/*.jsonl') for x in f.read_text().splitlines()]
    ultima = filas[-1]
    assert (ultima['modelo_efectivo'], ultima['tokens_entrada'], ultima['tokens_salida']) == ('claude-haiku-9', 5, 3)
    informe = subprocess.check_output([sys.executable, str(REPO/'elige/scripts/historial.py')],
                                      env=entorno(d), cwd=d, text=True)
    assert 'claude-haiku-9' in informe and '5 / 3' in informe


def prueba_respuestas_rechazadas(d):
    orden = {'type': 'item.completed', 'item': {'type': 'command_execution', 'command': 'cat x'}}
    for cuerpo in (emite(MENSAJE), emite(MENSAJE, orden, FIN), emite(FIN), emite(MENSAJE, FIN, salida=1),
                   emite(MENSAJE, {'type': 'turn.failed', 'error': {'message': 'x'}})):
        cliente(d, 'codex', cuerpo)
        r = elige(d, 'codex', 'simple', 'local', '--ejecutar')
        assert r.returncode and 'HECHO' not in r.stdout, cuerpo
    for evento in ({'type': 'result', 'subtype': 'error_max_turns', 'is_error': True, 'result': 'HECHO'},
                   {'type': 'result', 'is_error': False, 'result': ''}, ['HECHO']):
        cliente(d, 'claude', emite(evento))
        r = elige(d, 'claude', 'simple', 'local', '--ejecutar')
        assert r.returncode and 'HECHO' not in r.stdout and 'Traceback' not in r.stderr, r


def prueba_interrupcion(d):
    # El cliente lanza un nieto que ignora SIGTERM, como un envoltorio con su binario dentro.
    nieto = 'import signal,time;signal.signal(signal.SIGTERM,signal.SIG_IGN);time.sleep(60)'
    pids = Path(d)/'pids'
    for senal in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        pids.unlink(missing_ok=True)
        cliente(d, 'codex', 'h=subprocess.Popen([sys.executable,"-c",%r])\n'
                'open(os.environ["HOME"]+"/tmp","w").write("%%d %%d"%%(os.getpid(),h.pid))\n'
                'os.rename(os.environ["HOME"]+"/tmp",os.environ["HOME"]+"/pids")\ntime.sleep(60)\n' % nieto)
        p = subprocess.Popen([sys.executable, SELECTOR, 'codex', 'simple', 'local', '--ejecutar'], env=entorno(d),
                             cwd=d, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        p.stdin.write(b'PRUEBA')
        p.stdin.close()
        assert espera(pids.exists)
        time.sleep(0.3)
        p.send_signal(senal)
        assert p.wait(10) != 0
        assert espera(lambda: not any(vivo(int(x)) for x in pids.read_text().split())), 'queda un proceso vivo'
    ultima = [json.loads(x) for f in Path(d).glob('.local/state/elige/*.jsonl') for x in f.read_text().splitlines()][-1]
    assert ultima['estado'] == 'error'


def prueba_limite_de_tiempo(d):
    sys.path.insert(0, str(REPO/'elige/scripts'))
    import puente
    cliente(d, 'lento', 'open(os.environ["HOME"]+"/pid","w").write(str(os.getpid()))\ntime.sleep(60)\n')
    os.environ['HOME'] = d
    try:
        puente.lanzar([str(Path(d)/'lento')], '', d, limite=1.5)
        raise AssertionError('debía agotarse el tiempo')
    except puente.Fallo:
        pass
    assert not vivo(int((Path(d)/'pid').read_text()))


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    pruebas = [f for n, f in list(globals().items()) if n.startswith('prueba_')]
    for prueba in pruebas:
        with tempfile.TemporaryDirectory() as carpeta:
            prueba(carpeta)
        print('OK ·', prueba.__name__)
