"""Registro local de delegaciones, sin contenido del encargo."""
import argparse
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import uuid


def proyecto():
    cwd = Path.cwd().resolve()
    return next((d for d in (cwd, *cwd.parents) if (d / '.git').exists()), cwd)


def chat(host):
    key = 'CLAUDE_CODE_SESSION_ID' if host == 'claude' else 'CODEX_THREAD_ID'
    sid = os.environ.get(key)
    return hashlib.sha256((host + ':' + sid).encode()).hexdigest()[:24] if sid else None


def archivo():
    key = hashlib.sha256(os.fsencode(proyecto())).hexdigest()
    return Path.home() / '.local' / 'state' / 'elige' / (key + '.jsonl')


class Registro:
    def __init__(self, **datos):
        self.datos = dict(datos, chat=chat(datos['origen']), id=uuid.uuid4().hex[:12],
                          fecha=datetime.datetime.now().astimezone().isoformat(timespec='seconds'))
        self.inicio = time.monotonic()
        self.guardar('iniciada')

    def guardar(self, estado, **consumo):
        try:
            path = archivo()
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            data = dict(self.datos, **consumo, estado=estado, segundos=round(time.monotonic()-self.inicio, 2))
            fd = os.open(path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
            with os.fdopen(fd, 'ab') as f:
                f.write((json.dumps(data)+'\n').encode())
        except OSError:
            print('No se pudo guardar el historial local. Comprueba los permisos.', file=sys.stderr)


def informe():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dias', type=int, default=0, help='0 incluye todo')
    parser.add_argument('--chat', choices=['codex','claude'])
    args = parser.parse_args()
    sesion = chat(args.chat) if args.chat else None
    if args.chat and not sesion:
        sys.exit('El cliente no ha facilitado el ID del chat. Prueba historial proyecto.')
    registros = {}
    if archivo().exists():
        with archivo().open() as f:
            for linea in f:
                try:
                    dato = json.loads(linea)
                    registros[dato['id']] = dato
                except (ValueError, KeyError):
                    print('Se omitió una entrada dañada.', file=sys.stderr)
    hoy = datetime.date.today()
    filas = [r for r in registros.values() if not args.dias or
             (hoy - datetime.date.fromisoformat(r['fecha'][:10])).days < args.dias]
    if sesion:
        filas = [r for r in filas if r.get('chat') == sesion]
    print('# Delegaciones ·', proyecto().name, '· Chat actual' if sesion else '· Proyecto')
    print()
    print('Total',len(filas),'· Con respuesta',sum(r['estado']=='respuesta' for r in filas),
          '· Con error',sum(r['estado']=='error' for r in filas),
          '· Sin cierre',sum(r['estado']=='iniciada' for r in filas))
    for (origen, destino, modelo), n in collections.Counter(
            (r['origen'],r['destino'],r['modelo']) for r in filas).most_common():
        print(f'- {origen} → {destino} ({modelo}) · {n}')
    if not filas:
        return
    print('\n| Fecha local | ID | Categoría | Ruta | Modelo solicitado | Efectivo | Esfuerzo | Motivo | Estado | Tokens entrada / salida | s |')
    print('|---|---|---|---|---|---|---|---|---|---:|---:|')
    for r in reversed(filas):
        tokens = '%s / %s' % tuple(r.get(k) if r.get(k) is not None else '-' for k in ('tokens_entrada', 'tokens_salida'))
        datos = dict(r, tokens=tokens, efectivo=r.get('modelo_efectivo') or 'sin confirmar', esfuerzo=r.get('esfuerzo', '-'))
        print('| {fecha} | {id} | {tipo} | {origen} → {destino} | {modelo} | {efectivo} | {esfuerzo} | {motivo} | {estado} | {tokens} | {segundos} |'.format(**datos))


if __name__ == '__main__':
    informe()
