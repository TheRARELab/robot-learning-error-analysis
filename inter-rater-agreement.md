# IRR (Krippendorff’s α) — Framewise, 4 Coders

Estimate inter-coder reliability for **single-label** video failures coded **per frame** by **4 coders**. We compute **Krippendorff’s α (nominal)** in Python.

## Data → Matrix

* One CSV **per coder** with columns: `video`, `videoLabels`.
* Each `videoLabels` item:

  ```
  {"ranges":[{"start":<frame>,"end":<frame>}], "timelinelabels":["<Label>"]}
  ```
* Treat `start`/`end` as **frame numbers (inclusive)**.
* Use label **`Time`** only to set a video’s **last frame**.
* **Exclude** from coding (case-insensitive): `Time`, `success/sucess`, `failure`.

**Matrix for α**

* **Rows:** frames (all videos concatenated in natural order, e.g., `0121.mp4`, `0122.mp4`, …).
* **Columns:** coders (C1–C4).
* **Cells:** integers — `0` = none, `1` = Timing Delay, `2+` = other failures (consistent across coders).
* **CSV without header** (comma-separated).

## Build the matrix

```bash
pip install pandas numpy krippendorff
python build_alpha_v5.py \
  --csv-dir ./labeler_csvs \
  --glob "*.csv" \
  --outdir ./out
```

**Outputs**

* `out/irr_frames_matrix.csv`
* `out/frame_index.csv`
* `out/category_codes.json`
* `out/coder_columns.json`

## Compute & interpret α

```python
import numpy as np, pandas as pd, krippendorff

M = pd.read_csv("out/irr_frames_matrix.csv", header=None).to_numpy(float)
a = krippendorff.alpha(reliability_data=M.T, level_of_measurement="nominal")
print(f"α = {a:.3f}")
print("≥0.80 strong; 0.67–0.79 moderate (tentative); <0.67 poor; 0 none; <0 negative (systematic disagreement).")
```

## One-sentence report

> Four raters independently coded framewise failures (0 = none, 1 = Timing Delay, 2+ = others). Krippendorff’s α (nominal) on the frames×raters matrix was **[α]**, indicating **[interpretation per rubric]**.
