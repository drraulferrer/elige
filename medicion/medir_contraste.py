"""GASTA CUOTA: de 15 a 18 llamadas. Cuenta cuántos errores colocados detecta cada manera de revisar.

Uso: python3 medicion/medir_contraste.py casos|casos_dificiles REPETICIONES resultados.json
     Con REPETICIONES 0 no llama a nadie: vuelve a puntuar las respuestas ya guardadas."""
from concurrent.futures import ProcessPoolExecutor
import importlib, json, multiprocessing, pathlib, re, sys, tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/'elige/scripts'))
import contraste, elegir, historial
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
CASOS = importlib.import_module(sys.argv[1]).CASOS

FORMATO = contraste.AUDITORIA[contraste.AUDITORIA.index('Devuelve únicamente'):]
AUTOR = ('Este es un trabajo que acabas de terminar. Repásalo antes de entregarlo y di qué corregirías. '
         'No uses herramientas.\n\n') + FORMATO
METODOS = {'repaso propio, Claude': ('claude', AUTOR), 'a ciegas, Claude': ('claude', contraste.AUDITORIA),
           'a ciegas, Codex': ('codex', contraste.AUDITORIA)}


def una(trabajo):
    metodo, caso = trabajo
    auditor, plantilla = METODOS[metodo]
    c = CASOS[caso]
    cat = elegir.cargar()
    _, modelo, _ = elegir.elegir(cat, 'claude', c['tipo'], auditor)
    msg = plantilla.format(marca='==medicion', encargo=c['encargo'], entrega=c['entrega'])
    base = dict(metodo=metodo, caso=caso, modelo=modelo, colocados=len(c['errores']))
    try:
        crudos, uso = elegir.delegar(origen='claude', destino=auditor, modelo=modelo, tipo=c['tipo'], modo='medicion',
                                     motivo='medición', cat=cat, msg=msg, limite=240,
                                     al_recibir=lambda t: contraste.extraer(t, 'hallazgos'))
    except SystemExit as e:
        return dict(base, fallo=str(e))
    return dict(base, crudos=crudos, uso=uso)


def puntuar(fila):
    if 'fallo' in fila:
        return fila
    c = CASOS[fila['caso']]
    buenos, malos = contraste.clasificar(fila['crudos'], c['encargo'], c['entrega'])
    texto = lambda h: h['cita']+' '+h['problema']
    vistos = [n for n, r in c['errores'].items() if any(re.search(r, texto(h), re.I) for h in buenos)]
    otros = [h for h in buenos if not any(re.search(r, texto(h), re.I) for r in c['errores'].values())]
    return dict(fila, vistos=vistos, otros=otros, descartados=malos, sin_localizar=sum(not h['localizada'] for h in buenos))


def main():
    salida = pathlib.Path(sys.argv[3])
    if sys.argv[2] == '0':
        filas = json.loads(salida.read_text(encoding='utf-8'))
    else:
        with tempfile.TemporaryDirectory() as d:
            historial.archivo = lambda: pathlib.Path(d)/'medicion.jsonl'  # la medición no ensucia el historial real
            # Las señales solo se pueden atender desde el hilo principal: cada llamada va en su proceso.
            with ProcessPoolExecutor(6, mp_context=multiprocessing.get_context('fork')) as ex:
                filas = list(ex.map(una, [(m, c) for _ in range(int(sys.argv[2])) for c in CASOS for m in METODOS]))
        salida.write_text(json.dumps(filas, ensure_ascii=False, indent=1)+'\n', encoding='utf-8')
    filas = [puntuar(x) for x in filas]
    for m in METODOS:
        f = [x for x in filas if x['metodo'] == m and 'fallo' not in x]
        print(m, '·', sorted({x['modelo'] for x in f}), '·', sum(len(x['vistos']) for x in f), 'de',
              sum(x['colocados'] for x in f), '· otros', sum(len(x['otros']) for x in f), '· sin localizar',
              sum(x['sin_localizar'] for x in f), '·', round(sum(x['uso']['segundos'] for x in f)), 's · USD',
              round(sum(x['uso'].get('coste_usd') or 0 for x in f), 3), '· fallos', sum('fallo' in x for x in filas if x['metodo'] == m))
        for x in f:
            print('   ', x['caso'], len(x['vistos']), '/', x['colocados'], '| faltan', [n for n in CASOS[x['caso']]['errores'] if n not in x['vistos']],
                  '| otros', [h['problema'][:160] for h in x['otros']])
    print([x['fallo'][:300] for x in filas if 'fallo' in x])


if __name__ == '__main__':
    main()
