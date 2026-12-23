# Elige

Selecciona un modelo para cada tarea en Codex y Claude Code. Puedes trabajar con un solo proveedor o delegar en el otro sin cambiar el modelo del chat principal.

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

El asistente clasifica la tarea y el script compara los candidatos de la categoría. En empate se prefiere el proveedor de origen. El catálogo incluye precios API de referencia y alias. La disponibilidad depende de tu cuenta. El aviso de revisión a los 7 días no actualiza modelos en segundo plano.

**Privacidad y cuota.** El modo automático puede enviar fragmentos de texto a otro proveedor y consumir cuota adicional. No compartas secretos. El modo local sigue utilizando la nube del proveedor actual. El asistente principal revisa las propuestas y aplica los cambios al proyecto. La delegación requiere permisos de ejecución y acceso a la red.

## Verificación

Ejecuta `python3 pruebas.py` desde el clon para comprobar 112 escenarios con clientes simulados y sin llamadas de red. Para una prueba real, usa estos dos encargos y verifica el resultado de la herramienta junto con el destino solicitado.

- Desde Codex, `$elige claude devuelve AZUL- seguido de la suma de 217 y 98` debe devolver `AZUL-315`.
- Desde Claude Code, `/elige codex devuelve ORO- seguido de la suma de 176 y 93` debe devolver `ORO-269`.

Consulta la [guía de selección, mantenimiento y desinstalación](elige/references/Guia.md) y el [catálogo editable](elige/references/catalogo.json).

[Licencia MIT](LICENSE)

## Historial por proyecto y revisión semanal

Con el proyecto abierto, usa `$elige historial` en Codex o `/elige historial` en Claude Code. Añade `7` para los últimos siete días o usa `informe` en lugar de `historial` para guardar una copia en Markdown. También puedes ejecutar desde la carpeta del proyecto:

```sh
python3 ~/.agents/skills/elige/scripts/historial.py --dias 7
```

Cada ejecución del puente registra un identificador, la fecha, la categoría, el origen, el destino, el modelo solicitado, el modo, el motivo, la fecha del catálogo, el estado y la duración. Una respuesta recibida no implica que la tarea pasara las pruebas. Un evento sin cierre puede indicar una interrupción. Las simulaciones y las tareas resueltas directamente por el anfitrión quedan fuera del historial.

Los registros permanecen en `~/.local/state/elige/`, sin texto, código ni respuestas, hasta que los borres. La clave es un resumen SHA-256 de la ruta absoluta de la raíz Git o de la carpeta de ejecución si no hay repositorio. Al mover el proyecto cambia la clave. Los clientes necesitan permiso para escribir en esa ubicación. Los informes exportados pueden incluirse en Git si decides guardarlos en el repositorio.
Consulta la [configuración de la revisión semanal automática](elige/references/semanal.md).
