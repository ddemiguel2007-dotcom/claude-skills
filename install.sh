#!/bin/sh
# Instala en ~/.claude/skills las skills de este repo y las de external.txt,
# y deja la regla del usuario en ~/.claude/CLAUDE.md. Uso: sh install.sh
DIR=$(cd "$(dirname "$0")" && pwd)
S="$HOME/.claude/skills"; mkdir -p "$S"
for s in "$DIR"/skills/*/; do n=$(basename "$s"); rm -rf "$S/$n"; cp -r "$s" "$S/$n"; done
T=$(mktemp -d)
grep -vE '^\s*(#|$)' "$DIR/external.txt" | while read -r url path name; do
  if git clone -q --depth 1 "$url" "$T/$name"; then
    rm -rf "$T/$name/.git"
    case "$path" in
      *'*'*) for d in "$T/$name"/$path; do [ -f "$d/SKILL.md" ] || continue
               b=$(basename "$d"); rm -rf "$S/$b"; cp -r "$d" "$S/$b"; done ;;
      *) rm -rf "$S/$name"; cp -r "$T/$name/$path" "$S/$name" ;;
    esac
  else echo "! no se pudo descargar $url"; fi
done
rm -rf "$T"
C="$HOME/.claude/CLAUDE.md"; touch "$C"
sed -i '/<!-- claude-skills:start -->/,/<!-- claude-skills:end -->/d' "$C"
{ echo '<!-- claude-skills:start -->'; cat "$DIR/GLOBAL-CLAUDE.md"; echo '<!-- claude-skills:end -->'; } >> "$C"
echo "Skills instaladas: $(ls "$S" | grep -vE '^(synced|session-start-hook)$' | tr '\n' ' ')"
