# Revisión semanal automática

Al instalar con `sh instalar.sh usuario` o `sh instalar.sh proyecto`, Elige registra una sola tarea para la cuenta del sistema y hace la comprobación inicial. Funciona con Claude Code, Codex o los dos. No requiere claves de API, un cliente abierto ni una suscripción adicional.

- **macOS** usa un LaunchAgent de usuario a las 09:00 del lunes, hora local.
- **Linux** usa un temporizador de systemd del usuario con recuperación de ejecuciones perdidas.
- **Sin programador disponible**, la primera selección tras siete días inicia la revisión en segundo plano. La nueva información estará disponible en la siguiente llamada. Esta recuperación también cubre instalaciones manuales de la carpeta de la skill que no pasaron por el instalador.

El proceso lee por HTTPS las fichas de modelos destacados de [OpenAI](https://developers.openai.com/api/docs/models) y la [tabla de Anthropic](https://platform.claude.com/docs/en/models/overview). No envía archivos, historial ni encargos. No consume tokens de inferencia. Solo descarga datos de los proveedores. No actualiza el código instalado.

Se aplican precios por millón de tokens para calcular el coste relativo. Elige mantiene las categorías y los alias de Claude Code. Solo adopta versiones superiores de la misma familia GPT cuando aparecen en el catálogo local de Codex. Las familias desconocidas quedan pendientes de evaluación. Las tablas de la guía son una fotografía de la fecha indicada. Para fijar precios e identificadores de familias concretas añade, por ejemplo, `"fijos": ["sol", "opus"]` al nivel superior de references/catalogo.json.

La copia compartida se guarda en `~/.local/state/elige/semanal/`. Consulta `estado.txt`, `catalogo.json` y la copia anterior `catalogo.bak`. Los datos se combinan con el catálogo de cada proyecto al elegir, sin modificar archivos del repositorio. Ante errores de conexión o cambios de formato se conserva la última copia válida. Si una familia desaparece, revisa el catálogo con el comando actualizar.

## Controles desde el clon

- `sh instalar.sh desactivar` retira la programación para todos los proyectos de esta cuenta y desactiva la recuperación automática. Ejecútalo antes de quitar la última instalación.
- `sh instalar.sh activar` vuelve a configurar la tarea. Repetirlo reemplaza la programación de Elige.
- `python3 -I ~/.local/state/elige/semanal/semanal.py --ahora` fuerza una comprobación.
- `ELIGE_SIN_RED=1` impide la recuperación en segundo plano para una invocación del selector. No cambia la programación del sistema.

Si usas una versión anterior, guarda tus personalizaciones, mueve las dos carpetas antiguas fuera de los directorios de skills y ejecuta el instalador actualizado. Si programaste otra automatización de revisión, desactívala para evitar duplicados.
