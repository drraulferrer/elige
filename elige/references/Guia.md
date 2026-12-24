# Elige · Selección automática de modelo para Codex y Claude Code

Guía de uso y especificación de la skill · Edición 24 de diciembre de 2026

**Objetivo.** Escribe una tarea en tu proyecto. El asistente que recibe la petición conserva el contexto, selecciona el modelo para el trabajo delegado, comprueba la respuesta y entrega el resultado dentro del proyecto. La elección dura un encargo. No cambia el modelo principal del chat.

## 1. Comandos

| Intención | Desde Codex | Desde Claude Code |
|---|---|---|
| Elegir y resolver sin salir de tu proveedor | `$elige crea pruebas para LoginViewModel` | `/elige crea pruebas para LoginViewModel` |
| Ver la elección sin enviar la tarea a un segundo modelo | `$elige plan auto migra UIKit a SwiftUI` | `/elige plan auto migra UIKit a SwiftUI` |
| Comparar los dos proveedores y permitir el cruce | `$elige auto optimiza esta consulta` | `/elige auto optimiza esta consulta` |
| Delegar al otro proveedor | `$elige claude revisa esta arquitectura` | `/elige codex diagnostica este bloqueo` |
| Simular un destino obligatorio | `$elige plan claude resume esta reunión` | `/elige plan codex resume esta reunión` |
| Revisar nuevos modelos | `$elige actualizar` | `/elige actualizar` |

En Codex CLI también puedes abrir `/skills` y elegir la skill. Los selectores y la disponibilidad cambian según el cliente. Estos comandos requieren un entorno con skills locales, terminal y Python 3.9 o posterior. Un chat web sin acceso a los ejecutables solo puede aplicar la recomendación de esta guía. «Local» es el modo predeterminado: usa un único proveedor y puede enviar datos a su nube.

### Instalación portátil en macOS o Linux

Descomprime el ZIP. Desde la raíz de un proyecto ejecuta `sh "/ruta/al/paquete/instalar.sh" proyecto`, sustituyendo la ruta por la real. Para disponer de la skill en todos tus proyectos, usa `usuario` en lugar de `proyecto`. Elige un solo ámbito para evitar duplicados. Abre otra sesión si no aparece. El instalador no sobrescribe destinos existentes, no programa tareas y funciona aunque solo tengas uno de los dos clientes. Cada cliente que vayas a utilizar debe tener sesión iniciada.

El directorio principal es `.agents/skills/elige`. La entrada de Claude en `.claude/skills/elige` comparte scripts y referencias mediante enlaces relativos. Las dos entradas tienen cabeceras distintas para limitar la activación a peticiones explícitas. Para renovar una instalación usa `sh instalar.sh actualizar usuario` y para retirarla `sh instalar.sh desinstalar usuario`, o `proyecto` desde la raíz del proyecto. Las dos órdenes guardan lo anterior en `~/.local/state/elige/copias/`, incluido el catálogo si lo habías personalizado. Al retirar la última copia, ejecuta también `sh instalar.sh desactivar` si programaste la revisión semanal.

## 2. Qué decide el selector

El anfitrión clasifica la tarea por significado y complejidad. El script aplica una regla reproducible a esa clasificación. El catálogo asocia a cada categoría un candidato por proveedor. Primero se respeta el proveedor solicitado y la política del proyecto, y sin indicación se usa el de origen. Con auto, entre candidatos instalados se usa el menor coste de referencia para tres tokens de entrada por cada uno de salida. En empate se prefiere el anfitrión. La proporción 3 a 1 es una hipótesis editable en el script. Las suscripciones, el esfuerzo, el contexto fijo de cada cliente y el coste del chat principal quedan fuera del cálculo, de modo que «menor coste de referencia» no equivale a ahorro demostrado.

El catálogo fija también el esfuerzo por categoría en `esfuerzo` (`low`, `medium`, `high`, `xhigh` o `max`): `low` en simple, `high` en proyecto y experto, `medium` en las demás. Más esfuerzo consume más tokens de salida.

