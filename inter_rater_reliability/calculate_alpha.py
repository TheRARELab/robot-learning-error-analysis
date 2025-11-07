import os
import numpy as np
import pandas as pd
import krippendorff

def load_matrix(path):
    return pd.read_csv(path, header=None, na_values=["NA"]).to_numpy(dtype=float)

def interpret_alpha_verbose(a: float) -> str:
    if np.isnan(a):
        return "Alpha could not be computed (not enough overlapping ratings)."
    eps = 1e-12
    if a >= 1 - eps:
        return "Alpha = 1: perfect agreement among raters."
    if a >= 0.80:
        return ("Alpha ≥ 0.80: satisfactory/strong agreement; generally acceptable "
                "for drawing triangulated conclusions.")
    if 0.67 <= a < 0.80:
        return ("Alpha in [0.67–0.79]: moderate agreement; lower bound for tentative "
                "conclusions—interpret with caution and examine sources of divergence.")
    if a < 0:
        return ("Alpha < 0: systematic disagreement (worse than chance); raters are "
                "consistently at odds or the scheme is misapplied.")
    if abs(a) <= eps:
        return "Alpha = 0: no agreement beyond chance."
    return ("Alpha < 0.67: poor agreement; typically unreliable for drawing "
            "triangulated conclusions (coding scheme or training likely needs revision).")

# ---- all frames ----
main_path = "out/irr_frames_matrix.csv"
M = load_matrix(main_path)
alpha_main = krippendorff.alpha(reliability_data=M.T, level_of_measurement="nominal")

print(f"File: {main_path}")
print(f"Items (frames): {M.shape[0]} | Raters: {M.shape[1]}")
print(f"Krippendorff's α (nominal): {alpha_main:.3f}")
print(interpret_alpha_verbose(alpha_main))

# ---- focused subset (optional) ----
focus_path = "out/irr_frames_focused.csv"
if os.path.exists(focus_path):
    Mf = load_matrix(focus_path)
    if Mf.size:
        alpha_f = krippendorff.alpha(reliability_data=Mf.T, level_of_measurement="nominal")
        print("\nFocused subset (frames near any labeled failure):")
        print(f"  Items (frames): {Mf.shape[0]}")
        print(f"  Krippendorff's α (nominal): {alpha_f:.3f}")
        print(f"  {interpret_alpha_verbose(alpha_f)}")
