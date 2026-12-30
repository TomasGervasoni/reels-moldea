#!/bin/bash
# Graba las voces. Uso, dentro del repo de la marca: lanzar.sh NNN  ->  episodios/NNN/tomas/
set -euo pipefail; cd "$(dirname "$0")"; C=episodios/$1
R=repos/$(git remote get-url origin | sed -E 's#(\.git)?/?$##; s#.*[:/]([^/]+/[^/]+)$#\1#')/actions
ultima() { gh api "$R/workflows/voces.yml/runs?per_page=1" -q '.workflow_runs[0].id // 0'; }
antes=$(ultima); gh api -X POST "$R/workflows/voces.yml/dispatches" -f ref=main -F "inputs[episodio]=@$C/episodio.json"; id=$antes
for _ in $(seq 12); do sleep 5; id=$(ultima); [ "$id" != "$antes" ] && break; done; [ "$id" != "$antes" ] || { echo "la corrida no arrancó"; exit 1; }
for _ in $(seq 50); do estado=$(gh api "$R/runs/$id" -q '.status+" "+(.conclusion//"")'); [[ $estado == completed* ]] && break; sleep 8; done; echo "$estado"
[ "$estado" = "completed success" ] || { gh api "$R/jobs/$(gh api "$R/runs/$id/jobs" -q '.jobs[0].id')/logs" 2>/dev/null | grep -E "warning|Error" | cut -c30-330 | tail; exit 1; }
git fetch -q origin +voces:refs/remotes/origin/voces; mkdir -p "$C/tomas"; git -C "$(git rev-parse --show-toplevel)" archive origin/voces | tar -x -C "$C/tomas"; ls "$C/tomas"
