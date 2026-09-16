# Human-Robot Collaboration Performance and Failure Taxonomy in Generative Visuomotor Models
[![arXiv](https://img.shields.io/badge/arXiv-Paper-b31b1b?logo=arxiv&logoColor=white)](ARXIV_URL)
[![Failure Taxonomy](https://img.shields.io/badge/Failure%20Taxonomy-Space-FFD21E?logo=huggingface&logoColor=000000)](https://huggingface.co/spaces/anonymoushrc/Codebook)
[![Dataset](https://img.shields.io/badge/Dataset-Download-2da44e?logo=github&logoColor=white)](https://github.com/TheRARELab/robot-learning-error-analysis/releases/download/v1.0.0/dataset.zip)
[![Models](https://img.shields.io/badge/Models-Download-2da44e?logo=github&logoColor=white)](https://github.com/TheRARELab/robot-learning-error-analysis/releases/download/v1.0.0/models.zip)
[![Video](https://img.shields.io/badge/Video-Watch-FF0000?logo=youtube&logoColor=white)](VIDEO_URL)
[![Project Page](https://img.shields.io/badge/Project-Page-0969da?logo=githubpages&logoColor=white)](PROJECT_PAGE_URL)



This repository contains data-processing and preprocessing scripts, human failure annotations and rating exports, inter-rater reliability analysis, JASP files for hypothesis testing, datasets used to train the visuomotor policies and ACT and Diffusion Policy checkpoints deployed in the collaborative medication dispensing study.

<!-- <img width="700" alt="image" src="https://github.com/user-attachments/assets/0498e99b-021f-4bc7-8e22-725d084f7aff" /> -->

## Reproducing the results

### 1. Build JASP inputs for analysis

From the repository root:

```bash
cd data-cleaning
cp ../final_rating/rating_raw.csv ./rating_raw.csv
python clean_raw_data.py
python to_long_JASP.py
python to_wide_JASP.py
```

Outputs:

- `data-cleaning/data_32_participants_long.csv` — trial-level data (`participant × condition × trial`)
- `data-cleaning/data_32_participants_wide.csv` — participant-level aggregates for JASP

### 2. Generate failure-frequency results

```bash
ln -sf final_rating/rating_raw.csv rating_raw.csv
cd failure-frequency
python build_failure_freq.py
Rscript plot_failure_freq.R
```

Outputs:

- `failure-frequency/failure_freq_by_condition.csv`
- `failure-frequency/failure_frequency_stacked_by_condition.pdf`

### 3. Compute inter-rater reliability

Krippendorff's alpha is computed with:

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
- `inter-rater-reliability/out/alpha_by_window.png`

### 4. For hypotheses testing

Open the `.jasp` files in `hypotheses/` with [JASP](https://jasp-stats.org/) to reproduce the empirical hypothesis tests reported in the paper.

## Datasets

LeRobot-format teleoperation demonstrations collected with the `so101_follower` arm at 30 FPS. Each task contains 50 episodes.

**[Download dataset](https://github.com/TheRARELab/robot-learning-error-analysis/releases/download/v1.0.0/dataset.zip)**

| Directory | Task | Frames | Size |
|---|---|---:|---:|
| `bottles_red_green/` | Retrieve both bottles | 27,432 | 439 MB |
| `bottle_red_left/` | Retrieve red bottle from left | 31,130 | 461 MB |
| `bottle_green_right/` | Retrieve green bottle from right | 17,075 | 276 MB |

Each directory contains:

- `data/` — Parquet trajectory data
- `videos/` — MP4 observations
- `meta/` — dataset metadata, including `info.json` and episode statistics

## Policy checkpoints

The study deployed ACT and Diffusion Policy models trained on the datasets above. Checkpoints are provided as float32 `safetensors` state dictionaries.

**[Download model checkpoints](https://github.com/TheRARELab/robot-learning-error-analysis/releases/download/v1.0.0/models.zip)**

| File | Policy | Parameters | Size | Vision backbone |
|---|---|---:|---:|---|
| `ACT.safetensors` | ACT | 51,668,662 | 207 MB | ResNet-18, ImageNet initialized, shared across both camera views |
| `Diffusion.safetensors` | Diffusion Policy | 266,622,824 | 1.07 GB | ResNet-18, trained from scratch, shared across both camera views |

ACT uses an action-chunk size of 100 and a 512-dimensional transformer. Its VAE encoder contains approximately 17.3M parameters and is not used during inference.

The Diffusion Policy uses a `512 → 1024 → 2048` U-Net with approximately 255.4M parameters.

## Citation

If you use the dataset, models, failure taxonomy, or analysis code, please cite our paper:

```bibtex
@article{ergogo2026hrc,
  title   = {Human-Robot Collaboration Performance and Failure Taxonomy in Generative Visuomotor Models},
  author  = {...},
  journal = {...},
  year    = {2026}
}
```

> Citation information will be updated after publication.
