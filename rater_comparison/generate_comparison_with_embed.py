import pandas as pd
import json
import re
import os
from pathlib import Path

# -----------------------------------------------------
# CONFIG: Rater files mapping
# -----------------------------------------------------
RATER_FILES = {
    "Vidhi": "Vidhi_50.csv",
    "Grant": "Grant_50.csv",
    "Amanuel": "Amanuel_50.csv"
}

# -----------------------------------------------------
# Mapping of video IDs to SharePoint UniqueIds for embed
# -----------------------------------------------------
VIDEO_GUID_MAP = {
    "0111": "113fef3c-1567-4941-a655-d6bf6ce32a0b",
    "0112": "8787ea09-b54e-4346-a6a2-c40e9c9c1ea4",
    "0113": "03c0579a-a676-40ae-8f73-cc93d3099156",
    # Add further mappings here:
    # "0112": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    # "0113": "yyyyyyyy-yyyy-yyyy-yyyy-yyyyyyyyyyyy",
}

# Base embed URL pattern
EMBED_URL_TEMPLATE = (
    "https://usfedu.sharepoint.com/teams/RARELabGRP-robot-learning/"
    "_layouts/15/embed.aspx?UniqueId={GUID}&embed=%7B%22ust%22%3Afalse%2C%22hv%22%3A%22CopyEmbedCode%22%7D"
)

OUTPUT_CSV = "combined_rater_with_embed.csv"


def extract_video_id(filename):
    """
    Extract numeric id from filename like '0111.mp4' → '0111'
    """
    m = re.match(r"(\d+)", filename)
    return m.group(1) if m else None


def parse_video_labels(field):
    """
    Parse the videoLabels JSON-like field, return list of dicts:
    { "label": ..., "start": ..., "end": ... }
    """
    try:
        items = json.loads(field)
    except:
        return []
    out = []
    for entry in items:
        labels = entry.get("timelinelabels") or entry.get("timelineLabels") or []
        ranges = entry.get("ranges") or []
        if not labels or not ranges:
            continue
        label = labels[0]
        for r in ranges:
            s = r.get("start")
            e = r.get("end")
            out.append({"label": label, "start": s, "end": e})
    return out


records = []
for rater_name, csv_path in RATER_FILES.items():
    df = pd.read_csv(csv_path)
    for _, row in df.iterrows():
        filename = row["filename"]
        vid_id = extract_video_id(filename)
        guid = VIDEO_GUID_MAP.get(vid_id)
        embed_url = EMBED_URL_TEMPLATE.format(GUID=guid) if guid else ""
        labels = parse_video_labels(row["videoLabels"])
        if not labels:
            records.append({
                "filename": filename,
                "video_id": vid_id,
                "embed_url": embed_url,
                "label": None,
                "rater": rater_name,
                "start": None,
                "end": None
            })
        else:
            for lab in labels:
                records.append({
                    "filename": filename,
                    "video_id": vid_id,
                    "embed_url": embed_url,
                    "label": lab["label"],
                    "rater": rater_name,
                    "start": lab["start"],
                    "end": lab["end"]
                })

combined = pd.DataFrame(records)
combined.to_csv(OUTPUT_CSV, index=False)
print(f"✅ Saved combined CSV with embed links → {OUTPUT_CSV}")
