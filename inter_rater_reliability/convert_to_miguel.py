#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convert Amanuel_50.csv (flat row-per-annotation) -> Miguel_50.csv (one row per video with videoLabels JSON).

Output columns:
  ["annotation_id","annotator","created_at","id","lead_time","updated_at","video","videoLabels"]

Each video row's `videoLabels` is a JSON list with items like:
  {"ranges":[{"start":<frame>,"end":<frame>}], "timelinelabels":["<Label>"]}

Assumptions:
- start/end are FRAME NUMBERS (inclusive).
- Labels live in one of: value.labels, labels, label, timelinelabels, timelineLabels
- A row belongs to a video referenced by a column that contains an .mp4 path/URL (e.g., 'video').
"""

import argparse, json, ast, re
from pathlib import Path
import pandas as pd

TARGET_COLS = [
    "annotation_id","annotator","created_at","id","lead_time","updated_at","video","videoLabels"
]

# --------- helpers ---------
def parse_maybe_json(x):
    if pd.isna(x): return None
    if isinstance(x, (dict, list)): return x
    s = str(x).strip()
    try:
        return json.loads(s)
    except Exception:
        try:
            return ast.literal_eval(s)
        except Exception:
            return None

def extract_mp4_basename(val):
    if not isinstance(val, str): return None
    m = re.search(r'([^/?#\\]+\.mp4)\b', val, re.I)
    return m.group(1) if m else None

def find_video_col(df):
    # prefer 'video' or any column containing an .mp4 path/URL
    if "video" in df.columns:
        return "video"
    for c in df.columns:
        s = df[c].astype(str)
        if s.str.contains(r"\.mp4\b", case=False, regex=True).any():
            return c
    return None

def pick_first_nonempty(*vals):
    for v in vals:
        if v is None: continue
        if isinstance(v, str) and v.strip() == "": continue
        return v
    return None

def get_start_end(row):
    # try dotted keys (value.start) then plain
    candidates = [
        ("value.start", "value.end"),
        ("start", "end"),
        ("start_frame", "end_frame"),
        ("frame_start", "frame_end")
    ]
    for s_key, e_key in candidates:
        s, e = row.get(s_key), row.get(e_key)
        if pd.notna(s) and pd.notna(e):
            try:
                return int(float(s)), int(float(e))
            except Exception:
                pass
    # try JSON in 'value'
    if "value" in row and pd.notna(row["value"]):
        v = parse_maybe_json(row["value"]) or {}
        s, e = v.get("start") or v.get("start_time"), v.get("end") or v.get("end_time")
        if s is not None and e is not None:
            try:
                return int(float(s)), int(float(e))
            except Exception:
                pass
    return None, None

def get_label(row):
    # try dotted 'value.labels' then common variants
    if "value.labels" in row and pd.notna(row["value.labels"]):
        v = parse_maybe_json(row["value.labels"])
        if isinstance(v, list) and v: return str(v[0]).strip()
        if isinstance(v, str) and v:  return v.strip()
    for key in ("labels","label","timelinelabels","timelineLabels"):
        if key in row and pd.notna(row[key]):
            v = row[key]
            if isinstance(v, str) and v.strip().startswith("["):
                v = parse_maybe_json(v)
            if isinstance(v, list) and v:
                return str(v[0]).strip()
            if isinstance(v, str) and v.strip():
                return v.strip()
    # or labels embedded in 'value' JSON
    if "value" in row and pd.notna(row["value"]):
        v = parse_maybe_json(row["value"]) or {}
        lab = pick_first_nonempty(v.get("labels"), v.get("choices"))
        if isinstance(lab, list) and lab:
            return str(lab[0]).strip()
        if isinstance(lab, str) and lab.strip():
            return lab.strip()
    return None

# --------- main conversion ---------
def convert(src_csv, out_csv):
    df = pd.read_csv(src_csv)
    # ensure all potentially dotted columns exist in .get lookups
    df.columns = [str(c) for c in df.columns]

    video_col = find_video_col(df)
    if not video_col:
        raise SystemExit("Could not find a video column (one containing .mp4).")

    buckets = {}   # video -> list of items
    metas   = {}   # video -> meta fields (annotation_id..updated_at)

    for _, row in df.iterrows():
        row = row.to_dict()

        # find video path and a friendly filename
        raw_video = row.get(video_col)
        mp4_name  = extract_mp4_basename(raw_video) or f"{raw_video}"
        # Keep original video path in 'video' (LS expects URL), but normalize if needed:
        video_value = raw_video if isinstance(raw_video, str) else str(raw_video)

        s, e = get_start_end(row)
        lab  = get_label(row)

        # initialize per-video containers
        if mp4_name not in buckets:
            buckets[mp4_name] = []
            metas[mp4_name] = {
                "annotation_id": row.get("annotation_id", ""),
                "annotator":     row.get("annotator", ""),
                "created_at":    row.get("created_at", ""),
                "id":            row.get("id", ""),
                "lead_time":     row.get("lead_time", ""),
                "updated_at":    row.get("updated_at", ""),
                "video":         video_value,   # keep source value
            }
        else:
            # update video URL if this row has a more explicit one
            if video_value and len(video_value) > len(metas[mp4_name]["video"]):
                metas[mp4_name]["video"] = video_value

        # If this row lacks annotation fields, skip adding a segment.
        if s is None or e is None or lab is None:
            continue

        item = {
            "ranges": [{"start": int(s), "end": int(e)}],
            "timelinelabels": [str(lab)]
        }
        buckets[mp4_name].append(item)

    # build output frame
    out_rows = []
    for mp4_name, items in buckets.items():
        meta = metas[mp4_name]
        row = {k: meta.get(k, "") for k in TARGET_COLS if k != "videoLabels"}
        row["videoLabels"] = json.dumps(items, ensure_ascii=False)
        out_rows.append(row)

    if not out_rows:
        raise SystemExit("No annotations were converted. Check the input column names.")

    out_df = pd.DataFrame(out_rows, columns=TARGET_COLS)
    out_df.to_csv(out_csv, index=False)
    print(f"Wrote {out_csv} with {len(out_df)} rows.")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="Amanuel_50.csv", help="Input CSV (flat)")
    ap.add_argument("--out", default="Miguel_50.csv", help="Output CSV (grouped by video)")
    args = ap.parse_args()
    convert(args.src, args.out)
