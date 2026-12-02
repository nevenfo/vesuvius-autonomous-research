#!/bin/bash
# EXP-034 — rendu (noflip/flip) + conversion + inférence reader-v2-LO sur 5 segments 1447 (README §3). Reprenable.
set -u
R="$(cd "$(dirname "$0")/../.." && pwd)"
W=${VESRES_WORK:-$HOME/vesuvius-work}
BIN=$W/third_party/vc3d/a7d4f88/x/VC3D-a7d4f88-2026-11-27-win64/bin
VOL=https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr/
PK=$W/.venv-koine/Scripts/python.exe
CK=$W/runs/EXP-018/train/ckpt_040000.pth
for id in 20250502185519-auto_grown_20250502164303733 20250502184845-auto_grown_20250502164121265 \
          20250502184201-auto_grown_20250502163549332 20250502180748-auto_grown_20250502160748721 \
          20250502182142-auto_grown_20250502161324419; do
  for side in noflip flip; do
    D=$W/runs/EXP-034/$id/$side; mkdir -p "$D"
    [ -f "$D/pred_own.tif" ] && continue
    F=""; [ $side = flip ] && F="--flip-normals"
    if [ ! -f "$D/seg/sv.zarr/0/.zarray" ]; then
      "$BIN/vc_render_tifxyz.exe" -v "$VOL" -s "$W/cache/segments/PHerc1447/$id" --scale 1 -g 0 -n 31 $F --tif-output "$D/render" --log-path "$D/render.log" --timeout 60 > "$D/render.out" 2>&1 || { echo "$id $side render FAIL"; continue; }
      $PK "$R/experiments/EXP-025/tifs_to_sv.py" "$D/render" "$D/seg" > /dev/null || { echo "$id $side conv FAIL"; continue; }
    fi
    $PK -m koine_machines.inference.infer "$D/seg/sv.zarr" "$CK" "$D/pred_own.tif" --overlap 0.5 --blend-mode hann --batch-size 8 --no-compile --direction forward > "$D/infer_own.log" 2>&1 || echo "$id $side infer FAIL"
    echo "$id $side done $(date +%T)"
  done
done
echo ALLDONE
