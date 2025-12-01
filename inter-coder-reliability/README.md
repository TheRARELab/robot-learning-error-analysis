Inter-Coder Reliability (Onset-Only)
------------------------------------
This script builds per-frame matrices from Label Studio exports and computes nominal Krippendorff’s alpha across multiple window sizes (onset-only). By default it only writes the summary CSV; per-window artifacts are optional.

Quick run (from this folder):
```
python build_alpha_starting_frame.py \
  --csv-dir ../raters_csvs \
  --glob "*second.csv" \
  --outdir ./out
```

Outputs
- Always: `out/alpha_by_window.csv` with columns `window,alpha`.
- Optional: add `--save-artifacts` to also write per-window matrices under `out/window_<N>/` (`irr_frames_matrix.csv`, JASP-friendly matrices, indices, coder/code maps).
- Optional plot: `Rscript plot_alpha.R out/alpha_by_window.csv out/alpha_by_window.png`.

Flags
- `--windows`: override default 0–15 (frames), e.g., `--windows 0 2 4`.
- `--glob`: match coder CSVs (default `*.csv`).
- `--drop-jasp-rows`: `all` (default) or `ge2` for JASP export filtering.
- `--save-artifacts`: write per-window exports.
- `--plot`: call `plot_alpha.R` to generate `alpha_by_window.png`.

Coder CSV requirements: columns include `videoLabels` (or `videolabels`), plus identifiers (`id/ID`, `filename` or `video`). Excludes housekeeping labels: Time, success/sucess, failure (case-insensitive).
