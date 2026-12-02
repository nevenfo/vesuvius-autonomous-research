#!/bin/bash
# EXP-037 — inférence reader-v2-LO (figée) sur les SV publiés 1447 (ordre publié) ; README §3. Reprenable.
set -u
W=${VESRES_WORK:-$HOME/vesuvius-work}
PK=$W/.venv-koine/Scripts/python.exe
CK=$W/runs/EXP-018/train/ckpt_040000.pth
for id in 20260928183145-w062 20260928183143-w058 20250702235910-auto_grown_20250702235910292; do
  D=$W/runs/EXP-037/$id; mkdir -p "$D"
  [ -f "$D/pred_lo.tif" ] && continue
  $PK -m koine_machines.inference.infer "$W/cache/segments/PHerc1447_sv/$id/sv.zarr" "$CK" "$D/pred_lo.tif" --overlap 0.5 --blend-mode hann --batch-size 8 --no-compile --direction forward > "$D/infer.log" 2>&1 || echo "$id infer FAIL"
  echo "$id done $(date +%T)"
done
echo ALLDONE
