"""Aggregate per-failure frequencies by condition from the raw rating."""

import json
from collections import Counter

import pandas as pd

# Cleaned labels live at project root
input_file = "../rating_raw.csv"
output_file = "failure_freq_by_condition.csv"

# Official taxonomy (8 failures)
VALID_FAILURES = {
    "Passive Wait",
    "Redundant Retrieval",
    "Missed Grab",
    "Task Model Uncertainty",
    "Capability Miscalibration",
    "Safety Avoidance",
    "Safety Conflict",
    "Slippage",
}

NON_FAILURE_LABELS = {"Time", "Sucess", ""}

print(f"Reading raw csv from {input_file}")
df = pd.read_csv(input_file)

records = []
unknown = Counter()

# Iterate rows, parse label JSON, and collect valid failure events
for _, row in df.iterrows():
    cond = row["condition"]
    vlabels = row.get("videoLabels", None)

    if pd.isna(vlabels) or vlabels == "[]":
        continue

    try:
        events = json.loads(vlabels)
    except Exception:
        continue

    if not isinstance(events, list):
        continue

    for ev in events:
        labels = ev.get("timelinelabels", [])
        if isinstance(labels, str):
            labels = [labels]

        for lab in labels:
            lab = lab.strip()

            # skip obvious non-failure labels
            if lab in NON_FAILURE_LABELS:
                continue

            # map "Drop Out of Box" -> "Slippage"
            if lab == "Drop Out of Box":
                lab = "Slippage"

            if lab in VALID_FAILURES:
                records.append({"failure": lab, "condition": cond})
            else:
                # anything unexpected gets counted here for debugging
                unknown[lab] += 1

# Aggregate: frequency per failure × condition
freq_df = (
    pd.DataFrame(records)
      .groupby(["failure", "condition"])
      .size()
      .reset_index(name="frequency")
)

# Optional: order failures by total frequency for consistent plotting
order = (
    freq_df.groupby("failure")["frequency"]
           .sum()
           .sort_values(ascending=False)
           .index
)
freq_df["failure"] = pd.Categorical(freq_df["failure"],
                                    categories=order,
                                    ordered=True)
freq_df = freq_df.sort_values(["failure", "condition"])

freq_df.to_csv(output_file, index=False)

print(f"Wrote {output_file} with shape {freq_df.shape}")