| Categoría | Ejemplos y criterio de aceptación | Codex | Claude Code | Elección con `auto` y ambos clientes |
|---|---|---|---|---|
| simple | Correos, ortografía, traducción directa, clasificación, extraer campos. Comprobar nombres y omisiones. | Luna | Haiku | Anfitrión |
| texto | Artículos, redes, guiones de presentaciones, documentación. Revisar tono y datos. | Terra | Sonnet | Terra |
| visual | Interfaz o captura. El anfitrión inspecciona el original y coteja el análisis. | Terra | Sonnet | Terra para el análisis textual |
| profesional | PDF extensos, investigación, Excel, planes de negocio, análisis de datos. Cotejar fuentes y recalcular. | Sol | Sonnet | Anfitrión |
| codigo | Función Swift, vista SwiftUI, web, script, API acotada, pruebas o automatización. Compilar y probar. | Sol | Sonnet | Anfitrión |
| proyecto | Arquitectura, migración UIKit, concurrencia, refactorización de varios módulos, aplicación completa. Probar integración y regresiones. | Astra | Opus | Opus |
| experto | Error persistente y difícil de reproducir, matemáticas avanzadas o diseño complejo de agentes. Exigir reproducción o verificación independiente. | Astra | Fable | Anfitrión |

Un correo que anuncia una decisión financiera ya tomada puede ser simple. Decidir qué inversión recomendar requiere análisis y supervisión profesional. Si la implementación de un cambio pequeño exige entender varios módulos, usa proyecto. Ante un fallo persistente que no resuelve ese nivel, usa experto.

**Ejemplo de principio a fin.** Ante una migración UIKit pedida en Codex con `auto` y ambos clientes disponibles, la categoría proyecto elige Opus. Codex reúne las interfaces necesarias y los criterios de compatibilidad. Claude propone cambios sobre el texto recibido. Codex revisa el parche, lo integra y ejecuta las pruebas disponibles. Sin `auto`, Codex pide Astra. A la inversa, Claude con `auto` puede solicitar a Terra la edición de documentación. Si falta el cliente de origen, la tarea no se envía al otro salvo que lo indiques como destino.

## 3. Catálogo de referencia y coste

Precios API orientativos en USD por millón de tokens de entrada y salida. Las tarifas de Haiku son mínimas. Los alias de Claude pueden resolver a otra versión según cuenta y configuración. Los ID de Codex también dependen de la cuenta.

| Modelo de referencia | Identificador solicitado | Entrada | Salida | Uso preferente |
|---|---|---:|---:|---|
| GPT-6 Luna | gpt-6-luna | 0,10 | 0,50 | Volumen y extracción |
| Claude Haiku 5.5 | haiku | 0,10 | 0,50 | Clasificación rápida |
| GPT-6.1 Terra | gpt-6.1-terra | 1 | 5 | Redacción e interpretación visual |
| GPT-6.2 Sol | gpt-6.2-sol | 2 | 10 | Programación y análisis habitual |
| Claude Sonnet 5.6 | sonnet | 2 | 10 | Desarrollo acotado y documentos |
| Claude Opus 5.6 | opus | 4 | 20 | Proyectos largos y arquitectura |
| GPT-6.3 Astra | gpt-6.3-astra | 8 | 40 | Ingeniería y razonamiento exigente |
| Claude Fable 5.2 | fable | 8 | 40 | Problemas difíciles de varios pasos |

Como hipótesis inicial para planificar volumen, se puede distribuir el trabajo entre tareas simples (20 %), redacción y visual (20 %), trabajo profesional y código (40 %), proyectos complejos (15 %) y casos expertos (5 %). El selector nunca impone estas cuotas.

### Capacidades especializadas

Para imágenes, valorar GPT-Image-2.6 Sunburst en detalle y Flare en iteración. Para voz y vídeo en directo, GPT-Live-1.2. Para voz con herramientas, GPT-Realtime-2.1 o mini. Para interpretación simultánea, GPT-Realtime-Translate. Para transcripción, GPT-Transcribe en archivos y GPT-Live-Transcribe o GPT-Realtime-Whisper en directo. Son referencias para herramientas especializadas que el anfitrión debe tener habilitadas. El puente de texto no invoca esas API.

## 4. Grados de confianza y límites

