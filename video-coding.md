# README — IRR Data Format for Video Coding (Krippendorff’s α)

This short guide shows the **CSV format** we use to compute **inter-coder agreement** (Krippendorff’s alpha, nominal) for the video-coded HRI/HRC failures.

## Purpose
We measure agreement on **binary, multi-label decisions**: for each **unit** (trial or time-segment) and **failure category**, each coder marks **1 = present** or **0 = absent**. Krippendorff’s α (nominal) handles 0/1 data and **allows missing** values.

## Unit of analysis
- **unit_id:** `trial_###` or a finer **segment** id if you sliced trials.
- **category:** emergent failure label (string), one row per (unit, category, coder).
- **coder:** coder identifier (e.g., `C1`, `C2`, `C3`).
- **label:** 0/1 (present/absent). Leave blank/NA if coder did not rate that unit–category.

## File format (long form)
Create a single CSV named, for example, `irr_annotations_long.csv`:

| unit_id  | category               | coder | label |
|----------|------------------------|:-----:|:-----:|
| T001     | timing_delay           |  C1   |   1   |
| T001     | timing_delay           |  C2   |   1   |
| T001     | redundant_retrieval    |  C1   |   0   |
| T001     | redundant_retrieval    |  C2   |   1   |
| T002     | timing_delay           |  C1   |   0   |
| T002     | timing_delay           |  C2   |   0   |
| T002     | space_conflict         |  C1   |   1   |
| T002     | space_conflict         |  C2   |       |  ← missing (coder didn’t rate)
| T003     | timing_delay           |  C1   |   1   |
| T003     | timing_delay           |  C2   |   1   |

Notes:
- **Multi-label:** if a unit has multiple failures, you’ll have multiple rows (one per category).
- **Missing values:** leave empty; α will ignore missing coder–unit pairs.

## Pivot to α input (wide matrix of coders)
Krippendorff’s α expects a **matrix** with **rows = coders**, **columns = items**. Each “item” here is a **(unit_id, category)** pair.

```python
import pandas as pd
import krippendorff

df = pd.read_csv("irr_annotations_long.csv")
# Build item ids: one column per unique (unit, category)
df["item"] = df["unit_id"] + " | " + df["category"]

# Long → wide: columns = coders, rows = items (values = 0/1/NA)
M = df.pivot_table(index="item", columns="coder", values="label")

# To compute overall α across all categories:
alpha_overall = krippendorff.alpha(reliability_data=M.T.to_numpy(), level_of_measurement='nominal')
print("α (overall):", round(alpha_overall, 3))

# To compute α per category (optional):
for cat, sub in df.groupby("category"):
    Mw = sub.pivot_table(index="unit_id", columns="coder", values="label")
    a = krippendorff.alpha(reliability_data=Mw.T.to_numpy(), level_of_measurement='nominal')
    print(f"α ({cat}):", round(a, 3))
