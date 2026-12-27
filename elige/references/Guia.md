# Elige · Selección automática de modelo para Codex y Claude Code

Guía de uso y especificación de la skill · Edición 27 de diciembre de 2026

**Objetivo.** Escribe una tarea en tu proyecto. El asistente que recibe la petición conserva el contexto, selecciona el modelo para el trabajo delegado, comprueba la respuesta y entrega el resultado dentro del proyecto. La elección dura un encargo. No cambia el modelo principal del chat.

## 1. Comandos

En Codex usa `$elige`; en Claude Code, `/elige`. Las opciones van al principio y llevan dos guiones.

| Intención | Orden |
|---|---|
| Ver la elección sin enviar nada | `--plan` |
| Quedarse en el proveedor actual (predeterminado) | `--local` o nada |
| Comparar los dos; puede cruzar | `--auto` |
| Obligar el destino | `--codex` o `--claude` |
| Hacerlo aquí y que audite el otro proveedor, hasta dos envíos | `--contraste` |
| Historial o informe | `--historial`, `--informe`, con `chat` o `proyecto` y días |
| Revisar el catálogo | `--actualizar` |

Requiere un entorno con skills locales, terminal y Python 3.9 o posterior. Instalación, renovación y retirada: `sh instalar.sh`, explicado en el README. La carpeta principal es `.agents/skills/elige`; la de Claude, `.claude/skills/elige`, comparte scripts y referencias mediante enlaces. Instala en un solo ámbito, usuario o proyecto, para no duplicarla.

## 2. Qué decide el selector

El anfitrión clasifica la tarea por significado y complejidad. El script aplica una regla reproducible a esa clasificación. El catálogo asocia a cada categoría un candidato por proveedor. Primero se respeta el proveedor solicitado y la política del proyecto. Por defecto se queda en el proveedor del chat. Con `--auto`, entre candidatos instalados se usa el menor precio de referencia para tres tokens de entrada por cada uno de salida. En empate se prefiere el anfitrión. La proporción 3 a 1 es una hipótesis editable en el script. Las suscripciones y el coste del chat principal quedan fuera del cálculo, así que el resultado no demuestra ahorro. En la única medición disponible, con diez tareas cortas, delegar costó un 76 % más que resolverlas en el chat.

| Categoría | Ejemplos y criterio de aceptación | Codex | Claude Code | Con `--auto` y ambos |
|---|---|---|---|---|
| simple | Correos, ortografía, traducción directa, clasificación, extraer campos. Comprobar nombres y omisiones. | Luna | Haiku | Anfitrión |
| texto | Artículos, redes, guiones de presentaciones, documentación. Revisar tono y datos. | Terra | Sonnet | Terra |
| visual | Interfaz o captura. El anfitrión inspecciona el original y coteja el análisis. | Terra | Sonnet | Terra para el análisis textual |
| profesional | PDF extensos, investigación, Excel, planes de negocio, análisis de datos. Cotejar fuentes y recalcular. | Sol | Sonnet | Anfitrión |
| codigo | Función Swift, vista SwiftUI, web, script, API acotada, pruebas o automatización. Compilar y probar. | Sol | Sonnet | Anfitrión |
| proyecto | Arquitectura, migración UIKit, concurrencia, refactorización de varios módulos, aplicación completa. Probar integración y regresiones. | Astra | Opus | Opus |
| experto | Error persistente y difícil de reproducir, matemáticas avanzadas o diseño complejo de agentes. Exigir reproducción o verificación independiente. | Astra | Fable | Anfitrión |

Un correo que anuncia una decisión financiera ya tomada puede ser simple. Decidir qué inversión recomendar requiere análisis y supervisión profesional. Si la implementación de un cambio pequeño exige entender varios módulos, usa proyecto. Ante un fallo persistente que no resuelve ese nivel, usa experto.

**Ejemplo de principio a fin.** Ante una migración UIKit en Codex con ambos clientes disponibles, la categoría proyecto elige Opus. Codex reúne las interfaces necesarias y los criterios de compatibilidad. Claude propone cambios sobre el texto recibido. Codex revisa el parche, lo integra y ejecuta las pruebas disponibles. Eso ocurre con `--auto`; sin él, Codex pide Astra. Si falta el programa del chat actual, `--auto` se detiene en vez de cruzar.

**Esfuerzo.** El catálogo fija cuánto razona el modelo en cada categoría: bajo en simple, alto en proyecto y experto, medio en el resto. Es una propuesta inicial, editable en `esfuerzo` y pendiente de medir. Sin fijarlo, Codex usa el valor de cada modelo, que en Astra es bajo.

## 3. Catálogo de referencia y coste

Precios API orientativos en USD por millón de tokens de entrada y salida. Las tarifas de Haiku son mínimas. Los alias de Claude pueden dar versiones distintas según cuenta y configuración; el historial guarda la que respondió. Los ID de Codex también dependen de la cuenta.

