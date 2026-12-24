# Elige

Selecciona un modelo para cada tarea en Codex y Claude Code. Puedes trabajar con un solo proveedor o delegar en el otro sin cambiar el modelo del chat principal.

## Cómo funciona

**Si usas Codex y Claude Code**, Elige se queda en el proveedor desde el que escribes, salvo que pidas otra cosa. Con `auto` delante del encargo compara el candidato de cada proveedor y elige el de menor coste de referencia. En el ejemplo, una migración pedida así desde Codex acaba en Opus, y Codex revisa la propuesta antes de aplicarla.

![Elige con los dos servicios: un personaje sostiene una balanza con Astra, de Codex, y Opus, de Claude; pesa menos Opus, así que a Claude le llega solo el texto necesario y vuelve una propuesta que Codex revisa y aplica](docs/elige-1-con-los-dos.png)

**Si usas solo Codex**, la elección depende de la dificultad del encargo.

![Elige solo con Codex: cuatro martillos de menor a mayor, Luna, Terra, Sol y Astra; para crear pruebas de una función el personaje descuelga Sol](docs/elige-2-solo-codex.png)

**Si usas solo Claude Code**, ocurre lo mismo con sus modelos.

![Elige solo con Claude Code: cuatro martillos de menor a mayor, Haiku, Sonnet, Opus y Fable; para crear pruebas de una función el personaje descuelga Sonnet](docs/elige-3-solo-claude.png)

Sin `auto` ni un destino explícito, el encargo no sale de tu proveedor (`local` hace lo mismo y sigue disponible). Los dibujos recogen el catálogo del 23 de diciembre de 2026.

