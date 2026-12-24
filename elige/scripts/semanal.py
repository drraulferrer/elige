"""Revisión voluntaria de precios públicos. No ejecuta clientes ni código descargado."""
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlparse
from urllib.request import Request, urlopen

STATE = Path.home() / '.local/state/elige/semanal'
CACHE = STATE / 'precios.json'
ESTADO = STATE / 'estado.json'
OPEN = 'https://developers.openai.com/api/docs/models'
ANTH = 'https://platform.claude.com/docs/en/models/overview.md'
FAMILIAS = dict(codex=('luna', 'terra', 'sol', 'astra'), claude=('haiku', 'sonnet', 'opus', 'fable'))


def leer(url):
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; Elige/1.1)'}), timeout=15) as response:
        final = urlparse(response.url)
        if final.scheme != 'https' or final.hostname != urlparse(url).hostname:
            raise ValueError('Redirección inesperada')
        return response.read(1500000).decode()


def version(nombre):
    return [int(n) for n in re.search(r'\d+(?:\.\d+)*', nombre)[0].split('.')]


def validar(host, dato):
    dt.date.fromisoformat(dato['fecha'])
    if not dato['modelos']:
        raise ValueError('Sin modelos')
    for familia, (nombre, entrada, salida) in dato['modelos'].items():
        patron = (r'gpt-\d+(?:\.\d+)*-' + familia if host == 'codex'
                  else 'claude-' + familia + r'-\d+(?:\.\d+)*')
        if (familia not in FAMILIAS[host] or not re.fullmatch(patron, nombre)
                or not all(0 < x < 10000 for x in (entrada, salida))):
            raise ValueError('Datos no válidos para ' + familia)
    return dato


def recientes(host, candidatos):
    """Una entrada por familia: la versión más alta. El resto queda pendiente."""
    elegidos, pendientes = {}, []
    for familia, nombre in candidatos:
        if familia not in FAMILIAS[host]:
            pendientes.append(nombre)
        elif familia not in elegidos or version(nombre) > version(elegidos[familia]):
            elegidos[familia] = nombre
    return elegidos, pendientes


def descargar_codex(fetch):
    destacados = fetch(OPEN+'.md').split('## Featured models')[1].split('\n## ')[0]
    ids = re.findall(r'/api/docs/models/(gpt-[a-z0-9.-]+)\.md\)', destacados)
    elegidos, pendientes = recientes('codex', [(n.split('-')[-1], n) for n in ids])
    modelos = {}
    for familia, nombre in elegidos.items():
        pagina = fetch(OPEN+'/'+nombre+'.md')
        if 'Model ID: `'+nombre+'`' not in pagina:
            raise ValueError('Identificador no confirmado')
        precios = pagina.split('### Text tokens')[1].split('\n##')[0]
        modelos[familia] = [nombre] + [
            float(re.search(r'^\| '+k+r' \| \$([0-9.]+) \| 1M tokens', precios, re.M)[1])
            for k in ('Input', 'Output')]
    return modelos, pendientes


def descargar_claude(fetch):
    tabla = fetch(ANTH)
    nombres = re.search(r'^\| Feature \| (.+)$', tabla, re.M)[1]
    vistos = re.findall(r'Claude ([A-Za-z]+) ([0-9.]+)', nombres)
    elegidos, pendientes = recientes('claude', [(n.lower(), 'claude-'+n.lower()+'-'+v) for n, v in vistos])
    modelos = {}
    for familia, nombre in elegidos.items():
        rotulo = '| [Claude '+familia.capitalize()+' '+nombre.split('-')[-1]+']'
        fila = next((x for x in tabla.splitlines() if x.startswith(rotulo) and '/ MTok' in x), None)
        if fila is None:
            raise ValueError('Sin tarifa para ' + familia)
        entrada, salida = map(float, re.findall(r'\$([0-9.]+) / MTok', fila))
        modelos[familia] = [nombre, entrada, salida]
    return modelos, pendientes


def guardar(path, data):
    with tempfile.NamedTemporaryFile(dir=STATE, delete=False) as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False).encode())
    os.replace(f.name, path)


