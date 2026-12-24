#!/bin/sh
# Instala, actualiza o retira Elige. Nunca borra: lo que quita lo guarda en una carpeta de copias.
set -eu
aqui=$(cd "$(dirname "$0")" && pwd)
src="$aqui/elige"
uso() {
  echo 'Uso: sh instalar.sh instalar|actualizar|desinstalar usuario|proyecto'
  echo '     sh instalar.sh activar|desactivar     (revisión semanal de precios, opcional)'
  exit 2
}
accion=${1:-}
case "$accion" in
  activar) exec python3 -I "$aqui/programar.py";;
  desactivar) exec python3 -I "$aqui/programar.py" --quitar;;
  instalar|actualizar|desinstalar) ;;
  usuario|proyecto) set -- instalar "$1"; accion=instalar;;
  *) uso;;
esac
case "${2:-}" in
  usuario) root="$HOME";;
  proyecto) root="$PWD";;
  *) uso;;
esac
a="$root/.agents/skills/elige"
b="$root/.claude/skills/elige"
existe() { [ -e "$1" ] || [ -L "$1" ]; }
# Las versiones anteriores al 24-12-2026 programaban la revisión sin dejar la marca "activado".
programada() {
  [ -e "$HOME/.local/state/elige/semanal/activado" ] ||
  [ -e "$HOME/Library/LaunchAgents/com.github.drraulferrer.elige.plist" ] ||
  [ -e "${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/com.github.drraulferrer.elige.timer" ]
}

if [ "$accion" = instalar ]; then
  for dest in "$a" "$b"; do
    if existe "$dest"; then echo "Ya existe $dest. Para renovarla usa: actualizar $2"; exit 1; fi
  done
elif ! existe "$a" && ! existe "$b"; then
  echo "No hay ninguna instalación en $root."; exit 1
else
  for dest in "$a" "$b"; do
    if existe "$dest" && ! grep -q '^name: elige$' "$dest/SKILL.md" 2>/dev/null; then
      echo "$dest no parece Elige. No se ha cambiado nada." >&2; exit 1
    fi
  done
fi

nueva=''; colocando=''
salir() {
  estado=$?
  trap - EXIT
  trap '' INT TERM HUP
  set +e
  if [ "$estado" -ne 0 ] && [ -n "$colocando" ]; then
    # Deshacer: retirar lo recién colocado y devolver lo que había. Nunca se mueve sobre algo que exista.
    mal=''
    for par in "$a|agents" "$b|claude"; do
      dest=${par%|*}; nombre=${par##*|}
      if existe "$nueva/puesto-$nombre" && ! existe "$nueva/$nombre" && existe "$dest"; then
        mv "$dest" "$nueva/retirado-$nombre" || mal=si
      fi
      if existe "$nueva/viejo-$nombre"; then
        if existe "$dest"; then mal=si; else mv "$nueva/viejo-$nombre" "$dest" || mal=si; fi
      fi
    done
    if [ -z "$mal" ]; then echo 'No se completó. Se ha dejado todo como estaba.' >&2
    else echo 'No se completó y no se ha podido deshacer del todo.' >&2; fi
  fi
  if [ -n "$nueva" ]; then
    if existe "$nueva/viejo-agents" || existe "$nueva/viejo-claude"; then
      echo "La versión anterior sigue a salvo en $nueva" >&2
    else rm -rf "$nueva"; fi
  fi
  exit "$estado"
}
trap salir EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

mkdir -p "$(dirname "$a")" "$(dirname "$b")"
if [ "$(cd "$(dirname "$a")" && pwd -P)" = "$(cd "$(dirname "$b")" && pwd -P)" ]; then
  echo 'Las carpetas de skills de Claude y de Codex son la misma (hay un enlace). Elige necesita dos distintas. No se ha cambiado nada.' >&2
  exit 1
fi
nueva=$(mktemp -d "$root/.agents/.elige-nueva.XXXXXX")

if [ "$accion" != desinstalar ]; then
  # Todo se prepara aparte; las carpetas definitivas solo se tocan al final.
  cp -R "$src" "$nueva/agents"
  mkdir "$nueva/claude"
  sed '2a\
disable-model-invocation: true
' "$nueva/agents/SKILL.md" > "$nueva/claude/SKILL.md"
  for item in scripts references; do ln -s "../../../.agents/skills/elige/$item" "$nueva/claude/$item"; done
fi

colocando=si
if existe "$a"; then mv "$a" "$nueva/viejo-agents"; fi
if existe "$b"; then mv "$b" "$nueva/viejo-claude"; fi
if [ "$accion" != desinstalar ]; then
  : > "$nueva/puesto-agents"; mv "$nueva/agents" "$a"
  : > "$nueva/puesto-claude"; mv "$nueva/claude" "$b"
fi
colocando=''

if existe "$nueva/viejo-agents" || existe "$nueva/viejo-claude"; then
  # Si esto falla, lo nuevo ya está bien puesto y lo viejo se conserva donde está.
  mkdir -p "$HOME/.local/state/elige/copias"
  copias=$(mktemp -d "$HOME/.local/state/elige/copias/$(date +%Y%m%d-%H%M%S).XXXXXX")
  for nombre in agents claude; do
    if existe "$nueva/viejo-$nombre"; then mv "$nueva/viejo-$nombre" "$copias/$nombre"; fi
  done
  echo "La versión anterior está en $copias (incluye tu catálogo, por si lo habías cambiado)."
fi
if [ "$accion" = desinstalar ]; then
  echo "Elige retirada de $root."
  if programada; then
    echo 'La revisión semanal sigue activa. Si era la última instalación: sh instalar.sh desactivar'
  fi
else
  echo "Elige está en $a y $b. Abre una sesión nueva."
  if programada; then
    echo 'La revisión semanal ya estaba activa: se renueva también.'
    python3 -I "$aqui/programar.py" || echo 'Elige está bien instalada, pero la revisión semanal no se ha podido renovar.' >&2
  else echo 'No se ha programado nada ni se ha usado la red. Revisión semanal opcional: sh instalar.sh activar'; fi
fi
