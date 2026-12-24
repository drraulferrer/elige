# Revisión semanal de precios (opcional)

Elige no programa nada al instalarse. Si quieres que los precios se revisen solos, ejecuta `sh instalar.sh activar` desde el clon. Registra una sola tarea para toda tu cuenta del ordenador, aunque uses Elige en un solo proyecto, y hace una primera consulta.

- **macOS**: LaunchAgent de usuario, lunes a las 09:00.
- **Linux**: temporizador de systemd del usuario, con recuperación de ejecuciones perdidas.
- Si el equipo estaba apagado, la primera delegación tras siete días la recupera en segundo plano. Simular con `--plan` nunca usa la red.

Lee por HTTPS las fichas públicas de [OpenAI](https://developers.openai.com/api/docs/models) y la [tabla de Anthropic](https://platform.claude.com/docs/en/models/overview). No envía archivos, historial ni encargos, no gasta tokens y no actualiza el código instalado.

**Qué cambia y qué no.** Cambia precios y, en Codex, adopta una versión superior de la misma familia si tu programa la ofrece. Eso puede variar qué proveedor sale más barato con `--auto`. No decide qué modelo conviene a cada tarea: esa fecha (`rutas_revisadas`) solo la cambia una persona con `--actualizar`, y Elige avisa cuando caduca. Para fijar familias añade `"fijos": ["sol", "opus"]` a references/catalogo.json.

Cada proveedor se consulta por separado: si falla uno, el otro se actualiza y se conservan los datos anteriores del que falló. Con la revisión activa, el fallo se avisa al usar Elige. Los datos están en `~/.local/state/elige/semanal/` (`precios.json` y `estado.json`).

- `sh instalar.sh desactivar` la retira, lo comprueba y avisa si no lo consigue.
- `python3 -I ~/.local/state/elige/semanal/semanal.py --ahora` fuerza una consulta.
- `ELIGE_SIN_RED=1` impide cualquier consulta en esa llamada.