def cargar_json(path):
    try:
        d = json.loads(path.read_text(encoding='utf-8'))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def toca():
    """Un intento al día como máximo; nada si los dos proveedores tienen menos de siete días."""
    estado, hoy = cargar_json(ESTADO), dt.date.today()
    if estado.get('intento') == str(hoy):
        return False
    try:
        fechas = [dt.date.fromisoformat(cargar_json(CACHE)[h]['fecha']) for h in FAMILIAS]
        return (hoy - min(fechas)).days >= 7
    except (KeyError, TypeError, ValueError):
        return True


def actualizar(forzar=False, fetch=leer):
    """Cada proveedor por separado: el fallo de uno no bloquea al otro. Devuelve los fallos."""
    STATE.mkdir(parents=True, mode=0o700, exist_ok=True)
    with (STATE/'lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Ya hay otra revisión en curso.')
            return {'revisión': 'otra en curso'}
        if not forzar and not toca():
            return cargar_json(ESTADO).get('fallos') or {}  # el intento fallido de hoy no cuenta como revisión
        hoy = str(dt.date.today())
        doc, fallos, pendientes = cargar_json(CACHE), {}, []
        guardar(ESTADO, dict(intento=hoy, fallos={'revisión': 'sin terminar'}, pendientes=[]))
        for host, bajar in (('codex', descargar_codex), ('claude', descargar_claude)):
            try:
                modelos, otros = bajar(fetch)
                doc[host] = validar(host, dict(fecha=hoy, modelos=modelos))
                pendientes += otros
            except Exception as exc:
                fallos[host] = type(exc).__name__ + ': ' + str(exc)[:200]
        if len(fallos) < 2:
            guardar(CACHE, doc)
        guardar(ESTADO, dict(intento=hoy, fallos=fallos, pendientes=pendientes))
        print(hoy, '· fallos:', fallos or 'ninguno', '· sin clasificar:', pendientes or 'ninguno')
        return fallos


def aviso():
    fallos = cargar_json(ESTADO).get('fallos')
    if fallos and (STATE/'activado').exists():
        return 'La última revisión de precios falló en: ' + ', '.join(fallos) + '. Se usan los datos anteriores.'


def aplicar(cat):
    """Fusiona precios sin escribir en el proyecto. Nunca toca la fecha de revisión de las rutas."""
    doc, usadas = cargar_json(CACHE), []
    disponibles = set()
    try:
        cache = Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex')/'models_cache.json'
        disponibles = {m['slug'] for m in json.loads(cache.read_text(encoding='utf-8'))['models']}
    except (OSError, ValueError, TypeError, KeyError):
        pass
    for host in FAMILIAS:
        if host not in doc:
            continue
        try:
            dato = validar(host, doc[host])
        except (ValueError, TypeError, KeyError, AttributeError):
            print('Precios guardados no válidos para', host+'. Se usa el catálogo instalado.', file=sys.stderr)
            continue
        if dato['fecha'] < cat['precios_revisados']:
            continue
        usadas.append(dato['fecha'])
        for familia, (nuevo, i, o) in dato['modelos'].items():
            actual = cat['modelos'][host].get(familia)
            if not actual or familia in cat.get('fijos', []):
                continue
            if host == 'claude':
                if actual[0] == familia:
                    cat['modelos'][host][familia] = [familia, i, o]
            elif actual[0] == nuevo or (nuevo in disponibles and
                    re.fullmatch(r'gpt-\d+(?:\.\d+)*-'+familia, actual[0]) and version(nuevo) > version(actual[0])):
                cat['modelos'][host][familia] = [nuevo, i, o]
    if len(usadas) == 2:
        cat['precios_revisados'] = min(usadas)
    return cat


def recuperar():
    """Solo si el usuario activó la revisión: la recupera si el equipo estaba apagado."""
    if os.getenv('ELIGE_SIN_RED') == '1' or not (STATE/'activado').exists() or not toca():
        return
    try:
        subprocess.Popen([sys.executable, '-I', str(Path(__file__).resolve())],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass


if __name__ == '__main__':
    if os.getenv('ELIGE_SIN_RED') == '1':
        sys.exit('ELIGE_SIN_RED=1: no se consulta la red.')
    sys.exit(1 if actualizar('--ahora' in sys.argv) else 0)