| Modelo de referencia | Identificador solicitado | Entrada | Salida | Uso preferente |
|---|---|---:|---:|---|
| GPT-6 Luna | gpt-6-luna | 0,10 | 0,50 | Volumen y extracción |
| Claude Haiku (la versión que dé el alias) | haiku | 0,10 | 0,50 | Clasificación rápida |
| GPT-6.1 Terra | gpt-6.1-terra | 1 | 5 | Redacción e interpretación visual |
| GPT-6.2 Sol | gpt-6.2-sol | 2 | 10 | Programación y análisis habitual |
| Claude Sonnet (la versión que dé el alias) | sonnet | 2 | 10 | Desarrollo acotado y documentos |
| Claude Opus (la versión que dé el alias) | opus | 4 | 20 | Proyectos largos y arquitectura |
| GPT-6.3 Astra | gpt-6.3-astra | 8 | 40 | Ingeniería y razonamiento exigente |
| Claude Fable (la versión que dé el alias) | fable | 8 | 40 | Problemas difíciles de varios pasos |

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

**Privacidad y ejecución.** `--auto`, `--codex` y `--claude` pueden compartir el encargo con el otro proveedor. El hijo trabaja en una carpeta temporal y vacía, con texto seleccionado. Claude va sin herramientas ni personalizaciones. Codex va en solo lectura y con la terminal, los conectores y el navegador apagados: "solo lectura" impide escribir, pero no leer, y por eso no basta. El anfitrión conserva la escritura. Estas opciones no garantizan aislamiento completo del equipo. Las configuraciones, políticas y mecanismos de autenticación de los clientes siguen siendo relevantes. No incluyas credenciales ni datos innecesarios. Un proceso adicional puede consumir cuota. El script comprueba la presencia del ejecutable. La disponibilidad real se conoce al realizar la solicitud. Si falla, no reenvía el contenido automáticamente.

**Contraste.** El auditor usa el modelo y el esfuerzo que el catálogo asigna a la categoría en el otro proveedor. Recibe encargo y entrega, nunca el nombre de quien la hizo ni sus dudas. El script `contraste.py` limita los envíos a dos, exige una decisión con motivo para cada hallazgo y comprueba si la cita existe en los textos; cuando no la encuentra avisa, pero no descarta, porque en la medición esas citas recortadas señalaban casi siempre errores reales. No juzga quién tiene razón: eso lo decide y lo comprueba quien dirige. Que los dos coincidan no demuestra que acierten.

## 5. Mantenimiento con `--actualizar`

Al recibir el comando, el asistente ejecutará este procedimiento. El script avisa a los 30 días de la última revisión de rutas. La revisión semanal de precios es opcional, independiente y no apaga ese aviso.

1. Consultar los [modelos de OpenAI](https://developers.openai.com/api/docs/models), los [modelos de Anthropic](https://platform.claude.com/docs/en/models/overview), los [alias de Claude Code](https://code.claude.com/docs/en/model-config) y los modelos disponibles en el cliente del usuario. Identificar altas, retiradas, capacidades, identificadores y tarifas. Si faltan fuentes, conservar los datos válidos y detallar qué queda pendiente.
2. Guardar una copia de references/catalogo.json en el mismo directorio con extensión .bak. En modelos, cada clave contiene [identificador o alias, precio de entrada, precio de salida]. En rutas, cada pareja contiene [clave de Codex, clave de Claude]. En esfuerzo, cada categoría lleva low, medium, high, xhigh o max. Para sustituir un candidato añade primero la nueva clave y después cambia las rutas pertinentes. No añadir ejecutables ni instrucciones descargadas.
3. Elegir por aptitud demostrada para la tarea, disponibilidad y coste. No promover por novedad. Si un candidato aún no está confirmado, documentarlo como pendiente sin activarlo. Actualizar las tablas de esta guía y las fechas `rutas_revisadas` y `precios_revisados` cuando la revisión esté completa.
4. Ejecutar el script sin --ejecutar para cada categoría desde ambos orígenes, probando local y auto con los clientes disponibles. Comprobar también destinos obligatorios. Verificar que local no cruza proveedores y que el modelo solicitado existe. Las simulaciones no miden calidad. Para evaluar calidad con autorización, repetir tareas representativas no confidenciales y comparar pruebas superadas, correcciones, tiempo y coste.
5. Ante errores de validación restaurar la copia. Informar de cambios, fuentes, pruebas y próxima revisión. Si se trabaja en la instalación de usuario, los cambios afectan a todos los proyectos que la usan.

Referencias de integración · [Skills en Codex](https://developers.openai.com/codex/skills/) · [Skills en Claude Code](https://code.claude.com/docs/en/skills) · [Codex sin interacción](https://developers.openai.com/codex/noninteractive/) · [CLI de Claude Code](https://code.claude.com/docs/en/cli-reference).
