#!/bin/sh
set -eu
repo=$(cd "$(dirname "$0")" && pwd)
src="$repo/elige"
programar="$repo/programar.py"

uso() {
  cat >&2 <<'FIN'
Uso: sh instalar.sh usuario | proyecto              instala (no sobrescribe)
     sh instalar.sh actualizar usuario | proyecto   guarda la copia anterior e instala la nueva
     sh instalar.sh desinstalar usuario | proyecto  retira la skill y guarda una copia
     sh instalar.sh activar | desactivar            programa o retira la revisión semanal
FIN
  exit 2
}

accion=instalar
case "${1:-}" in
  desactivar) exec python3 -I "$programar" --quitar;;
  activar) exec python3 -I "$programar";;
  actualizar|desinstalar) accion=$1; shift;;
esac
case "${1:-}" in
  usuario) root="$HOME";;
  proyecto) root="$PWD";;
  *) uso;;
esac
a="$root/.agents/skills/elige"
b="$root/.claude/skills/elige"
copia="$HOME/.local/state/elige/copias/$(date +%Y%m%d-%H%M%S)-$$"

existe() { [ -e "$1" ] || [ -L "$1" ]; }

# Se comprueban los dos destinos antes de mover ninguno.
hay=0
for dest in "$a" "$b"; do
  existe "$dest" || continue
  hay=1
  if [ "$accion" = instalar ]; then
    echo "Ya existe $dest. Se conserva. Para renovarla: sh instalar.sh actualizar $1" >&2; exit 1
  fi
  if ! grep -q '^name: elige$' "$dest/SKILL.md" 2>/dev/null; then
    echo "$dest no parece Elige. No se toca nada." >&2; exit 1
  fi
done
if [ "$accion" = desinstalar ] && [ "$hay" = 0 ]; then echo 'No hay nada que retirar.'; exit 0; fi

# Si algo falla o se interrumpe, lo nuevo se aparta y vuelve lo anterior.
restaurar() {
  estado=$?
  trap - EXIT HUP INT TERM
  mkdir -p "$copia"
  if [ -n "${nueva_a:-}" ] && existe "$a"; then mv "$a" "$copia/incompleta-agents"; fi
  if [ -n "${nueva_b:-}" ] && existe "$b"; then mv "$b" "$copia/incompleta-claude"; fi
  if existe "$copia/agents" && ! existe "$a"; then mv "$copia/agents" "$a"; fi
  if existe "$copia/claude" && ! existe "$b"; then mv "$copia/claude" "$b"; fi
  echo 'No se completó. Se ha restaurado lo que había.' >&2
  [ "$estado" -ne 0 ] || estado=1
  exit "$estado"
}
trap restaurar EXIT
trap 'exit 130' HUP INT TERM

if [ "$hay" = 1 ]; then
  mkdir -p "$copia"
  if existe "$a"; then mv "$a" "$copia/agents"; fi
  if existe "$b"; then mv "$b" "$copia/claude"; fi
fi
if [ "$accion" = desinstalar ]; then
  trap - EXIT HUP INT TERM
  echo "Elige retirada. Copia en $copia"
  echo 'La revisión semanal es común a toda la cuenta. Si era la última instalación: sh instalar.sh desactivar'
  exit 0
fi

mkdir -p "$(dirname "$a")" "$(dirname "$b")"
nueva_a=1
cp -R "$src" "$a"
nueva_b=1
mkdir "$b"
sed '2a\
disable-model-invocation: true
' "$a/SKILL.md" > "$b/SKILL.md"
for item in scripts references; do ln -s "../../../.agents/skills/elige/$item" "$b/$item"; done
trap - EXIT HUP INT TERM
echo "Instalado en $a y $b"
if [ "$hay" = 1 ]; then
  echo "Copia anterior en $copia. Si habías cambiado references/catalogo.json, recupera de ahí tus ajustes."
else
  echo 'No se ha programado ninguna tarea. Para revisar precios cada lunes: sh instalar.sh activar'
fi
