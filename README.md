# Elige

Selecciona un modelo para cada tarea en Codex y Claude Code. Puedes trabajar con un solo proveedor o delegar en el otro sin cambiar el modelo del chat principal.

## Cómo funciona

**Si usas Codex y Claude Code**, Elige compara el candidato de cada proveedor y se queda con el de menor coste de referencia. En el ejemplo, una migración pedida desde Codex acaba en Opus, y Codex revisa la propuesta antes de aplicarla.

![Elige con los dos servicios: un personaje sostiene una balanza con Astra, de Codex, y Opus, de Claude; pesa menos Opus, así que a Claude le llega solo el texto necesario y vuelve una propuesta que Codex revisa y aplica](docs/elige-1-con-los-dos.png)

**Si usas solo Codex**, la elección depende de la dificultad del encargo.

![Elige solo con Codex: cuatro martillos de menor a mayor, Luna, Terra, Sol y Astra; para crear pruebas de una función el personaje descuelga Sol](docs/elige-2-solo-codex.png)

**Si usas solo Claude Code**, ocurre lo mismo con sus modelos.

![Elige solo con Claude Code: cuatro martillos de menor a mayor, Haiku, Sonnet, Opus y Fable; para crear pruebas de una función el personaje descuelga Sonnet](docs/elige-3-solo-claude.png)

Si tienes instalados los dos clientes y quieres quedarte en uno, escribe `local` delante del encargo, porque el modo automático puede cruzar de proveedor. Los dibujos recogen el catálogo del 23 de diciembre de 2026.

<sub>Estilo de los dibujos basado en [Ian Xiaohei Illustrations](https://github.com/helloianneo/ian-xiaohei-illustrations), de Ian (licencia MIT).</sub>

## Instalación

Necesitas macOS o Linux, Python 3.9 o posterior y al menos uno de los dos clientes de terminal con sesión iniciada. Para delegación cruzada necesitas ambos.

```sh
git clone https://github.com/drraulferrer/elige.git
cd elige
sh instalar.sh usuario
```

Abre una sesión nueva. Si prefieres instalar solo en un proyecto, desde la raíz de ese proyecto ejecuta `sh /ruta/al/clon/instalar.sh proyecto` en lugar de la instalación de usuario. El instalador conserva instalaciones existentes.

## Prueba primero sin delegar

| Qué quieres hacer | Codex | Claude Code |
|---|---|---|
| Ver qué modelo elegiría | `$elige plan auto migra UIKit a SwiftUI` | `/elige plan auto migra UIKit a SwiftUI` |
| Delegar al otro proveedor | `$elige claude revisa este algoritmo` | `/elige codex revisa este algoritmo` |
| Usar solo el proveedor actual | `$elige local resume este texto` | `/elige local resume este texto` |
| Elegir según tarea y coste | `$elige crea pruebas para esta función` | `/elige crea pruebas para esta función` |
| Revisar el catálogo | `$elige actualizar` | `/elige actualizar` |

El asistente clasifica la tarea y el script compara los candidatos de la categoría. En empate se prefiere el proveedor de origen. El catálogo incluye precios API de referencia y alias. La disponibilidad depende de tu cuenta. El instalador configura la revisión automática cada lunes a las 09:00, incluso con un solo cliente. Sin programador, se recupera al usar la skill tras siete días.

**Privacidad y cuota.** El modo automático puede enviar fragmentos de texto a otro proveedor y consumir cuota adicional. No compartas secretos. El modo local sigue utilizando la nube del proveedor actual. El asistente principal revisa las propuestas y aplica los cambios al proyecto. La delegación requiere permisos de ejecución y acceso a la red.

## Verificación

Ejecuta `python3 pruebas.py` desde el clon para comprobar 112 escenarios con clientes simulados y sin llamadas de red. Para una prueba real, usa estos dos encargos y verifica el resultado de la herramienta junto con el destino solicitado.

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

Cada ejecución del puente registra un identificador, la fecha, la categoría, el origen, el destino, el modelo solicitado, el modo, el motivo, la fecha del catálogo, el estado y la duración. Una respuesta recibida no implica que la tarea pasara las pruebas. Un evento sin cierre puede indicar una interrupción. Las simulaciones y las tareas resueltas directamente por el anfitrión quedan fuera del historial.

Los registros permanecen en `~/.local/state/elige/`, sin texto, código ni respuestas, hasta que los borres. La clave es un resumen SHA-256 de la ruta absoluta de la raíz Git o de la carpeta de ejecución si no hay repositorio. Al mover el proyecto cambia la clave. Los clientes necesitan permiso para escribir en esa ubicación. Los informes exportados pueden incluirse en Git si decides guardarlos en el repositorio.
Consulta la [configuración de la revisión semanal automática](elige/references/semanal.md).
