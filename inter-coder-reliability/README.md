Inter-Coder Reliability
------------------------------------
This script builds per-frame matrices from Label Studio exports and computes nominal Krippendorff’s alpha across multiple window sizes.

### Run:
```
python build_alpha_starting_frame.py \
  --csv-dir ../raters_csvs \
  --glob "*second.csv" \
  --outdir ./out
```

Outputs `out/alpha_by_window.csv` with columns `window,alpha`.

### Plot:

`Rscript plot_alpha.R out/alpha_by_window.csv out/alpha_by_window.png`.

