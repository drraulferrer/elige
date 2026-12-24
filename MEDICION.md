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
