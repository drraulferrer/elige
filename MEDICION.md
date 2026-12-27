# ¿Ahorra Elige?

## Primera medición, 24 de diciembre de 2026

La hizo un usuario de Elige en Claude Code, con diez encargos inventados y una sesión nueva para cada uno. El coste es el que comunica el cliente a precios de referencia y suma el chat y el ayudante.

| Manera | Coste de las diez | Tiempo sumado | Correctas |
|---|---:|---:|---:|
| Directo en el chat, con Opus | 1,57 $ | 320 s | 10/10 |
| Elige decide (no delegó ninguna) | 1,82 $ | 352 s | 10/10 |
| Elige obligada a delegar en Claude | 2,76 $ | 686 s | 10/10 |
| Directo con Sonnet, sin Elige | 0,91 $ | 146 s | 10/10 |

Delegar salió más caro en las diez tareas. De los 2,76 dólares, 2,35 los gastó el chat que dirigía: con un ayudante gratuito habría costado un 50 % más que resolver allí mismo.

Eran tareas de menos de tres minutos, con una sola repetición, sin cruzar a Codex y con una variante de Elige anterior a la publicada, muy parecida. Queda por medir qué ocurre con problemas largos o difíciles, y al pasar de un chat con un modelo sencillo a otro más capaz.

## Cómo repetirla con tus tareas

1. Reúne 10-20 encargos reales, sin datos privados, repartidos entre las categorías que uses.
2. Haz cada uno dos veces, en sesiones nuevas y alternando el orden: directo en el chat y con Elige.
3. Apunta el consumo **total de la sesión**, no solo el del modelo delegado. El historial de Elige no incluye el chat principal.
4. Que alguien puntúe los resultados sin saber de dónde vienen.

| Encargo | Categoría | Vía | Consumo total | Minutos | ¿Válido a la primera? | Correcciones | Nota (0-10) |
|---|---|---|---:|---:|---|---:|---:|
| | | Directo | | | | | |
| | | Elige | | | | | |

**Regla propuesta:** decir que una categoría ahorra solo si, con Elige, el consumo total baja al menos un 15 % sin que bajen la nota ni los aciertos. Las categorías que no lo cumplan se resuelven en el chat. El 15 % es un punto de partida, no un dato.

# ¿Detecta más errores el contraste?

Medido el 27 de diciembre de 2026 con textos inventados y errores colocados a propósito: un presupuesto, un calendario, el resumen de un ensayo, un programa de curso, una ficha clínica y dos fragmentos de código, además de un texto sin errores. La primera tanda se revisó una vez y la segunda, más difícil, dos.

| Manera de revisar | Modelo | Primera tanda | Segunda tanda | Tiempo sumado |
|---|---|---:|---:|---:|
| "Repasa lo que acabas de hacer" | Sonnet | 16 de 16 | 35 de 36 | 253 s |
| Auditoría a ciegas, mismo proveedor | Sonnet | 16 de 16 | 35 de 36 | 335 s |
| Auditoría a ciegas, otro proveedor | GPT-6.2 Sol | 16 de 16 | 36 de 36 | 241 s |

**Con estos textos no hay una diferencia que justifique el contraste.** Un error entre 36 puede ser azar, y los dos modelos tampoco son equivalentes. Las dos auditorías a ciegas dejaron el texto sin errores como estaba; el repaso le puso dos reparos menores.

La comparación favorece al repaso: se hizo en una sesión nueva, sin el razonamiento de quien escribió el texto, que es justo lo que puede ocultar un error a su autor. Además son textos de menos de una página, y tanto los errores como los patrones que los cuentan los preparó un modelo de Claude. Falta medirlo con trabajos largos y con errores que nadie haya colocado.

La medición cambió el diseño. La primera versión descartaba los hallazgos cuya cita no aparecía literal en el texto, y así perdió siete aciertos: cuatro del repaso y tres de la auditoría de Claude. Ahora solo avisa.

`python3 medicion/medir_contraste.py casos_dificiles 2 salida.json` repite la segunda tanda y gasta 18 llamadas. Con `0` en vez de `2` vuelve a contar unas respuestas ya guardadas, sin gastar.
