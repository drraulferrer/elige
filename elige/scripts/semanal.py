"""Revisión de datos públicos. No ejecuta clientes ni código descargado."""
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.request import urlopen, Request
from urllib.parse import urlparse

STATE = Path.home() / '.local/state/elige/semanal'
CACHE = STATE / 'catalogo.json'
OPEN = 'https://developers.openai.com/api/docs/models'
ANTH = 'https://platform.claude.com/docs/en/models/overview.md'
GPT = ('luna', 'terra', 'sol', 'astra')
CLAUDE = ('haiku', 'sonnet', 'opus', 'fable')


def leer(url):
    with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0 (compatible; Elige/1.0; +https://github.com/drraulferrer/elige)'}), timeout=15) as response:
        if urlparse(response.url).scheme != 'https' or urlparse(response.url).hostname != urlparse(url).hostname:
            raise ValueError('Redirección inesperada')
        return response.read(1500000).decode()


def validar(doc):
    for host, familias in [('codex', GPT), ('claude', CLAUDE)]:
        for familia in familias:
            nombre, entrada, salida = doc[host][familia]
            patron = (r'gpt-\d+(?:\.\d+)*-' + familia if host == 'codex'
                      else 'claude-' + familia + r'-\d+(?:\.\d+)*')
            if not re.fullmatch(patron, nombre) or not all(0 < x < 10000 for x in (entrada, salida)):
                raise ValueError('Datos no válidos para ' + familia)
    dt.date.fromisoformat(doc['fecha'])
    return doc


def descargar(fetch=leer):
    destacados = fetch(OPEN+'.md').split('## Featured models')[1].split('\n## ')[0]
    ids = re.findall(r'/api/docs/models/(gpt-[a-z0-9.-]+)\.md\)', destacados)
    tabla = fetch(ANTH)
    nombres = re.search(r'^\| Feature \| (.+)$', tabla, re.M)[1]
    modelos = re.findall(r'Claude ([A-Za-z]+) ([0-9.]+)', nombres)
    doc = dict(fecha=dt.date.today().isoformat(), codex={}, claude={}, pendientes=[])
    for nombre in ids:
        familia = nombre.split('-')[-1]
        if familia not in GPT:
            doc['pendientes'].append(nombre)
            continue
        if familia in doc['codex']:
            raise ValueError('Familia ambigua')
        pagina = fetch(OPEN+'/'+nombre+'.md')
        if 'Model ID: `'+nombre+'`' not in pagina:
            raise ValueError('Identificador no confirmado')
        precios = pagina.split('### Text tokens')[1].split('\n##')[0]
        doc['codex'][familia] = [nombre] + [
            float(re.search(r'^\| '+k+r' \| \$([0-9.]+) \| 1M tokens', precios, re.M)[1])
            for k in ('Input', 'Output')]
    for nombre, version in modelos:
        familia = nombre.lower()
        if familia not in CLAUDE:
            doc['pendientes'].append(nombre+' '+version)
            continue
        fila = next(line for line in tabla.splitlines()
                    if line.startswith('| [Claude '+nombre+' '+version+']') and '/ MTok' in line)
        tarifas = re.findall(r'\$([0-9.]+) / MTok', fila)
        doc['claude'][familia] = ['claude-'+familia+'-'+version] + list(map(float, tarifas))
    return validar(doc)


def guardar(path, data):
    with tempfile.NamedTemporaryFile(dir=STATE, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


def actualizar(forzar=False):
    """Devuelve True solo si el catálogo queda al día."""
    STATE.mkdir(parents=True, mode=0o700, exist_ok=True)
    with (STATE/'lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Otra revisión está en curso. Esta no se ha hecho.', file=sys.stderr)
            return False
        hoy = dt.date.today()
        intento = STATE/'intento'
        if not forzar:
            if CACHE.exists() and (hoy - dt.date.fromtimestamp(CACHE.stat().st_mtime)).days < 7:
                return True
            if intento.exists() and intento.read_text() == str(hoy):
                print('Hoy ya hubo un intento sin éxito. Usa --ahora para repetirlo.', file=sys.stderr)
                return False
        guardar(intento, str(hoy).encode())
        try:
            doc = descargar()
            if CACHE.exists():
                guardar(STATE/'catalogo.bak', CACHE.read_bytes())
            guardar(CACHE, json.dumps(doc, indent=2).encode())
            mensaje = str(hoy)+' · revisión correcta. Pendientes: '+str(doc['pendientes'])
        except Exception as exc:
            mensaje = str(hoy)+' · revisión fallida. Se conserva la copia anterior. '+type(exc).__name__
            guardar(STATE/'estado.txt', mensaje.encode())
            raise
        guardar(STATE/'estado.txt', mensaje.encode())
        print(mensaje)
        return True


def aplicar(cat):
    """Fusiona tarifas e identificadores sin escribir en el proyecto."""
    if not CACHE.exists():
        return cat
    try:
        doc = validar(json.loads(CACHE.read_text()))
        if doc['fecha'] < cat['revisado']:
            return cat
    except (OSError, ValueError, TypeError, KeyError):
        print('Caché no válida. Se usa el catálogo instalado.', file=sys.stderr)
        return cat
    disponibles = set()
    try:
        cache = Path(os.environ.get('CODEX_HOME', Path.home()/'.codex'))/'models_cache.json'
        disponibles = {m['slug'] for m in json.loads(cache.read_text())['models']}
    except (OSError, ValueError, TypeError, KeyError):
        pass
    for host, familias in [('codex', GPT), ('claude', CLAUDE)]:
        for familia in familias:
            actual = cat['modelos'][host].get(familia)
            if not actual or familia in cat.get('fijos', []):
                continue
            nuevo, i, o = doc[host][familia]
            if host == 'claude':
                if actual[0] == familia:
                    cat['modelos'][host][familia] = [familia, i, o]
            elif actual[0] == nuevo or (nuevo in disponibles and
                    re.fullmatch(r'gpt-\d+(?:\.\d+)*-'+familia, actual[0]) and
                    list(map(int,nuevo.split('-')[1].split('.'))) >
                    list(map(int,actual[0].split('-')[1].split('.')))):
                cat['modelos'][host][familia] = [nuevo, i, o]
    cat['revisado'] = doc['fecha']
    return cat


def recuperar():
    """Si el equipo estaba apagado o no tiene temporizador, recuperar al usar la skill."""
    if os.getenv('ELIGE_SIN_RED') == '1' or (STATE/'desactivado').exists():
        return
    try:
        if CACHE.exists() and (dt.date.today()-dt.date.fromtimestamp(CACHE.stat().st_mtime)).days < 7:
            return
        intento = STATE/'intento'
        if intento.exists() and intento.read_text() == str(dt.date.today()):
            return
        import subprocess
        subprocess.Popen([sys.executable, '-I', str(Path(__file__).resolve())],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass


if __name__ == '__main__':
    if os.getenv('ELIGE_SIN_RED') == '1':
        print('Sin red por ELIGE_SIN_RED. No se ha revisado.', file=sys.stderr)
        sys.exit(3)
    sys.exit(0 if actualizar('--ahora' in sys.argv) else 3)
