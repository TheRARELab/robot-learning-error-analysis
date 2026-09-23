## Condition descriptives as bar charts

Draws the descriptives figures (Fig. 3 success rate, Fig. 4 completion
time) as bar charts with 95% error bars.

### Inputs

- `../rating_raw.csv` (at repo root)

### Steps

1) Build the per-condition summary (Python 3 + pandas):

   ```bash
   cd condition-descriptives
   python build_condition_summary.py
   ```

   Outputs:
   - `condition_by_participant.csv` — participant × condition means
   - `condition_summary.csv` — mean, sd, se and 95% interval per condition

2) Render the bar charts (R with tidyverse/ggplot2):

   ```bash
   cd condition-descriptives
   Rscript plot_condition_bars.R
   ```

   Outputs:
   - `success_rate_by_condition_bar.pdf`
   - `completion_time_by_condition_bar.pdf`
   - `success_and_time_by_condition_bar.pdf` (only if `patchwork` is installed)
