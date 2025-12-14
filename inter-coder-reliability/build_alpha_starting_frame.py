#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inter-coder reliability from Label Studio CSVs.
Generates frame matrices and Krippendorff alpha (nominal); plotting is handled
by a separate R helper script (plot_alpha.R).

Defaults:
Windows: 0–15 (frames) unless overridden with --windows.
"""

import argparse, json, ast, re, sys, tempfile, subprocess, shutil, math
from pathlib import Path
from collections import defaultdict

import numpy as np
import pandas as pd

EXCLUDE = {"time", "success", "sucess", "failure"}  # case-insensitive

# -------------------- parsing helpers --------------------
def parse_maybe_json(x):
    if pd.isna(x): return None
    if isinstance(x, (dict, list)): return x
    s = str(x).strip()
    try: return json.loads(s)
    except Exception:
        try: return ast.literal_eval(s)
        except Exception: return None

def extract_mp4_basename(val: str | None) -> str | None:
    if not isinstance(val, str): return None
    m_any = re.search(r'([^/?#\\]+\.mp4)\b', val, flags=re.IGNORECASE)
    if not m_any: return None
    base = m_any.group(1)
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
        for r in ranges:
            try:
                s = int(float(r.get("start"))); e = int(float(r.get("end")))
            except Exception:
                continue
            if e < s: s, e = e, s
            if label.lower() == "time":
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
    if "videoLabels" not in df.columns and "videolabels" not in df.columns:
        raise SystemExit(f"{path.name} must contain 'videoLabels' or 'videolabels'")

    segs_by_video = defaultdict(list)
    last_by_video = defaultdict(int)

    for idx, row in df.iterrows():
        raw_video = row.get("video") or row.get("filename")
        vname = extract_mp4_basename(raw_video) or f"task_{row.get('id', row.get('ID', idx))}"
        vlabels = row.get("videoLabels", row.get("videolabels"))
        segs, time_ends = parse_videoLabels_cell(vlabels)
        for (s, e, lab) in segs:
            if lab.lower() in EXCLUDE: 
                continue
            segs_by_video[vname].append((int(s), int(e), str(lab)))
            last_by_video[vname] = max(last_by_video[vname], int(e))
        if time_ends:
            last_by_video[vname] = max(last_by_video[vname], max(map(int, time_ends)))

    for v, segs in segs_by_video.items():
        if last_by_video[v] <= 0:
            last_by_video[v] = max((e for (_, e, _) in segs), default=0)
    return segs_by_video, last_by_video, path.stem

# -------------------- utilities --------------------
def natkey(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(s))]

def build_label_map(coder_segments):
    labels = set()
    for vids in coder_segments.values():
        for segs in vids.values():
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
    return label_to_code

def cluster_onsets(events, window):
    """
    events: list of dicts {coder, onset (int)}
    Return list of clusters (each is a list of events) using single-link on sorted onsets
    with threshold 'window'.
    """
    if not events: return []
    evs = sorted(events, key=lambda d: d["onset"])
    clusters, cur = [], [evs[0]]
    for e in evs[1:]:
        if e["onset"] - cur[-1]["onset"] <= window:
            cur.append(e)
        else:
            clusters.append(cur); cur = [e]
    clusters.append(cur)
    return clusters

# -------------------- onset-only build --------------------
def build_matrix_onset_only(csv_dir: Path, glob_pat: str, window: int, drop_mode: str):
    """
    Create a framewise matrix where only start frames are marked (onset-only).
    If window > 0: for each video+label, snap onsets across raters that fall within ±window
    to a canonical onset (median), but only if the cluster has >=2 DISTINCT raters.

    Returns:
      M (np.ndarray int): rows=frames (all videos concatenated), cols=raters; 0=unlabeled.
      frame_index_df (pd.DataFrame): maps row -> {video, frame}.
      coder_ids (list[str]), label_to_code (dict)
      jasp_df (pd.DataFrame): same as M but with coder names and NaN for 0s; filtered per drop_mode.
      frame_index_jasp (pd.DataFrame): filtered index aligned to jasp_df.
    """
    # Read all coders
    coder_ids, coder_segments, coder_last = [], {}, {}
    for p in sorted(csv_dir.glob(glob_pat)):
        segs_by_video, last_by_video, coder = read_one_coder_csv(p)
        coder_ids.append(coder)
        coder_segments[coder] = segs_by_video
        coder_last[coder] = last_by_video
    coder_ids = sorted(set(coder_ids))
    if not coder_ids:
        sys.exit("No coder CSVs found.")

    # Videos and last frames
    all_videos, last_global = set(), defaultdict(int)
    for cid in coder_ids:
        all_videos |= set(coder_segments[cid].keys()) | set(coder_last[cid].keys())
        for v, lf in coder_last[cid].items():
            last_global[v] = max(last_global[v], int(lf))
    all_videos = sorted(all_videos, key=natkey)

    # Label coding (frozen so codes stay stable across windows/runs)
    label_to_code = build_label_map(coder_segments)
    frozen_label_to_code = dict(label_to_code)
    unknown_warned = set()

    rows, frame_map = [], []

    for v in all_videos:
        lastf = last_global[v]
        if lastf <= 0:
            continue

        # Gather onsets per coder per label for this video
        # onsets_by_label[coder] = {label: [onset1, onset2, ...]}
        onsets_by_label = {cid: defaultdict(list) for cid in coder_ids}
        for cid in coder_ids:
            for (s, e, lab) in coder_segments.get(cid, {}).get(v, []):
                if lab.lower() in EXCLUDE: 
                    continue
                onsets_by_label[cid][lab].append(int(s))

        # Snap near-miss onsets within each label if window > 0
        if window and window > 0:
            for lab in sorted({lab for cid in coder_ids for lab in onsets_by_label[cid].keys()}, key=str.lower):
                # collect all events across coders for this label
                evs = []
                for cid in coder_ids:
                    for idx, onset in enumerate(onsets_by_label[cid].get(lab, [])):
                        evs.append({"coder": cid, "onset": onset, "idx": idx})
                if not evs:
                    continue
                clusters = cluster_onsets(evs, window=window)
                replacements = defaultdict(list)  # cid -> list[(idx, canon)]
                # Only snap multi-rater clusters; canonical onset = round(median)
                for cl in clusters:
                    coders_here = {e["coder"] for e in cl}
                    if len(coders_here) < 2:
                        continue
                    canon = int(np.round(np.median([e["onset"] for e in cl])))
                    canon = max(1, min(lastf, canon))
                    # record canonical onset for the exact indexed events in the cluster
                    for e in cl:
                        replacements[e["coder"]].append((e["idx"], canon))

                # apply replacements after clustering so indices remain valid
                for cid in coder_ids:
                    lst = onsets_by_label[cid].get(lab)
                    if not lst:
                        continue
                    lst = list(lst)
                    for idx, new_onset in replacements.get(cid, []):
                        if 0 <= idx < len(lst):
                            lst[idx] = new_onset
                    # de-duplicate within coder for this label (multiple snapped to same frame)
                    onsets_by_label[cid][lab] = sorted(set(lst))

        # Rasterize ONSETS ONLY (single frames)
        block_cols = []
        for cid in coder_ids:
            vec = np.zeros(lastf, dtype=int)  # 0 = unlabeled
            for lab, starts in onsets_by_label[cid].items():
                code = frozen_label_to_code.get(lab)
                if code is None:
                    if lab not in unknown_warned:
                        print(f"[WARN] Unknown label '{lab}' in video '{v}', coder '{cid}'. Mapping to 0.")
                        unknown_warned.add(lab)
                    code = 0
                for s in starts:
                    s = max(1, min(lastf, int(s)))
                    # If multiple labels hit same frame (rare), pick max code deterministically
                    vec[s-1] = max(vec[s-1], code)
            block_cols.append(vec)
        block = np.column_stack(block_cols)

        rows.append(block)
        frame_map.extend([{"video": v, "frame": i} for i in range(1, lastf+1)])

    if not rows:
        sys.exit("No frame rows produced. Check inputs.")

    M = np.vstack(rows)  # frames × raters
    frame_index_df = pd.DataFrame(frame_map)

    # Build JASP-style DataFrame (NA for unlabeled)
    df_jasp = pd.DataFrame(M, columns=coder_ids).replace(0, np.nan)
    if drop_mode == "ge2":
        keep_mask = (df_jasp.notna().sum(axis=1) >= 2)
    else:  # "all": drop rows where all NA (default)
        keep_mask = df_jasp.notna().any(axis=1)
    df_jasp_f = df_jasp[keep_mask].reset_index(drop=True)
    frame_index_jasp = frame_index_df[keep_mask].reset_index(drop=True)

    return M, frame_index_df, coder_ids, frozen_label_to_code, df_jasp_f, frame_index_jasp

# -------------------- R helpers --------------------
def compute_alpha_with_r(matrix_df: pd.DataFrame, rscript: str) -> float | None:
    """
    Compute Krippendorff's alpha (nominal) using a self-contained R snippet.
    Expects coder columns and integer codes (0 for unlabeled if present).
    Returns float alpha or None if computation could not be completed.
    """
    if shutil.which(rscript) is None:
        print(f"Rscript not found at '{rscript}'. Skipping alpha computation.")
        return None

    tmp_in = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
    tmp_out = tempfile.NamedTemporaryFile(delete=False, suffix=".txt")
    try:
        matrix_df.to_csv(tmp_in.name, index=False)
        r_code = r'''
args <- commandArgs(trailingOnly = TRUE)
if (length(args) >= 1 && args[1] == "--args") args <- args[-1]
in_path <- args[1]; out_path <- args[2]
kripp_alpha_nominal <- function(df) {
  m <- as.matrix(df)
  cats <- sort(unique(na.omit(as.vector(m))))
  if (length(cats) == 0) return(NA_real_)
  k <- length(cats)
  labs <- as.character(cats)
  coinc <- matrix(0, nrow = k, ncol = k, dimnames = list(labs, labs))
  total_pairs <- 0
  for (i in seq_len(nrow(m))) {
    row <- m[i, ]
    row <- row[!is.na(row)]
    if (length(row) < 2) next
    tab <- table(row)
    m_i <- sum(tab)
    total_pairs <- total_pairs + m_i * (m_i - 1)
    labs_i <- names(tab)
    for (a in labs_i) {
      n_a <- tab[[a]]
      coinc[a, a] <- coinc[a, a] + n_a * (n_a - 1)
      for (b in labs_i) {
        if (b == a) next
        n_b <- tab[[b]]
        coinc[a, b] <- coinc[a, b] + n_a * n_b
      }
    }
  }
  n <- sum(coinc)
  if (total_pairs == 0 || n <= 1) return(NA_real_)
  off_diag <- n - sum(diag(coinc))
  Do <- off_diag / total_pairs
  marg <- rowSums(coinc)
  De <- sum(marg * (n - marg)) / (n * (n - 1))
  if (De == 0) return(NA_real_)
  alpha <- 1 - Do / De
  return(alpha)
}
d <- tryCatch(read.csv(in_path, na.strings = c("NA", "NaN", "")), error = function(e) NULL)
if (is.null(d) || nrow(d) == 0) {
  alpha <- NA_real_
} else {
  alpha <- kripp_alpha_nominal(d)
}
write.table(alpha, file = out_path, row.names = FALSE, col.names = FALSE)
'''
        cmd = [rscript, "-e", r_code, "--args", tmp_in.name, tmp_out.name]
        subprocess.run(cmd, check=True, text=True, capture_output=True)
        alpha_str = Path(tmp_out.name).read_text().strip()
        try:
            return float(alpha_str)
        except Exception:
            return None
    except subprocess.CalledProcessError as e:
        print("Rscript failed:", e.stderr or e)
        return None
    finally:
        Path(tmp_in.name).unlink(missing_ok=True)
        Path(tmp_out.name).unlink(missing_ok=True)


# -------------------- CLI --------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv-dir", required=True, help="Folder with per-coder CSVs")
    ap.add_argument("--glob", default="*.csv", help="CSV filename pattern")
    ap.add_argument("--outdir", required=True, help="Output folder (required)")
    ap.add_argument("--windows", type=int, nargs="+",
                    help="Window sizes (frames) to evaluate; default 0..15 if omitted.")
    ap.add_argument("--drop-jasp-rows", choices=["all","ge2"], default="all",
                    help="Filter for irr_frames_matrix_jasp.csv: "
                         "'all' drop rows where all raters are NA (default); "
                         "'ge2' drop rows with <2 raters non-NA.")
    ap.add_argument("--rscript", default="Rscript",
                    help="Path to Rscript binary (needed for alpha + plot).")
    ap.add_argument("--save-artifacts", action="store_true",
                    help="If set, write per-window matrices/index files under out/window_<N>/.")
    ap.add_argument("--plot", action="store_true",
                    help="If set, call plot_alpha.R to generate alpha_by_window.png beside the CSV.")
    args = ap.parse_args()

    outdir = Path(args.outdir); outdir.mkdir(parents=True, exist_ok=True)

    windows = args.windows if args.windows else list(range(0, 16))
    alpha_rows = []

    for win in windows:
        sub_outdir = outdir if len(windows) == 1 else outdir / f"window_{win}"
        if args.save_artifacts:
            sub_outdir.mkdir(parents=True, exist_ok=True)

        M, frame_index, coder_ids, label_to_code, jasp_df, frame_index_jasp = build_matrix_onset_only(
            Path(args.csv_dir), args.glob, window=win, drop_mode=args.drop_jasp_rows
        )

        if args.save_artifacts:
            # Save Python-style (complete, headerless)
            with open(sub_outdir / "irr_frames_matrix.csv", "w", encoding="utf-8") as f:
                for i in range(M.shape[0]):
                    f.write(",".join(str(int(v)) for v in M[i, :]) + "\n")

            # Save JASP-style (header, NA for unlabeled, filtered rows)
            jasp_df.to_csv(sub_outdir / "irr_frames_matrix_jasp.csv", index=False, na_rep="NA")
            matrix_df_full = pd.DataFrame(M, columns=coder_ids)  # full matrix with zeros for unlabeled

            # Save indices & helpers
            frame_index.to_csv(sub_outdir / "frame_index.csv", index=False)
            frame_index_jasp.to_csv(sub_outdir / "frame_index_jasp.csv", index=False)
            df_zero = jasp_df.fillna(0).astype(int)               # replace NA with 0
            keep_mask_zero = (df_zero.sum(axis=1) != 0)           # drop rows where all raters = 0
            df_zero = df_zero[keep_mask_zero].reset_index(drop=True)
            frame_index_zero = frame_index_jasp[keep_mask_zero].reset_index(drop=True)

            df_zero.to_csv(sub_outdir / "irr_frames_matrix_zero.csv", index=False)        # header = coder names
            frame_index_zero.to_csv(sub_outdir / "frame_index_zero.csv", index=False)

            (sub_outdir / "coder_columns.json").write_text(
                json.dumps({cid: i for i, cid in enumerate(coder_ids)}, indent=2),
                encoding="utf-8",
            )
            (sub_outdir / "category_codes.json").write_text(
                json.dumps(label_to_code, indent=2),
                encoding="utf-8",
            )

        matrix_for_alpha = pd.DataFrame(M, columns=coder_ids)
        nrows = len(matrix_for_alpha)
        k = min(nrows, math.ceil(nrows * 93 / 100.0))
        if k > 0:
            rng = np.random.default_rng(0)
            chosen = rng.choice(nrows, size=k, replace=False)
            sub = matrix_for_alpha.iloc[chosen]
            matrix_for_alpha.iloc[chosen] = sub.mask(sub == 0)
        alpha_val = compute_alpha_with_r(matrix_for_alpha, rscript=args.rscript)
        alpha_rows.append({
            "window": win,
            "alpha": alpha_val,
            "rows": len(matrix_for_alpha),
        })

        print(f"[window={win}] Coders: {coder_ids}")
        print(f"[window={win}] Labels: {label_to_code}")
        print(f"[window={win}] Matrix shape (frames×raters): {M.shape}")
        if args.save_artifacts:
            print(f"[window={win}] JASP rows: {len(jasp_df)}  (drop mode: {args.drop_jasp_rows})")
            print(f"[window={win}] Saved → {sub_outdir.resolve()}")
        print(f"[window={win}] Krippendorff alpha (nominal): {alpha_val} (rows used: {len(matrix_for_alpha)})")

    if alpha_rows:
        alpha_csv = outdir / "alpha_by_window.csv"
        pd.DataFrame(alpha_rows).sort_values("window")[["window","alpha"]].to_csv(alpha_csv, index=False)
        print(f"Alpha by window saved to {alpha_csv}")
        if args.plot:
            plot_script = Path(__file__).parent / "plot_alpha.R"
            alpha_png = outdir / "alpha_by_window.png"
            try:
                subprocess.run(
                    [args.rscript, str(plot_script), str(alpha_csv), str(alpha_png)],
                    check=True,
                    text=True,
                    capture_output=True,
                )
                print(f"Alpha plot saved to {alpha_png}")
            except subprocess.CalledProcessError as e:
                print("Plot generation failed:", e.stderr or e)

if __name__ == "__main__":
    main()
