# Human-Robot Collaboration Performance and Failure Taxonomy in Generative Visuomotor Models

The repository contains the data-processing scripts, rating exports, and analysis files needed to reproduce the result from the paper.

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


# Datasets

LeRobot-format teleoperation demos on the `so101_follower` arm, 30 fps, 50 episodes each.

| Directory | Task | Frames | Size |
|---|---|---|---|
| `bottles_red_green/` | Both bottles | 27,432 | 439M |
| `bottle_red_left/` | Red bottle, left | 31,130 | 461M |
| `bottle_green_right/` | Green bottle, right | 17,075 | 276M |

Each directory holds `data/` (parquet), `videos/` (mp4), and `meta/` (`info.json`, episode stats).


# Policy checkpoints

The two policies deployed in the study, as LeRobot 0.3.4 float32 `safetensors` state dicts weights. Both were trained on the dataset described under dataset folder. Together they are 1.2 GB.

| File | Policy | Parameters | Size | Vision backbone |
| --- | --- | --- | --- | --- |
| `ACT.safetensors` | ACT (chunk 100, 512-wide transformer, VAE encoder = 17.3 M of the total and inert at inference) | 51,668,662 | 206,701,072 B | ResNet-18, 11.19 M, ImageNet-init, shared by both camera views |
| `Diffusion.safetensors` | Diffusion (512x1024x2048 U-Net = 255.4 M, five times the whole ACT policy) | 266,622,824 | 1,066,517,744 B | ResNet-18, 11.18 M, from scratch, shared by both camera views |

