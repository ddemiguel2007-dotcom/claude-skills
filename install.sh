#!/bin/sh
# Copia las skills de este repo a ~/.claude/skills (disponibles en todos los proyectos)
set -e
DIR=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HOME/.claude/skills"
for s in "$DIR"/skills/*/; do n=$(basename "$s"); rm -rf "$HOME/.claude/skills/$n"; cp -r "$s" "$HOME/.claude/skills/$n"; done
echo "Instaladas: $(ls "$DIR/skills" | tr '\n' ' ')"
