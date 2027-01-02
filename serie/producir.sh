#!/bin/bash
# Arma sola, sin Claude, la parte que sigue a partir del guion ya escrito en episodios/NNN.
# Corre en GitHub Actions (producir.yml, con moldea-web al lado). Uso: producir.sh [NNN]. Con GUARDAR=1 la deja en la rama cola.
# Guion: episodios/NNN/episodio.json y texto.txt, o con votación episodio-a.json/episodio-b.json y texto-a.txt/texto-b.txt.
set -euo pipefail; cd "$(dirname "$0")"
ult=$(python3 -c "import csv; print(max([int(f['carpeta']) for f in csv.DictReader(open('publicados.csv'))], default=0))")
if git fetch -q --depth 1 origin cola 2>/dev/null; then
  for d in $(git ls-tree --name-only FETCH_HEAD); do
    [[ $d =~ ^[0-9]{3}$ ]] && [ $((10#$d)) -gt "$ult" ] && [ -z "${1:-}" ] && { echo "La parte $d ya está en la cola: no hago otra."; exit 0; }
  done
fi
N=${1:-$(printf %03d $((ult + 1)))}; C=episodios/$N; P=$(printf %03d $((10#$N - 1)))
if [ -f $C/episodio-a.json ]; then
  # votos de la parte anterior en Instagram; empate, sin votos o sin poder leerlos: A, sin decir que eligió el público
  v=$(python3 publicar.py votos $P 2>/dev/null || true); echo "${v:-no se pudieron leer los votos de $P}"
  a=$(grep -oP 'A \K\d+' <<<"$v" || echo 0); b=$(grep -oP 'B \K\d+' <<<"$v" || echo 0)
  g=$([ "$b" -gt "$a" ] && echo b || echo a); reales=$([ $((a + b)) -gt 0 ] && echo 1 || echo "")
  python3 - "$C" "$g" "$reales" <<'EOF'
import json, sys
c, g, reales = sys.argv[1:]; e = json.load(open(f"{c}/episodio-{g}.json", encoding="utf-8"))
if not reales and e.get("sin_votos"): e["cortes"][0]["dice"][2] = e["sin_votos"]  # no hubo votos: no se dice "ustedes eligieron"
json.dump(e, open(f"{c}/episodio.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
EOF
  cp $C/texto-$g.txt $C/texto.txt
  echo "- $N (hecha sola): $([ -n "$reales" ] && echo "ganó ${g^^}, A $a, B $b" || echo "sin votos, va A")" >> historia.md
elif [ -f $C/episodio.json ]; then echo "- $N (hecha sola)" >> historia.md
else echo "::error::Falta el guion de la parte $N (episodios/$N). Hay que escribirlo con Claude."; exit 1; fi
[ -s $C/texto.txt ] || { echo "::error::falta $C/texto.txt"; exit 1; }
for ronda in 1 2; do  # si la voz no sale clara, se graba otra vez y se elige la mejor de todas las tomas
  python3 voces.py $C/episodio.json $C/tomas/$ronda || { [ $ronda = 1 ] && exit 1; break; }  # sin cupo para regrabar: queda la primera
  python3 cortar.py $C/episodio.json "$C/tomas/*/voz-dialogo-*.wav" $C/voces | tee /tmp/partir.txt
  cl=$(grep -oP 'claridad \K[0-9.]+' /tmp/partir.txt | sort -n | tail -1)
  if python3 -c "import sys; sys.exit(float('${cl:-0}') >= .88)"; then  # el corte rápido no alcanzó: el que prueba todo
    python3 partir.py $C/episodio.json "$C/tomas/*/voz-dialogo-*.wav" $C/voces | tee /tmp/partir.txt
    cl=$(grep -oP 'claridad \K[0-9.]+' /tmp/partir.txt | sort -n | tail -1)
  fi
  python3 -c "import sys; sys.exit(float('${cl:-0}') < .88)" && break
done
python3 -c "import sys; sys.exit(float('${cl:-0}') < .88)" || { echo "::error::La voz salió poco clara ($cl): no se guarda"; exit 1; }
python3 tiempos.py $C && python3 grabar.py $C "${WEB:-../../moldea-web}/index.html" | tee /tmp/grabar.txt
grep "^OJO" /tmp/grabar.txt | sed 's/^/::warning::/' || true
# control: 720x1280, 30 fps y sonido cerca de -14 LUFS
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 $C/video.mp4 | grep -q "^720,1280,30/1" || { echo "::error::el video no es 720x1280 a 30 fps"; exit 1; }
lufs=$(ffmpeg -nostats -i $C/video.mp4 -af ebur128 -f null - 2>&1 | grep -oP '^\s+I:\s+\K-?[0-9.]+' | tail -1)
python3 -c "import sys; sys.exit(not -16.5 <= float('$lufs') <= -11.5)" || { echo "::error::sonido en $lufs LUFS"; exit 1; }
echo "Lista la parte $N: claridad $cl, $lufs LUFS"
if [ "${GUARDAR:-}" = 1 ]; then bash guardar.sh $N; fi
