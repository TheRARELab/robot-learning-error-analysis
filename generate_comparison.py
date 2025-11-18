import pandas as pd
import json

# ---- CONFIG ----
csv_files = {
    "Vidhi": "Vidhi_50.csv",
    "Grant": "Grant_50.csv",
    "Amanuel": "Amanuel_50.csv"
}

# ---- LOAD AND PARSE ----
def extract_labels(df, rater_name):
    data = []
    for _, row in df.iterrows():
        try:
            labels = json.loads(row["videoLabels"])
        except Exception:
            continue
        filename = row["filename"]
        for label in labels:
            label_name = label["timelinelabels"][0]
            for r in label["ranges"]:
                start, end = r.get("start"), r.get("end")
                data.append({
                    "filename": filename,
                    "label": label_name,
                    "start": start,
                    "end": end,
                    "rater": rater_name
                })
    return pd.DataFrame(data)

# ---- COMBINE ALL RATERS ----
all_dfs = []
for rater, path in csv_files.items():
    df = pd.read_csv(path)
    parsed = extract_labels(df, rater)
    all_dfs.append(parsed)
merged = pd.concat(all_dfs)

# ---- AGGREGATE ----
pivot = (
    merged.groupby(["filename", "label", "rater"])
    .apply(lambda x: "; ".join(f"{s}-{e}" for s, e in zip(x["start"], x["end"])))
    .reset_index(name="ranges")
)

# Pivot raters into separate columns
final_df = pivot.pivot_table(index=["filename", "label"], columns="rater", values="ranges", aggfunc="first").reset_index()
final_df.fillna("NA", inplace=True)

# ---- EXPORT ----
output_path = "rater_label_comparison.csv"
final_df.to_csv(output_path, index=False)
print(f"✅ Combined CSV saved as '{output_path}'")
print("Now open 'rater_comparison_viewer.html' in your browser to view the visualization.")
