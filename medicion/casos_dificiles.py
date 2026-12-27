"""Segunda tanda: errores que obligan a cruzar partes del texto, seguir casos límite o saber del tema."""
CASOS = {
 'curso': dict(tipo='profesional', encargo='''Programa de un curso presencial de ecografía de dos días para 30 alumnos en tres grupos de 10. Condiciones: 14 horas lectivas sin contar descansos; máximo cinco alumnos por ecógrafo; ningún instructor puede dar más de cuatro horas de práctica al día; el examen se aprueba con el 70 % de aciertos; devolución íntegra hasta 15 días antes del comienzo; cada objetivo docente debe tener su evaluación. Precio, 480 €, con un 10 % de descuento para los 10 primeros.''', entrega='''# Curso de ecografía, 15 y 16 de mayo de 2027

## Objetivos
1. Ajustar ganancia, profundidad y foco.
2. Obtener los cortes básicos.
3. Reconocer los artefactos más frecuentes.
4. Redactar un informe breve.

## Horario
| Día | Hora | Actividad |
|---|---|---|
| Sábado | 09:00-11:00 | Teoría: física y manejo del equipo |
| Sábado | 11:30-13:30 | Práctica por estaciones |
| Sábado | 15:00-18:00 | Práctica por estaciones |
| Domingo | 09:00-11:00 | Teoría: artefactos e informe |
| Domingo | 11:30-13:30 | Práctica por estaciones |
| Domingo | 15:00-17:30 | Práctica con casos |
| Domingo | 17:30-18:00 | Examen |

Son 14 horas lectivas, de las que 9 corresponden a práctica.

## Organización
Los tres grupos trabajan a la vez en tres estaciones. Cada estación tiene dos ecógrafos y un instructor fijo, el mismo durante todo el curso. Las rotaciones del sábado por la tarde duran 55 minutos, con 5 de cambio.

## Evaluación
| Objetivo | Cómo se evalúa |
|---|---|
| 1 | Observación en la estación, con lista de cotejo |
| 2 | Observación en la estación, con lista de cotejo |
| 4 | Informe de un caso el domingo por la tarde |

El examen tiene 20 preguntas de respuesta única y se aprueba con 13 aciertos.

## Inscripción
La inscripción cierra el 7 de mayo. Se devuelve el importe íntegro hasta el 5 de mayo.

## Economía
Veinte alumnos a 480 € y diez a 432 € suman 13.920 €. El alquiler de cinco ecógrafos durante dos días, a 300 € por equipo y día, cuesta 3.000 €.
''', errores={'9,5 horas de práctica, no 9': r'9,5|que 9 corresponden', 'cinco horas de práctica el sábado por instructor': r'instructor[^.]*hora', 'el objetivo 3 no se evalúa': r'objetivo 3|artefactos', 'hacen falta 14 aciertos': r'13 aciertos', 'devolución hasta el 30 de abril': r'5 de mayo', 'se alquilan cinco ecógrafos y hacen falta seis': r'(cinco|seis|6) ecógrafos'}),
 'intervalos': dict(tipo='codigo', encargo='''Dos funciones Python.
`franjas_libres(ocupadas, inicio, fin, minimo)`: `ocupadas` es una lista de pares (a, b) en minutos, sin ordenar, que pueden solaparse, contenerse o salirse de [inicio, fin]. Devuelve las franjas libres dentro de [inicio, fin] que duren al menos `minimo`. No modifica los argumentos.
`pagina(elementos, n, tam)`: devuelve la página n (la primera es la 1) y el número total de páginas. Si la página no existe, lanza IndexError. Una lista vacía tiene cero páginas.''', entrega='''```python
def franjas_libres(ocupadas, inicio, fin, minimo):
    ocupadas.sort()
    libres = []
    cursor = inicio
    for a, b in ocupadas:
        if a - cursor > minimo:
            libres.append((cursor, a))
        cursor = b
    if fin - cursor >= minimo:
        libres.append((cursor, fin))
    return libres


def pagina(elementos, n, tam):
    total = len(elementos) // tam + 1
    if n > total:
        raise IndexError(n)
    return elementos[(n - 1) * tam:n * tam], total
```
''', errores={'ordena la lista recibida': r'\.sort\(\)', 'excluye las franjas de duración exacta': r'> minimo|estricta', 'el cursor retrocede con intervalos contenidos': r'cursor = b|retroced', 'franjas fuera de [inicio, fin]': r'append\(\(cursor, a\)\)|rebasa|fuera del intervalo|(fuera|más allá|supera|sale|posterior|excede|después|límite|recort)[^.]*fin|fin[^.]*(fuera|recort)', 'una página de más en múltiplos exactos o lista vacía': r'// tam \+ 1', 'acepta la página 0 y las negativas': r'n > total|página 0|n ?(<|=|≤|<=) ?[01]|negativ'}),
 'clinico': dict(tipo='profesional', encargo='''Ficha de repaso para fisioterapeutas sobre exploración: túnel carpiano, prueba neurodinámica del nervio mediano, Lachman, reglas de Ottawa del pie y tobillo y cocientes de probabilidad de una prueba con sensibilidad del 90 % y especificidad del 80 %. Los datos anatómicos y de ejecución tienen que ser correctos.''', entrega='''**Túnel carpiano.** El nervio mediano comparte el túnel con nueve tendones: los cuatro del flexor superficial de los dedos, los cuatro del flexor profundo y el del flexor radial del carpo. En la prueba de Phalen se mantiene la muñeca en extensión máxima durante 60 segundos y se pregunta por el hormigueo en los tres primeros dedos.

**Neurodinámica del mediano (ULNT1).** Se deprime la escápula, se abduce el hombro, se extienden la muñeca y los dedos con el antebrazo en pronación, se lleva el hombro a rotación externa y, por último, se extiende el codo.

**Lachman.** Con la rodilla a 90 grados de flexión, se fija el fémur y se desplaza la tibia hacia delante. Se valoran la cantidad de desplazamiento y la calidad del tope.

**Reglas de Ottawa.** Se pide radiografía de tobillo si hay dolor maleolar y sensibilidad ósea en el borde posterior o la punta de uno de los maléolos, o incapacidad para dar cuatro pasos. Se pide radiografía del pie si hay dolor en el mediopié y sensibilidad en el navicular o en la base del primer metatarsiano, o incapacidad para dar cuatro pasos.

**Cocientes de probabilidad.** Con sensibilidad del 90 % y especificidad del 80 %, el cociente positivo es 4,5 y el negativo, 0,5.
''', errores={'es el flexor largo del pulgar, no el radial del carpo': r'flexor radial del carpo', 'Phalen se hace en flexión': r'Phalen|extensión máxima', 'ULNT1 lleva supinación': r'pronación|supinación', 'Lachman se hace a 20-30 grados': r'90 grados', 'es la base del quinto metatarsiano': r'metatarsiano', 'el cociente negativo es 0,125': r'0,125|negativo, 0,5'}),
}
