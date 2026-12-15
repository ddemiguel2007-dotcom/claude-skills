## Skills del usuario (repo ddemiguel2007-dotcom/claude-skills)

Todas las skills del usuario viven en https://github.com/ddemiguel2007-dotcom/claude-skills y el script de arranque del entorno las instala en `~/.claude/skills` en cada sesión.

Regla permanente del usuario: cada skill que el usuario te dé, o que tú crees o descargues para él en cualquier sesión, se añade a ese repo para que esté en todas las sesiones:
- Skill que es un repo o carpeta de GitHub con `SKILL.md`: añade una línea a `external.txt` (`<url> <carpeta> <nombre>`). Lee su `SKILL.md` y sus scripts antes.
- Skill escrita por ti, o librería sin `SKILL.md` que el usuario quiera como skill: crea `skills/<nombre>/SKILL.md`, basada en la documentación real de la librería.
- Instálala también en la sesión actual con `sh install.sh` desde el clon.
- Para subir: `add_repo` owner `ddemiguel2007-dotcom`, repo `claude-skills`, access `push`; clona, haz commit en `main`, push, y actualiza la tabla del README.
- No copies las skills que ya vienen de claude.ai o de plugins (anthropic-skills, figma, adobe...): esas ya se sincronizan solas.
