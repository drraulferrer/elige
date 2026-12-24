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

    def segundos(self):
        return round(time.monotonic()-self.inicio, 2)

    def guardar(self, estado, **uso):
        try:
            path = archivo()
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            data = dict(self.datos, **uso, estado=estado, segundos=self.segundos())
            fd = os.open(path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600)
            with os.fdopen(fd, 'ab') as f:
                f.write((json.dumps(data)+'\n').encode())
        except OSError:
            print('No se pudo guardar el historial local. Comprueba los permisos.', file=sys.stderr)


CAMPOS = ('origen destino modelo modelo_real esfuerzo tipo motivo estado segundos entrada salida coste_usd').split()


def suma(filas, campo):
    return sum(r[campo] for r in filas if isinstance(r[campo], (int, float)))


def informe():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dias', type=int, default=0, help='0 incluye todo')
    parser.add_argument('--chat', choices=['codex','claude'])
    args = parser.parse_args()
    if args.dias < 0:
        sys.exit('--dias no puede ser negativo.')
    sesion = chat(args.chat) if args.chat else None
    if args.chat and not sesion:
        sys.exit('El cliente no ha facilitado el ID del chat. Prueba historial proyecto.')
    registros = {}
    if archivo().exists():
        with archivo().open(encoding='utf-8') as f:
            for linea in f:
                try:
                    dato = json.loads(linea)
                    datetime.date.fromisoformat(dato['fecha'][:10])
                    registros[dato['id']] = dict(dict.fromkeys(CAMPOS, '-'), **{k: v for k, v in dato.items() if v is not None})
                except (ValueError, KeyError, TypeError):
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
          '· Canceladas',sum(r['estado']=='cancelada' for r in filas),
          '· Sin cierre',sum(r['estado']=='iniciada' for r in filas))
    print('Tokens de entrada',suma(filas,'entrada'),'· de salida',suma(filas,'salida'),
          '· Coste de referencia comunicado por Claude', f"{suma(filas,'coste_usd'):.4f} USD")
    print('No incluye lo que gasta el chat principal ni el coste de Codex, que no lo comunica.')
    for (origen, destino, modelo), n in collections.Counter(
            (r['origen'],r['destino'],r['modelo']) for r in filas).most_common():
        print(f'- {origen} → {destino} ({modelo}) · {n}')
    if not filas:
        return
    print('\n| Fecha local | ID | Categoría | Ruta | Modelo pedido | Modelo real | Esfuerzo | Motivo | Estado | s | Entrada | Salida | USD |')
    print('|---|---|---|---|---|---|---|---|---|---:|---:|---:|---:|')
    for r in reversed(filas):
        print('| {fecha} | {id} | {tipo} | {origen} → {destino} | {modelo} | {modelo_real} | {esfuerzo} | {motivo} | {estado} | {segundos} | {entrada} | {salida} | {coste_usd} |'.format(**r))


if __name__ == '__main__':
    informe()
