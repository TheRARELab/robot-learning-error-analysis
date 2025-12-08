## Failure frequency extraction and plotting

This folder holds the code to turn raw ratings into failure-frequency plots.

### Inputs
- `../rating_raw.csv` (at repo root)

### Steps
1) Build failure counts per condition (Python 3 + pandas):
   ```bash
   cd failure-types
   python build_failure_freq.py
   ```
   Outputs: `failure_freq_by_condition.csv` (clear name for downstream plotting).

2) Render the stacked bar chart (R with ggplot2 + ggtext + tidyverse):
   ```bash
   cd failure-types
   Rscript plot_failure_freq.R
   ```
   Outputs: `failure_frequency_stacked_by_condition.pdf` (labeled bars + totals).
