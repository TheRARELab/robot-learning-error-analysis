# Human-Robot Collaboration Performance and Failure Taxonomy in Generative Visuomotor Models

**[Project page](https://amanuelergogo.github.io/act-diffusion-failures/) · [Paper (PDF)](https://amanuelergogo.github.io/act-diffusion-failures/paper.pdf) · [Video](https://amanuelergogo.github.io/act-diffusion-failures/assets/study-video.mp4) · [Hugging Face collection](https://huggingface.co/collections/therarelab/collaboration-failures-hri-2027-6b171997607c3c0b24aa9fb2) · [Failure codebook](https://huggingface.co/spaces/therarelab/hrc-failures) · [Data explorer](https://huggingface.co/spaces/therarelab/hrc-experiment-explorer)**

This repository contains the data-processing scripts, human failure annotations and rating exports, inter-rater reliability analysis, JASP files for hypothesis testing, and figure scripts for our HRI 2027 paper. The datasets, policy checkpoints, study videos and interactive tools are on Hugging Face, linked below.

## Resources

| Resource | Link | Description |
|---|---|---|
| Project page | [amanuelergogo.github.io/act-diffusion-failures](https://amanuelergogo.github.io/act-diffusion-failures/) | Paper, video, key findings and the failure taxonomy |
| Hugging Face collection | [Collaboration Failures (HRI 2027)](https://huggingface.co/collections/therarelab/collaboration-failures-hri-2027-6b171997607c3c0b24aa9fb2) | All datasets, models and tools below in one place |
| Failure codebook | [therarelab/hrc-failures](https://huggingface.co/spaces/therarelab/hrc-failures) | Each failure category with its definition, a representative clip and every coded segment |
| Data explorer | [therarelab/hrc-experiment-explorer](https://huggingface.co/spaces/therarelab/hrc-experiment-explorer) | Interactive explorer over the per-trial study data (success, completion time, safety, failures) |
| Study videos | [therarelab/codebook-videos](https://huggingface.co/datasets/therarelab/codebook-videos) | The 288 overhead trial recordings that were coded (32 participants × 3 conditions × 3 trials) |
| Demonstrations | [therarelab/medication_kitting_so100_so101_602](https://huggingface.co/datasets/therarelab/medication_kitting_so100_so101_602) | All 602 medication-kitting demonstrations (SO100 + SO101), LeRobot v3.0 |
| ACT policy (deployed) | [therarelab/act_medication_kitting_602](https://huggingface.co/therarelab/act_medication_kitting_602) | ACT checkpoint the robot ran in the Human-ACT condition |
| Diffusion Policy (deployed) | [therarelab/diffusion_policy_medication_kitting_602](https://huggingface.co/therarelab/diffusion_policy_medication_kitting_602) | Diffusion Policy checkpoint the robot ran in the Human-Diffusion condition |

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

LeRobot-format teleoperation demonstrations collected with the `so101_follower` arm at 30 FPS, with overhead and wrist cameras (640×480). Each task has 50 episodes.

| Hugging Face dataset | Task | Frames | Size |
|---|---|---:|---:|
| [therarelab/bottles_red_green](https://huggingface.co/datasets/therarelab/bottles_red_green) | Retrieve both bottles | 27,432 | 439 MB |
| [therarelab/bottle_red_left](https://huggingface.co/datasets/therarelab/bottle_red_left) | Retrieve red bottle from left | 31,130 | 461 MB |
| [therarelab/bottle_green_right](https://huggingface.co/datasets/therarelab/bottle_green_right) | Retrieve green bottle from right | 17,075 | 276 MB |

These three tasks, merged with the lab's other medication-kitting recordings (SO100 and SO101 arms), are also available as a single LeRobot v3.0 dataset: [therarelab/medication_kitting_so100_so101_602](https://huggingface.co/datasets/therarelab/medication_kitting_so100_so101_602) (602 episodes, 286,484 frames).

```python
from lerobot.datasets.lerobot_dataset import LeRobotDataset
ds = LeRobotDataset("therarelab/medication_kitting_so100_so101_602")
```

## Policy checkpoints

The study deployed ACT and Diffusion Policy models trained with [LeRobot](https://github.com/huggingface/lerobot) 0.3.4 for 100,000 steps on [therarelab/bottles_red_green](https://huggingface.co/datasets/therarelab/bottles_red_green). Checkpoints are float32 `safetensors` files.

| Hugging Face model | Policy | Parameters | Size | Vision backbone |
|---|---|---:|---:|---|
| [therarelab/act_medication_kitting_602](https://huggingface.co/therarelab/act_medication_kitting_602) | ACT | 51,668,662 | 207 MB | ResNet-18, ImageNet initialized, shared across both camera views |
| [therarelab/diffusion_policy_medication_kitting_602](https://huggingface.co/therarelab/diffusion_policy_medication_kitting_602) | Diffusion Policy | 266,622,824 | 1.07 GB | ResNet-18, trained from scratch, shared across both camera views |

ACT uses an action-chunk size of 100 and a 512-dimensional transformer. Its VAE encoder contains approximately 17.3M parameters and is not used during inference.

The Diffusion Policy uses a `512 → 1024 → 2048` U-Net with approximately 255.4M parameters.

Load a checkpoint in LeRobot with `--policy.path=therarelab/act_medication_kitting_602` (or `therarelab/diffusion_policy_medication_kitting_602`).

## Citation

```bibtex
@inproceedings{ergogo2027hrc,
  title     = {{Human-Robot Collaboration Performance and Failure Taxonomy
               in Generative Visuomotor Models}},
  author    = {Ergogo, Amanuel and Henderson, Grant and
               Osorio Vela, Miguel Mateo and Mudaliar, Vidhi
               and Han, Zhao},
  booktitle = {Proceedings of the 22nd ACM/IEEE International
               Conference on Human-Robot Interaction (HRI '27)},
  year      = {2027},
  location  = {Santa Clara, CA, USA},
  address   = {New York, NY, USA},
  numpages  = {10},
  publisher = {Association for Computing Machinery}
}
```
