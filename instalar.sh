#!/bin/sh
set -eu
src=$(cd "$(dirname "$0")/elige" && pwd)
programar="$(dirname "$src")/programar.py"
case "${1:-}" in
  desactivar) exec python3 -I "$programar" --quitar;;
  activar) exec python3 -I "$programar";;
  usuario) root="$HOME";;
  proyecto) root="$PWD";;
  *) echo 'Ejecuta con usuario o proyecto como argumento.'; exit 2;;
esac
a="$root/.agents/skills/elige"
b="$root/.claude/skills/elige"
for dest in "$a" "$b"; do
  if [ -e "$dest" ] || [ -L "$dest" ]; then echo "Ya existe $dest. Se conserva."; exit 1; fi
done
mkdir -p "$(dirname "$a")" "$b"
cp -R "$src" "$a"
sed '2a\
disable-model-invocation: true
' "$a/SKILL.md" > "$b/SKILL.md"
for item in scripts references; do ln -s "../../../.agents/skills/elige/$item" "$b/$item"; done
echo "Instalado en $a y $b"
python3 -I "$programar"
