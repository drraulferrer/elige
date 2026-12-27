# Elige

Elige modelo y nivel de esfuerzo para una tarea en Codex o Claude Code, sin cambiar el modelo del chat principal. Puedes quedarte en tu proveedor o pedir expresamente que participe el otro.

**¿Ahorra? En la única medición disponible, no.** Un usuario hizo las mismas diez tareas cortas de varias maneras en Claude Code: resolverlas en el chat costó 1,57 dólares y delegarlas, 2,76 (un 76 % más), porque alguien tiene que preparar el encargo, abrir otro modelo y revisar lo que vuelve. Empezar el chat directamente en Sonnet costó 0,91. Si buscas gastar menos, pide `--plan` y abre un chat nuevo con el modelo que te indique. Delegar sirve para recurrir a un modelo más capaz o pedir una segunda opinión. Los datos, sus límites y la forma de repetir la prueba están en [MEDICION.md](MEDICION.md).

## Cómo funciona

**Con los dos programas y `--auto`**, compara el candidato de cada proveedor y escoge el de menor precio de referencia. En el ejemplo, una migración pedida desde Codex acaba en Opus, y Codex revisa la propuesta antes de aplicarla.

![Elige con los dos servicios: un personaje sostiene una balanza con Astra, de Codex, y Opus, de Claude; pesa menos Opus, así que a Claude le llega solo el texto necesario y vuelve una propuesta que Codex revisa y aplica](docs/elige-1-con-los-dos.png)

**Desde Codex**, sin pedir nada más, la elección depende de la dificultad y no sale de Codex.

![Elige solo con Codex: cuatro martillos de menor a mayor, Luna, Terra, Sol y Astra; para crear pruebas de una función el personaje descuelga Sol](docs/elige-2-solo-codex.png)

**Desde Claude Code**, lo mismo con sus modelos.

![Elige solo con Claude Code: cuatro martillos de menor a mayor, Haiku, Sonnet, Opus y Fable; para crear pruebas de una función el personaje descuelga Sonnet](docs/elige-3-solo-claude.png)

Los dibujos recogen el catálogo del 23 de diciembre de 2026.

<sub>Estilo de los dibujos basado en [Ian Xiaohei Illustrations](https://github.com/helloianneo/ian-xiaohei-illustrations), de Ian (licencia MIT).</sub>

## Instalación

Necesitas macOS o Linux, Python 3.9 o posterior y al menos uno de los dos programas de terminal con la sesión iniciada.

```sh
git clone https://github.com/drraulferrer/elige.git
cd elige
sh instalar.sh instalar usuario
```

Abre una sesión nueva. Para un solo proyecto, ejecuta desde su carpeta `sh /ruta/al/clon/instalar.sh instalar proyecto`. Instalar no programa nada ni usa la red, salvo que ya tuvieras activada la revisión semanal: entonces la renueva.

| Después | Orden |
|---|---|
| Renovarla (guarda la anterior) | `sh instalar.sh actualizar usuario` |
| Retirarla (la aparta, no la borra) | `sh instalar.sh desinstalar usuario` |
| Revisión semanal de precios, opcional | `sh instalar.sh activar` / `desactivar` |

## Uso

Empieza por `--plan`: enseña la elección sin enviar nada. En Codex cambia `/elige` por `$elige`.

| Qué quieres hacer | Escribe |
|---|---|
| Ver qué elegiría, **sin delegar** | `/elige --plan migra UIKit a SwiftUI` |
| Delegar sin salir de tu proveedor | `/elige crea pruebas para esta función` |
| Comparar los dos proveedores; puede cruzar | `/elige --auto crea pruebas para esta función` |
| Pedirlo al otro proveedor | `/elige --codex revisa este algoritmo` o `$elige --claude revisa este algoritmo` |
| Hacerlo aquí y que el otro lo audite a ciegas | `/elige --contraste prepara el presupuesto del curso` |
| Ver lo delegado en el proyecto o en este chat | `/elige --historial` o `/elige --historial chat 7` |
| Guardar ese historial en Markdown | `/elige --informe proyecto 30` |
| Revisar qué modelo toca a cada tarea | `/elige --actualizar` |

Las opciones llevan dos guiones para no confundirse con el encargo: "informe de la práctica" o "plan de emergencias" son tareas normales.

## Contraste

Con `--contraste`, el asistente del chat hace el trabajo y el otro proveedor lo audita sin saber quién lo hizo ni qué dudas tuvo. Cada hallazgo se acepta, se rechaza o se discute, siempre con un motivo, y lo discutido vuelve al auditor una sola vez. Tu orden autoriza esos dos envíos como máximo. Un script lleva la cuenta: no deja cerrar con hallazgos pendientes ni repetir rondas, y escribe el informe con lo que aportó cada uno, las discrepancias, las decisiones y el consumo.

El auditor solo lee texto, de modo que encuentra cuentas mal hechas, requisitos olvidados y contradicciones, pero no comprueba fuentes ni ejecuta código. En nuestra medición no detectó claramente más errores que un segundo repaso con el mismo modelo ([MEDICION.md](MEDICION.md)); lo que añade con seguridad es un registro de qué se discutió y por qué.

## Privacidad

- Por defecto no cruza de proveedor. "Mismo proveedor" también es una nube. Si falta el programa de este lado, se detiene en vez de cruzar por descarte.
- El modelo delegado recibe solo texto y trabaja sin terminal ni conectores. En Codex se consigue apagando sus herramientas una a una; si aun así usa alguna, la respuesta se descarta, aunque lo leído ya habría llegado a su proveedor. No envíes secretos ni datos personales.
- Codex carga tus instrucciones globales (`~/.codex/AGENTS.md`). Las del proyecto no las ve ninguno de los dos: el asistente debe copiar las que hagan falta.
- El historial se guarda en `~/.local/state/elige/`, sin encargos ni respuestas: fecha, categoría, modelo pedido, estado, duración, tokens y, en Claude, modelo real y coste de referencia. "Respuesta" significa recibida, no correcta.
- El contraste sí guarda contenido: encargo, entrega, respuestas e informe quedan en una carpeta del proyecto que solo puede abrir tu usuario y que Git ignora. Bórrala cuando no la necesites.
- Si se corta la delegación, se cierran el cliente y sus procesos. Un cierre forzado del propio script (`kill -9`) no le da ocasión de hacerlo.

## Comprobaciones

```sh
python3 pruebas.py
python3 pruebas_semanales.py
python3 pruebas_contraste.py
```

Usan programas simulados, sin red y en una carpeta temporal. Cubren las 112 combinaciones de origen, modo y categoría, los errores, los cortes, el instalador y sus fallos a medias, el programador y la lectura de precios con páginas de muestra. No miden calidad ni ahorro, ni detectan si las webs reales cambian.

`python3 prueba_real.py` hace dos llamadas mínimas de verdad a cada cliente instalado y **gasta un poco de cuota**. Conviene pasarla después de actualizar Codex o Claude Code.

[Guía de selección y mantenimiento](elige/references/Guia.md) · [Revisión semanal](elige/references/semanal.md) · [Catálogo editable](elige/references/catalogo.json) · [Licencia MIT](LICENSE)
