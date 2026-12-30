#!/bin/bash
# Deja una parte terminada en la rama "cola", de donde sale sola. Uso: guardar.sh NNN
set -euo pipefail; N=$1; cd "$(dirname "$0")"; A=$PWD/episodios/$N; U=$(git remote get-url origin)
[ -s "$A/portada.jpg" ] || ffmpeg -v error -ss 1 -i "$A/video.mp4" -frames:v 1 -q:v 2 "$A/portada.jpg"
for f in video.mp4 portada.jpg texto.txt episodio.json; do [ -s "$A/$f" ] || { echo "falta $f"; exit 1; }; done
[ "$(wc -m < "$A/texto.txt")" -le 2200 ] || { echo "texto demasiado largo"; exit 1; }
T=$(mktemp -d); cd "$T"; git init -q -b cola
if git ls-remote --exit-code "$U" cola >/dev/null 2>&1; then git fetch -q --depth 1 "$U" cola; git archive FETCH_HEAD | tar -x; fi
mkdir -p "$N"; cp "$A"/{video.mp4,portada.jpg,texto.txt,episodio.json} "$N/"
for d in [0-9][0-9][0-9]; do [ $((10#$d)) -ge $((10#$N - 9)) ] || rm -rf "$d"; done  # quedan las últimas diez
git add .; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "Partes listas"; git push -qf "$U" cola 2>/dev/null || true
[ "$(git ls-remote "$U" cola | cut -f1)" = "$(git rev-parse HEAD)" ] && echo "en cola: $(ls -d [0-9]*/ | tr -d / | tr '\n' ' ')" || { echo "no se pudo subir"; exit 1; }
