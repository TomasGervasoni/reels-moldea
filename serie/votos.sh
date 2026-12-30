#!/bin/bash
# Qué opción ganó en Instagram. Uso, dentro del repo de la marca: votos.sh NNN
set -euo pipefail; cd "$(dirname "$0")"
R=repos/$(git remote get-url origin | sed -E 's#(\.git)?/?$##; s#.*[:/]([^/]+/[^/]+)$#\1#')/actions
ultima() { gh api "$R/workflows/votos.yml/runs?per_page=1" -q '.workflow_runs[0].id // 0'; }
antes=$(ultima); gh api -X POST "$R/workflows/votos.yml/dispatches" -f ref=main -f "inputs[carpeta]=$1"; id=$antes
for _ in $(seq 12); do sleep 5; id=$(ultima); [ "$id" != "$antes" ] && break; done; [ "$id" != "$antes" ] || { echo "la corrida no arrancó"; exit 1; }
for _ in $(seq 30); do estado=$(gh api "$R/runs/$id" -q '.status+" "+(.conclusion//"")'); [[ $estado == completed* ]] && break; sleep 5; done
gh api "$R/jobs/$(gh api "$R/runs/$id/jobs" -q '.jobs[0].id')/logs" 2>/dev/null | grep -oE "VOTOS [a-z0-9]+: .*|RuntimeError.*|AssertionError.*" || { echo "no se pudo leer: $estado"; exit 1; }