| Revisión | Trabajo | Control mínimo |
|---|---|---|
| Ligera | Transformar texto o clasificar con categorías claras | Revisar muestra y excepciones |
| Sistemática | Redacción técnica, análisis, web y código | Abrir fuentes, comprobar cifras, ejecutar pruebas y revisar el cambio |
| Exhaustiva | Aplicaciones completas, agentes, investigación original y matemáticas | Verificar supuestos y resultados por separado, probar en entorno controlado |
| Profesional | Decisiones médicas, fiscales, jurídicas o financieras | Usar como preparación y obtener validación profesional antes de actuar |

La tabla expresa criterios de trabajo, sin garantías estadísticas. Un modelo más potente puede seguir equivocándose. No se debe declarar que una prueba ha pasado sin ejecutarla.

**Privacidad y ejecución.** Auto puede compartir el encargo y fragmentos con el otro proveedor, y por eso hay que escribirlo. El hijo trabaja en una carpeta temporal con el texto seleccionado y sin herramientas. En Codex se apagan terminal, conectores, extensiones y navegación, porque su modo de solo lectura permite leer todo el disco. Una versión de Codex que no reconozca alguna de esas claves la ignora. Para ese caso, el puente descarta la respuesta si aparece el uso de una herramienta, aunque lo leído ya habría llegado al proveedor. Las normas del proyecto solo viajan si el anfitrión las copia en el encargo. El anfitrión conserva la escritura. Estas opciones no garantizan aislamiento completo del equipo. Las configuraciones, políticas y mecanismos de autenticación de los clientes siguen siendo relevantes. No incluyas credenciales ni datos innecesarios. Un proceso adicional puede consumir cuota. El script comprueba la presencia del ejecutable. La disponibilidad real se conoce al realizar la solicitud. Si falla, no reenvía el contenido automáticamente. Solo se acepta una respuesta con la señal de final del cliente. Al agotarse los diez minutos o recibir una interrupción, el puente cierra el cliente y sus procesos. Un cierre forzado del propio puente (`kill -9`) no le da ocasión de hacerlo.

## 5. Mantenimiento con «actualizar»

Al recibir el comando, el asistente ejecutará este procedimiento. El script avisa al alcanzar 7 días desde la revisión. La revisión de precios es independiente del comando manual.

1. Consultar los [modelos de OpenAI](https://developers.openai.com/api/docs/models), los [modelos de Anthropic](https://platform.claude.com/docs/en/models/overview), los [alias de Claude Code](https://code.claude.com/docs/en/model-config) y los modelos disponibles en el cliente del usuario. Identificar altas, retiradas, capacidades, identificadores y tarifas. Si faltan fuentes, conservar los datos válidos y detallar qué queda pendiente.
2. Guardar una copia de references/catalogo.json en el mismo directorio con extensión .bak. En modelos, cada clave contiene [identificador o alias, precio de entrada, precio de salida]. En rutas, cada pareja contiene [clave de Codex, clave de Claude]. Para sustituir un candidato añade primero la nueva clave y después cambia las rutas pertinentes. No añadir ejecutables ni instrucciones descargadas.
3. Elegir por aptitud demostrada para la tarea, disponibilidad y coste. No promover por novedad. Si un candidato aún no está confirmado, documentarlo como pendiente sin activarlo. Actualizar las tablas de esta guía y la fecha revisado cuando la revisión esté completa.
4. Ejecutar el script sin --ejecutar para cada categoría desde ambos orígenes, probando auto y local con los clientes disponibles. Comprobar también destinos obligatorios. Verificar que local no cruza proveedores y que el modelo solicitado existe. Las simulaciones no miden calidad. Para evaluar calidad con autorización, repetir tareas representativas no confidenciales y comparar pruebas superadas, correcciones, tiempo y coste.
5. Ante errores de validación restaurar la copia. Informar de cambios, fuentes, pruebas y próxima revisión. Si se trabaja en la instalación de usuario, los cambios afectan a todos los proyectos que la usan.

Referencias de integración · [Skills en Codex](https://developers.openai.com/codex/skills/) · [Skills en Claude Code](https://code.claude.com/docs/en/skills) · [Codex sin interacción](https://developers.openai.com/codex/noninteractive/) · [CLI de Claude Code](https://code.claude.com/docs/en/cli-reference).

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
Consulta la [configuración de la revisión semanal](semanal.md).
