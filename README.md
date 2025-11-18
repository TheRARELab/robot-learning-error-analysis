# robot-learning-error-analysis

## Visualizing Failures

This is a pipeline for aggregating rater timelines from CSV exports and exploring disagreements or non-standard labels in the browser.

### Contents
- `generate_comparison.py` — loads the per-rater CSV exports, normalizes the label ranges, and produces a combined `rater_label_comparison.csv`.
- `rater_comparison_viewer.html` — interactive table that lets you compare raters label-by-label (open in a browser after generating the CSV).
- `rater_failures_viewer.html` — filtered view that highlights any labels other than the neutral set (`Time`, `Success`, `Failure`).

### Usage
1. **Generate the merged CSV**
   ```bash
   python generate_comparison.py
   ```
   This script parses each rater’s JSON `videoLabels`, extracts every `(filename, label, start, end)` range, and pivots the data so each row holds a video/label pair with one column per rater. The output file `rater_label_comparison.csv` is overwritten each time.

2. **Open the comparison viewer**
   - Double-click `rater_comparison_viewer.html` (or serve it via any static web server) to inspect the full table. The page automatically reloads the CSV every few seconds so you can keep it open while iterating.

3. **Open the failures viewer**
   - Launch `rater_failures_viewer.html` to focus on potential labeling issues. It:
     - Excludes the neutral labels (`Time`, `Success`, `Failure`) so only unusual annotations surface.
     - Adds color-coded grouping by filename.
     - Includes a search box for quick filtering.
     - Appends a placeholder `Video` column where you can wire up links to the source footage.
