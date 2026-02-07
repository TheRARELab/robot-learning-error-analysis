# Human–Robot Collaboration Failures in Generative Visuomotor Models (RSS 2026 submission artifact)

The repository contains the data-processing scripts, rating exports, and analysis files needed to reproduce the result from the paper.

## Quickstart

### 1) Build cleaned long + wide tables (Python)

From repo root:

```bash
cd data-cleaning
cp ../final_rating/rating_raw.csv ./rating_raw.csv
python clean_raw_data.py
python to_long_JASP.py
python to_wide_JASP.py
```

Outputs (written into `data-cleaning/`):
- `data_32_participants_long.csv` — trial-level rows (PID × Condition × Trial)
- `data_32_participants_wide.csv` — participant-level aggregates (ready for JASP)

### 2) Failure frequency plot (Python + R)

`failure-frequency/build_failure_freq.py` reads `../rating_raw.csv` (a file at the repo root). Point it at the paper’s raw export:

```bash
ln -sf final_rating/rating_raw.csv rating_raw.csv
cd failure-frequency
python build_failure_freq.py
Rscript plot_failure_freq.R
```

Outputs (written into `failure-frequency/`):
- `failure_freq_by_condition.csv`
- `failure_frequency_stacked_by_condition.pdf`

### 3) Inter-rater reliability (Krippendorff’s alpha)

```bash
cd inter-rater-reliability
python build_alpha_starting_frame.py \
  --csv-dir ../labeler_csvs \
  --glob "*_second.csv" \
  --outdir out \
  --plot \
  --save-artifacts
```

Outputs:
- `inter-rater-reliability/out/alpha_by_window.csv`
- `inter-rater-reliability/out/alpha_by_window.png` (if `--plot` is set)

## JASP analyses

Open the `.jasp` files in `hypotheses/` with JASP for the emperical tests.