<sub>Estilo de los dibujos basado en [Ian Xiaohei Illustrations](https://github.com/helloianneo/ian-xiaohei-illustrations), de Ian (licencia MIT).</sub>

## Instalación

Necesitas macOS o Linux, Python 3.9 o posterior y al menos uno de los dos clientes de terminal con sesión iniciada. Para delegación cruzada necesitas ambos.

```sh
git clone https://github.com/drraulferrer/elige.git
cd elige
sh instalar.sh usuario
```

Abre una sesión nueva. Si prefieres instalar solo en un proyecto, desde la raíz de ese proyecto ejecuta `sh /ruta/al/clon/instalar.sh proyecto` en lugar de la instalación de usuario. El instalador no sobrescribe una instalación existente ni programa tareas.

| Desde el clon | Qué hace |
|---|---|
| `sh instalar.sh actualizar usuario` | Aparta la versión instalada en `~/.local/state/elige/copias/` y pone la nueva. Si falla a mitad, restaura la anterior |
| `sh instalar.sh desinstalar usuario` | Retira la skill y guarda una copia en la misma carpeta |
| `sh instalar.sh activar` | Programa la revisión de precios de los lunes, solo si la quieres |
| `sh instalar.sh desactivar` | Retira esa programación |

En una instalación de proyecto, cambia `usuario` por `proyecto` y ejecuta la orden desde la raíz del proyecto.

## Prueba primero sin delegar

| Qué quieres hacer | Codex | Claude Code |
|---|---|---|
| Ver qué modelo elegiría | `$elige plan auto migra UIKit a SwiftUI` | `/elige plan auto migra UIKit a SwiftUI` |
| Delegar al otro proveedor | `$elige claude revisa este algoritmo` | `/elige codex revisa este algoritmo` |
| Elegir según la tarea, sin salir de tu proveedor | `$elige crea pruebas para esta función` | `/elige crea pruebas para esta función` |
| Comparar los dos y permitir el cruce | `$elige auto redacta esta guía` | `/elige auto redacta esta guía` |
| Revisar el catálogo | `$elige actualizar` | `/elige actualizar` |

El asistente clasifica la tarea, y el script toma el candidato de esa categoría y fija el esfuerzo de razonamiento: `low` en lo simple, `high` en proyectos y problemas expertos, `medium` en el resto. Conviene fijarlo porque el catálogo de Codex CLI 0.173.0 asigna `low` por defecto a Astra, el modelo que Elige reserva en Codex para lo más difícil. Con `auto`, en empate se prefiere el proveedor de origen, y si falta el cliente de origen la tarea no se envía al otro.

El catálogo incluye precios API de referencia y alias. La disponibilidad depende de tu cuenta. Al usar la skill, si han pasado siete días desde la última revisión, se consultan en segundo plano las páginas públicas de precios.

**Privacidad y cuota.** `auto`, `codex` y `claude` pueden enviar fragmentos de texto a otro proveedor. El modo local sigue utilizando la nube del proveedor actual. No compartas secretos. El ayudante recibe solo el texto del encargo, sin terminal, archivos ni conectores, así que las normas de tu proyecto le llegan si el asistente las copia. En Codex, la opción de solo lectura impide escribir pero deja leer el disco: por eso Elige apaga sus herramientas y descarta la respuesta si aun así detecta que usó alguna. Si se interrumpe el puente, cierra también el cliente que lanzó, salvo que el sistema mate el puente a la fuerza (`kill -9`).

## ¿Ahorra?

No está demostrado. La comparación usa precios API por token y deja fuera tres costes: el contexto fijo que carga cada cliente al arrancar, el trabajo del chat principal al preparar y revisar el encargo, y lo que gasta si reescribe la propuesta. En una prueba del 24 de diciembre de 2026, un encargo de dos frases consumió 12.366 tokens de entrada con Luna y 13.076 con Haiku. En encargos cortos delegar puede salir más caro que resolver en el chat.

El historial guarda los tokens de cada delegación para que puedas medirlo con tareas tuyas, hechas con Elige y sin ella. Ese registro no incluye lo que gasta el chat principal.

## Verificación

Desde el clon, `python3 pruebas.py` comprueba 112 escenarios de selección, `python3 pruebas_puente.py` los cruces, los cortes y las respuestas incompletas, y `python3 pruebas_semanales.py` el instalador y la revisión de precios. Las tres usan clientes simulados, sin llamadas de red. Para una prueba real, usa estos dos encargos y verifica el resultado de la herramienta junto con el destino solicitado.

- Desde Codex, `$elige claude devuelve AZUL- seguido de la suma de 217 y 98` debe devolver `AZUL-315`.
- Desde Claude Code, `/elige codex devuelve ORO- seguido de la suma de 176 y 93` debe devolver `ORO-269`.

Consulta la [guía de selección, mantenimiento y desinstalación](elige/references/Guia.md) y el [catálogo editable](elige/references/catalogo.json).

[Licencia MIT](LICENSE)

## Historial de un chat o de todo el proyecto

| Consulta | Claude Code | Codex |
|---|---|---|
| Ver esta conversación | `/elige historial chat` | `$elige historial chat` |
| Ver el proyecto completo | `/elige historial proyecto` | `$elige historial proyecto` |
| Exportar el chat | `/elige informe chat` | `$elige informe chat` |
| Exportar 30 días del proyecto | `/elige informe proyecto 30` | `$elige informe proyecto 30` |

El filtro de chat usa una huella del identificador de sesión que facilita el cliente. Incluye las delegaciones registradas con esta función en el proyecto abierto. Las entradas antiguas o sin identificador solo aparecen en la vista de proyecto. El historial es local a la cuenta y al equipo.


Con el proyecto abierto, usa `$elige historial` en Codex o `/elige historial` en Claude Code. Añade `7` para los últimos siete días o usa `informe` en lugar de `historial` para guardar una copia en Markdown. También puedes ejecutar desde la carpeta del proyecto:

```sh
python3 ~/.agents/skills/elige/scripts/historial.py --dias 7
```

Cada ejecución del puente registra un identificador, la fecha, la categoría, el origen, el destino, el modelo solicitado, el esfuerzo, el modo, el motivo, la fecha del catálogo, el estado, la duración y los tokens que declara el cliente. Claude informa además del modelo que respondió, que puede ser distinto del alias pedido. Una respuesta recibida no implica que la tarea pasara las pruebas. Un evento sin cierre puede indicar una interrupción. Las simulaciones y las tareas resueltas directamente por el anfitrión quedan fuera del historial.

Los registros permanecen en `~/.local/state/elige/`, sin texto, código ni respuestas, hasta que los borres. La clave es un resumen SHA-256 de la ruta absoluta de la raíz Git o de la carpeta de ejecución si no hay repositorio. Al mover el proyecto cambia la clave. Los clientes necesitan permiso para escribir en esa ubicación. Los informes exportados pueden incluirse en Git si decides guardarlos en el repositorio.
Consulta la [configuración de la revisión semanal](elige/references/semanal.md).
