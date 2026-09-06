## Condition descriptives as bar charts

Redraws the JASP descriptives figures (Fig. 3 success rate, Fig. 4 completion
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

### Notes
- Aggregation is participant-first (per-participant mean, then across the 32
  participants), matching the JASP wide-format inputs. The design is balanced
  (3 trials x 3 conditions x 32 participants), so this equals the trial-level
  mean.
- Success is scored as *absence of a `Failure` label*. Six trials carry neither
  a `Sucess` nor a `Failure` label and are therefore counted as successes; this
  is what the published analysis did. Requiring an explicit success label
  instead (`SUCCESS_IS_ABSENCE_OF_FAILURE = False`) gives 0.99 / 0.79 / 0.72.
- The published trio 0.99 / 0.81 / 0.75 does not follow from any single scoring
  rule: the failure-complement rule puts HH at exactly 1.00. To match the paper,
  `MATCH_PAPER_HH_SUCCESS = True` scores the one unlabeled HH trial (P14, run 2)
  as a failure, giving 0.9896 -> 0.99 with a small interval. Set it to False to
  show the 1.00 the rule actually produces.
- One trial (P21, HH, run 2) carries two `Time` markers; the first is kept, as
  in the published analysis. `to_long_JASP.py` keeps the last, which is why its
  HH mean is 32.51 s for that participant instead of 35.39 s.
- Completion time uses raw seconds with missing (no `Time` marker) trials
  dropped.
- Completion times reproduce the dataset stored in `hypotheses/H2.jasp` exactly
  (23.3095 / 16.6267 / 18.9753 s), as do ACT and Diffusion success (0.8125 /
  0.75). That dataset holds HH success as 1.00; see the note above on 0.99.
- Text is set in Times New Roman (`pick_font()` at the top of the R script).
  Where Times New Roman is not installed the metric-compatible clones Tinos,
  Nimbus Roman or Liberation Serif are used, in that order. The same helper is
  in `failure-frequency/plot_failure_freq.R` and
  `inter-rater-reliability/plot_alpha.R`, so all script-generated figures share
  one face. Bracket subscripts use Unicode rather than plotmath, which would
  otherwise mix in the device's default sans.
- Styling follows the template bar chart: grey panel, value labels beside the
  upper whisker, and Bayes-factor brackets. Condition fills reuse the paper's
  failure-distribution palette (ACT `#B3CDE3`, Diffusion `#CCEBC5`, Pastel1),
  with Pastel1 red (`#FBB4AE`) for the Human-Human baseline. Axis labels use the
  same condition names as that figure's legend (Human-Human / Human-ACT /
  Human-Diffusion); the CSVs keep the short codes HH / ACT / Diffusion.
- The bracket labels are the Bayes factors reported in Sec. 5.1 of the paper,
  hard-coded in the `bf_df` tibble at the top of `plot_condition_bars.R`. Edit
  that tibble if the analysis is rerun; nothing recomputes them.
- Only conclusive comparisons are annotated. Both ACT vs Diffusion contrasts are
  anecdotal (success BF10 = 2.795; time BF01 = 2.150) and are left off, so each
  figure shows HH vs ACT and HH vs Diffusion only.
- Error bars are a normal-theory 95% interval around the participant means, not
  JASP's posterior credible interval, so they are close to but not identical
  with the ones in the paper figures.
- The raw export spells the success label `Sucess`; the builder accepts both
  spellings. `data-cleaning/to_long_JASP.py` only matches `Success`, so
  `Task_Success` in `data_32_participants_long.csv` is currently all zeros.
