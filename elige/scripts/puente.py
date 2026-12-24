"""Llama a un cliente sin herramientas y solo acepta respuestas completas."""
import json
import os
import signal
import subprocess
import tempfile

LIMITE = 600
GRACIA = 3
SENALES = (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)
# El modo de solo lectura de Codex impide escribir, pero deja leer todo el disco. Por eso se
# apagan las herramientas. Una versión que no conozca una clave la ignora sin fallar.
SIN_HERRAMIENTAS = ('shell_tool', 'unified_exec', 'code_mode_host', 'apps', 'plugins', 'hooks', 'multi_agent',
                    'view_image', 'browser_use', 'computer_use', 'image_generation')
# Segunda barrera: cualquier otro tipo de elemento indica que el hijo usó una herramienta.
PERMITIDOS = {'agent_message', 'reasoning', 'error', 'todo_list'}


class Fallo(Exception):
    """Motivo por el que no se acepta la respuesta."""


def orden(host, modelo, esfuerzo):
    if host == 'codex':
        apagar = [x for clave in SIN_HERRAMIENTAS for x in ('-c', 'features.'+clave+'=false')]
        return ['codex', 'exec', '--ignore-user-config', '--ignore-rules', '--ephemeral', '--skip-git-repo-check',
                '--sandbox', 'read-only', *apagar, '-c', 'web_search="disabled"',
                '-c', 'model_reasoning_effort="'+esfuerzo+'"', '--json', '--model', modelo, '-']
    return ['claude', '-p', '--model', modelo, '--effort', esfuerzo, '--tools', '', '--disable-slash-commands',
            '--strict-mcp-config', '--no-session-persistence', '--permission-mode', 'dontAsk',
            '--output-format', 'json']


def interrumpir(numero, _):
    raise SystemExit(128+numero)


def cerrar(proceso):
    """Termina el cliente y sus descendientes: el que gasta puede ser un nieto."""
    for senal in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(proceso.pid, senal)
        except (ProcessLookupError, PermissionError):
            pass
        try:
            proceso.wait(GRACIA)
        except subprocess.TimeoutExpired:
            pass


def lanzar(cmd, entrada, carpeta, limite=LIMITE):
    previas = {s: signal.signal(s, interrumpir) for s in SENALES}
    proceso = None
    terminado = False
    try:
        proceso = subprocess.Popen(cmd, cwd=carpeta, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, start_new_session=True)
        salida, _ = proceso.communicate(entrada, timeout=limite)
        terminado = True
    except OSError as error:
        raise Fallo('No se pudo ejecutar el CLI.') from error
    except subprocess.TimeoutExpired as error:
        raise Fallo('Tiempo agotado. El CLI se ha cerrado.') from error
    finally:
        for s in SENALES:
            signal.signal(s, signal.SIG_IGN)
        if proceso and not terminado:
            cerrar(proceso)
        for s, previa in previas.items():
            signal.signal(s, previa)
    if proceso.returncode:
        raise Fallo('El CLI terminó con error %s. Revisa sesión, modelo y cuota. Sin reenvío.' % proceso.returncode)
    return salida


def objetos(salida):
    for linea in salida.splitlines():
        try:
            dato = json.loads(linea)
        except ValueError:
            continue
        if isinstance(dato, dict):
            yield dato


def leer_codex(salida):
    texto, uso, completa = '', {}, False
    for evento in objetos(salida):
        elemento = evento.get('item') or {}
        if elemento and elemento.get('type') not in PERMITIDOS:
            raise Fallo('Codex usó una herramienta (%s). Respuesta descartada.' % elemento.get('type'))
        if evento.get('type') == 'item.completed' and elemento.get('type') == 'agent_message':
            texto = elemento.get('text') or ''
        elif evento.get('type') == 'turn.completed':
            completa, uso = True, evento.get('usage') or {}
        elif evento.get('type') == 'turn.failed':
            raise Fallo('Codex no completó el turno. Revisa sesión, modelo y cuota.')
    if not completa:
        raise Fallo('Codex no envió la señal de final. Respuesta descartada.')
    return texto, dict(tokens_entrada=uso.get('input_tokens'), tokens_salida=uso.get('output_tokens'))


def leer_claude(salida):
    dato = next((d for d in objetos(salida) if d.get('type') == 'result'), None)
    if not dato or dato.get('is_error') is not False or dato.get('subtype') != 'success':
        raise Fallo('Claude no confirmó una respuesta completa. Respuesta descartada.')
    uso = dato.get('usage') or {}
    entrada = sum(uso.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
    return dato.get('result') or '', dict(
        tokens_entrada=entrada if uso else None, tokens_salida=uso.get('output_tokens'),
        modelo_efectivo=', '.join(dato.get('modelUsage') or {}) or None)


def delegar(host, modelo, esfuerzo, encargo):
    """Devuelve (respuesta, consumo). Lanza Fallo si la respuesta no es de fiar."""
    with tempfile.TemporaryDirectory() as carpeta:
        salida = lanzar(orden(host, modelo, esfuerzo), encargo, carpeta)
    texto, consumo = (leer_codex if host == 'codex' else leer_claude)(salida)
    if not texto.strip():
        raise Fallo('Respuesta vacía.')
    return texto, consumo
