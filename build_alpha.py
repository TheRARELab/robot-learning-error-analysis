#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""

python build_alpha.py  --csv-dir ./labeler_csvs  --glob "*.csv"  --outdir ./out

Per-frame items×raters matrix from per-labeler Label Studio CSVs.

CSV schema (per your sample):
- Columns: 'video' (path/URL to mp4), 'videoLabels' (JSON list)
- Each list item:  {"ranges":[{"start":<frame>,"end":<frame>}], "timelinelabels":["<Label>"]}

Rules:
- start/end are FRAME NUMBERS (inclusive).
- Use 'Time' item to set the last frame for the video.
- Exclude from coding: 'Time', 'success' (and 'sucess'), 'failure'  (case-insensitive).
- Unlabeled frame -> 0; 'Timing Delay' -> 1; other labels -> 2,3,4,...

Outputs (in --outdir):
  - irr_frames_matrix.csv   # headerless, items×raters
  - frame_index.csv         # row -> (video, frame)
  - category_codes.json     # {"none":0,"Timing Delay":1,"<Other>":2,...}
  - coder_columns.json      # {"<coder>": column_index, ...}
  - alpha_summary.txt       # adds α (nominal) if 'krippendorff' is installed
"""

import argparse, json, ast, re, sys
from pathlib import Path
from collections import defaultdict

import numpy as np
import pandas as pd

# Optional α
try:
    import krippendorff
    HAVE_KA = True
except Exception:
    HAVE_KA = False

# labels to exclude (case-insensitive; includes "sucess" typo)
EXCLUDE = {"time", "success", "sucess", "failure"}

def natkey(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]

def parse_maybe_json(x):
    if pd.isna(x): return None
    if isinstance(x, (dict, list)): return x
    s = str(x).strip()
    # first try real JSON
    try:
        return json.loads(s)
    except Exception:
        # many LS CSVs use Python-esque strings; try literal_eval
        try:
            return ast.literal_eval(s)
        except Exception:
            return None

def extract_mp4_basename(val: str | None) -> str | None:
    if not isinstance(val, str): return None
    # capture "...-0121.mp4" or ".../0121.mp4"
    m_any = re.search(r'([^/?#\\]+\.mp4)\b', val, flags=re.IGNORECASE)
    if not m_any: return None
    base = m_any.group(1)
    # prefer the numeric id (e.g., 0121.mp4) if present
    m_digits = re.search(r'(\d+\.mp4)\b', base)
    return m_digits.group(1) if m_digits else base

def parse_videoLabels_cell(cell):
    """Return list of (start, end, label) and list of 'Time' ends from a videoLabels JSON cell."""
    out = []
    time_ends = []
    obj = parse_maybe_json(cell)
    if not isinstance(obj, list):
        return out, time_ends
    for item in obj:
        if not isinstance(item, dict): 
            continue
        ranges = item.get("ranges", [])
        labels = item.get("timelinelabels", []) or item.get("timelineLabels", [])
        if not ranges or not labels:
            continue
        label = str(labels[0]).strip()
        label_norm = label.lower()
        for r in ranges:
            try:
                s = int(float(r.get("start")))
                e = int(float(r.get("end")))
            except Exception:
                continue
            if e < s: s, e = e, s
            if label_norm == "time":
                time_ends.append(e)
            else:
                out.append((s, e, label))
    return out, time_ends

def read_one_coder_csv(path: Path):
    """
    Returns:
      segs_by_video: {video: [(s,e,label), ...]}
      last_by_video: {video: last_frame}
      coder_id:      path.stem
    """
    df = pd.read_csv(path)
    cols = list(df.columns)
    if "video" not in cols or "videoLabels" not in cols:
        raise SystemExit(f"{path.name} must have 'video' and 'videoLabels' columns.")

    segs_by_video = defaultdict(list)
    last_by_video = defaultdict(int)

    for _, row in df.iterrows():
        vname = extract_mp4_basename(row.get("video")) or f"task_{row.get('id', _)}"
        segs, time_ends = parse_videoLabels_cell(row.get("videoLabels"))

        # record Time ends
        if time_ends:
            last_by_video[vname] = max(last_by_video[vname], max(time_ends))

        # add labeled ranges (filter excluded)
        for s, e, lab in segs:
            if lab.lower() in EXCLUDE:
                continue
            segs_by_video[vname].append((s, e, lab))
            last_by_video[vname] = max(last_by_video[vname], e)

    # if a video had no explicit 'Time', infer last from segments
    for v, segs in segs_by_video.items():
        if last_by_video[v] <= 0:
            last_by_video[v] = max((e for (_, e, _) in segs), default=0)

    return segs_by_video, last_by_video, path.stem

def build_matrix(csv_dir: Path, glob_pat: str):
    coder_ids = []
    coder_segments = {}
    coder_last = {}

    for p in sorted(csv_dir.glob(glob_pat)):
        segs_by_video, last_by_video, coder = read_one_coder_csv(p)
        if not segs_by_video and not last_by_video:
            print(f"[WARN] No usable annotations found in {p.name}")
        coder_ids.append(coder)
        coder_segments[coder] = segs_by_video
        coder_last[coder] = last_by_video

    coder_ids = sorted(set(coder_ids))
    if not coder_ids:
        sys.exit("No coders found.")

    # global video list + last frame
    all_videos, last_global = set(), defaultdict(int)
    for cid in coder_ids:
        for v in coder_segments[cid].keys():
            all_videos.add(v)
        for v, lf in coder_last[cid].items():
            all_videos.add(v)
            last_global[v] = max(last_global[v], int(lf))

    if not all_videos:
        sys.exit("No videos detected in the exports.")

    # label mapping: Timing Delay -> 1; others -> 2..
    labels = set()
    for cid in coder_ids:
        for v, segs in coder_segments[cid].items():
            for _, _, lab in segs:
                if lab.lower() not in EXCLUDE:
                    labels.add(lab)
    label_to_code = {"none": 0}
    next_code = 1
    if "Timing Delay" in labels:
        label_to_code["Timing Delay"] = 1
        next_code = 2
    for lab in sorted([l for l in labels if l != "Timing Delay"], key=str.lower):
        label_to_code[lab] = next_code; next_code += 1

    # build per-video blocks and concatenate
    rows, frame_map = [], []
    for v in sorted(all_videos, key=natkey):
        lastf = last_global[v]
        if lastf <= 0:
            print(f"[WARN] Video '{v}' has no last frame; skipping.")
            continue

        block_cols = []
        for cid in coder_ids:
            vec = np.zeros(lastf, dtype=int)  # 0 = none
            for (s, e, lab) in coder_segments.get(cid, {}).get(v, []):
                s = max(1, int(s)); e = min(lastf, int(e))
                if e < s: continue
                c = label_to_code.get(lab)
                if c is None:
                    label_to_code[lab] = next_code; c = next_code; next_code += 1
                vec[s-1:e] = np.maximum(vec[s-1:e], c)  # inclusive
            block_cols.append(vec)
        block = np.column_stack(block_cols)
        rows.append(block)
        frame_map.extend([{"video": v, "frame": i} for i in range(1, lastf+1)])

    if not rows:
        sys.exit("No frame rows produced. Check videoLabels content.")

    M = np.vstack(rows)
    return M, pd.DataFrame(frame_map), coder_ids, label_to_code

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv-dir", required=True)
    ap.add_argument("--glob", default="*.csv")
    ap.add_argument("--outdir", default="out")
    args = ap.parse_args()

    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)
    M, frame_index, coder_ids, label_to_code = build_matrix(Path(args.csv_dir), args.glob)

    # save matrix (headerless)
    with open(outdir / "irr_frames_matrix.csv", "w", encoding="utf-8") as f:
        for i in range(M.shape[0]):
            f.write(",".join(str(int(v)) for v in M[i, :]) + "\n")

    # other artifacts
    frame_index.to_csv(outdir / "frame_index.csv", index=False)
    (outdir / "coder_columns.json").write_text(json.dumps({cid:i for i,cid in enumerate(coder_ids)}, indent=2), encoding="utf-8")
    (outdir / "category_codes.json").write_text(json.dumps(label_to_code, indent=2), encoding="utf-8")

    # optional α
    lines = [f"Coders: {coder_ids}",
             f"Labels map: {label_to_code}",
             f"Matrix shape (items×raters): {M.shape}"]
    if HAVE_KA:
        a = krippendorff.alpha(reliability_data=M.T, level_of_measurement='nominal')
        lines.append(f"Krippendorff's α (nominal): {a:.3f}")
    (outdir / "alpha_summary.txt").write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines))
    print(f"Saved → {outdir.resolve()}")

if __name__ == "__main__":
    main()
