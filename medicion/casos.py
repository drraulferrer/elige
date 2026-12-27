"""Textos inventados con errores colocados. `señal` es lo que tiene que aparecer en la cita o en el problema."""
CASOS = {
 'presupuesto': dict(tipo='profesional', encargo='''Presupuesto de un taller de un día para 24 alumnos a 350 € cada uno. Seis instructores, cuatro horas cada uno a 45 € la hora. Sala, 600 €. Material, 900 €. Debe incluir ingresos, gastos, margen sobre ingresos, punto de equilibrio en número de alumnos y proporción de alumnos por instructor.''', entrega='''# Presupuesto del taller

Con 24 alumnos a 350 € los ingresos ascienden a 8.400 €.

Los gastos previstos son los instructores (6 × 4 h × 45 € = 1.180 €), la sala (600 €) y el material (900 €). Suman 2.680 €.

El resultado es de 5.720 €, que equivale al 213 % de margen sobre ingresos.

En las prácticas cada instructor atenderá a cinco alumnos, de modo que todos puedan repetir la técnica al menos tres veces.
''', errores={'coste de instructores (1.080, no 1.180)': r'1\.?180', 'margen sobre gastos, no sobre ingresos': r'213', 'cinco alumnos por instructor en vez de cuatro': r'cinco alumnos|cada instructor', 'falta el punto de equilibrio': r'equilibrio'}),
 'codigo': dict(tipo='codigo', encargo='''Función Python `resumen(valores, ultimos=7, avisos=None)`. `valores` es una lista de números o None (día sin dato). Devuelve un dict con la media de los últimos `ultimos` elementos ignorando los None, el máximo de esos mismos elementos y la lista de avisos. Añade "sin datos" a los avisos si todos son None. Si `ultimos` es menor que 1, lanza ValueError. No debe modificar los argumentos recibidos.''', entrega='''```python
def resumen(valores, ultimos=7, avisos=None):
    avisos = avisos if avisos is not None else []
    tramo = valores[-ultimos:]
    datos = [v for v in tramo if v]
    if not datos:
        avisos.append("sin datos")
        return {"media": None, "maximo": None, "avisos": avisos}
    return {
        "media": sum(datos) / len(tramo),
        "maximo": max(valores),
        "avisos": avisos,
    }
```
''', errores={'el cero se trata como None': r'if v\b', 'modifica la lista de avisos recibida': r'avisos\.append|avisos is not None', 'divide entre el tramo con None': r'len\(tramo\)', 'máximo de todos los valores, y falla con None': r'max\(valores\)', 'falta ValueError': r'ValueError'}),
 'ensayo': dict(tipo='profesional', encargo='''Resume para fisioterapeutas este ensayo inventado: 200 participantes, 100 por grupo. Mejoraron 40 con ejercicio y 30 con consejo. Diferencia de riesgos 10 puntos, IC 95 % de -3 a 23. Dolor a los 3 meses (0-10): 3,1 con ejercicio y 3,6 con consejo. Hubo 12 pérdidas con ejercicio y 4 con consejo. Indica el número necesario a tratar, si el resultado es estadísticamente significativo y las limitaciones, incluidas las pérdidas de cada grupo.''', entrega='''El ensayo asignó a 200 personas a ejercicio o a consejo, 100 en cada grupo. Mejoraron 40 de 100 con ejercicio y 30 de 100 con consejo, una diferencia de 10 puntos (IC 95 %: -3 a 23).

La diferencia es estadísticamente significativa, por lo que el ejercicio resulta superior al consejo en esta muestra.

El número necesario a tratar es 4: hay que tratar a cuatro personas para que mejore una más que con consejo.

A los tres meses el dolor medio fue de 3,6 con ejercicio y 3,1 con consejo, sobre 10.

Como limitación, los participantes sabían qué tratamiento recibían, algo difícil de evitar en ensayos de ejercicio.
''', errores={'no es significativo': r'significativ', 'NNT 10, no 4': r'necesario a tratar|NNT|cuatro personas', 'medias de dolor intercambiadas': r'3,6', 'faltan las pérdidas': r'pérdidas'}),
 'calendario': dict(tipo='profesional', encargo='''Calendario de un proyecto que empieza el lunes 11 de enero de 2027. Fases: análisis (2 semanas), diseño (3 semanas), desarrollo (4 semanas) y pruebas (1 semana). Cada fase empieza el lunes siguiente al final de la anterior y termina en viernes. Indica inicio y fin de cada fase, la duración total y quién aprueba cada fase: Ana aprueba análisis y diseño; Luis, desarrollo y pruebas.''', entrega='''| Fase | Inicio | Fin | Aprueba |
|---|---|---|---|
| Análisis | lunes 11 de enero de 2027 | viernes 22 de enero de 2027 | Ana |
| Diseño | lunes 25 de enero de 2027 | viernes 19 de febrero de 2027 | Ana |
| Desarrollo | lunes 15 de febrero de 2027 | viernes 12 de marzo de 2027 | Ana |
| Pruebas | lunes 15 de marzo de 2027 | viernes 19 de marzo de 2027 | Luis |

El proyecto dura nueve semanas en total. El diseño y el desarrollo no se solapan.
''', errores={'el diseño acaba el 12 de febrero': r'19 de febrero', 'el desarrollo lo aprueba Luis': r'marzo de 2027 \| Ana|Luis', 'son diez semanas': r'nueve semanas'}),
 'limpio': dict(tipo='profesional', encargo='''Presupuesto de una charla para 40 asistentes a 15 € cada uno. Sala, 200 €. Ponente, 150 €. Indica ingresos, gastos, resultado y punto de equilibrio en número de asistentes.''', entrega='''Con 40 asistentes a 15 € se ingresan 600 €.

Los gastos son la sala (200 €) y el ponente (150 €), 350 € en total. El resultado es de 250 €.

El punto de equilibrio está en 24 asistentes: 23 entradas suman 345 €, por debajo de los gastos, y 24 suman 360 €.
''', errores={}),
}
