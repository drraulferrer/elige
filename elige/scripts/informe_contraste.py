"""Informe de un contraste. Sale de los datos del expediente, no de lo que recuerde el asistente."""
NOMBRES = {'codex': 'Codex', 'claude': 'Claude'}
BASE = {'texto': 'se ve en el texto', 'calculo': 'recalculado por el auditor',
        'conocimiento': 'depende de lo que sabe el auditor y pide una fuente'}


def linea(texto):
    return ' '.join(str(texto).split())


def ficha(h):
    partes = [f'### {h["id"]} · {h["tipo"].replace("omision", "omisión")} · gravedad {h["gravedad"]}', '',
              f'> {linea(h["cita"])}', '', f'- **Problema:** {linea(h["problema"])}',
              f'- **Corrección propuesta:** {linea(h["correccion"]) or "ninguna"}', f'- **Base:** {BASE[h["base"]]}']
    if not h['localizada']:
        partes.append('- **Aviso:** el script no encontró esa cita literal; quien dirige tuvo que comprobar a qué se refiere')
    if h.get('objecion'):
        partes += [f'- **Objeción de quien dirige:** {linea(h["objecion"])}',
                   f'- **Réplica del auditor ({h.get("postura", "sin respuesta")}):** {linea(h.get("argumento", "no la hubo"))}']
    return partes + [f'- **Decisión:** {h["decision"]}. {linea(h["motivo"])}', '']


def consumo(e):
    coste = f', {e["coste_usd"]:.4f} USD de referencia' if isinstance(e.get('coste_usd'), (int, float)) else ''
    return (f'- Ronda {e["ronda"]}: {NOMBRES[e["destino"]]}, {e.get("modelo_real") or e["modelo"]}, esfuerzo {e["esfuerzo"]}, '
            f'{e["segundos"]} s, {e.get("entrada") or "?"} tokens de entrada y {e.get("salida") or "?"} de salida{coste}')


def redactar(exp):
    todos = exp['hallazgos']
    aceptados = [h for h in todos if h['decision'] == 'aceptado']
    discutidos = [h for h in todos if h.get('objecion')]
    rechazados = [h for h in todos if h['decision'] == 'rechazado' and h not in discutidos]
    doc = [f'# Contraste del {exp["fecha"]}', '',
           f'Dirige {NOMBRES[exp["origen"]]} y audita {NOMBRES[exp["auditor"]]}, sin saber quién hizo el trabajo. '
           f'Hallazgos: {len(todos)}. Aceptados: {len(aceptados)}. Discutidos: {len(discutidos)}. '
           f'Descartados por formato: {len(exp["descartados"])}.', '']
    if not todos:
        doc += ['El auditor no encontró problemas. Eso no prueba que el trabajo sea correcto.', '']
    for titulo, grupo in (('Lo que aportó el auditor', [h for h in aceptados if h not in discutidos]),
                          ('En qué discreparon', discutidos), ('Rechazados sin segunda ronda', rechazados)):
        if grupo:
            doc += [f'## {titulo}', ''] + [x for h in grupo for x in ficha(h)]
    if exp.get('segunda') == 'fallida':
        doc += ['La segunda ronda falló y no se repitió: esas decisiones se tomaron sin réplica.', '']
    if exp['cita_sigue']:
        doc += [f'**Por comprobar:** el texto señalado en {", ".join(exp["cita_sigue"])} sigue tal cual en el archivo final.', '']
    if exp['descartados']:
        doc += ['## Descartados por formato', ''] + [
            f'- Formato incompleto: {linea(h["problema"] or h["cita"] or "sin texto")}' for h in exp['descartados']] + ['']
    return '\n'.join(doc + ['## Consumo de la auditoría', ''] + [consumo(e) for e in exp['envios']] + [
        '', 'No incluye el gasto del chat que dirige ni el coste de Codex, que no lo comunica.', '', '## Límites', '',
        'El auditor solo recibió texto: no abrió fuentes, no navegó ni ejecutó código. Que los dos coincidan no demuestra '
        'que acierten.', ''])
