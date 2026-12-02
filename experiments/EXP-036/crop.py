import sys, numpy as np, tifffile
from PIL import Image
roll, seg, y, x, h, w, ds, out = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]), sys.argv[8]
base = f"C:/Users/FlowUP/vesuvius-work/refs/official/{roll}/{seg}/"
rows = []
for m in sys.argv[9].split(","):
    a = np.squeeze(tifffile.imread(base + m + ".tif")).astype(np.float32)
    if a.ndim == 3: a = a[..., 0]
    c = a[y:y+h:ds, x:x+w:ds]
    c = (c - np.percentile(c, 1)) / (np.percentile(c, 99.7) - np.percentile(c, 1) + 1e-6)
    rows.append(np.pad(np.clip(c, 0, 1) * 255, ((3, 3), (0, 0)), constant_values=255))
Image.fromarray(np.concatenate(rows, 0).astype(np.uint8)).save(out)
