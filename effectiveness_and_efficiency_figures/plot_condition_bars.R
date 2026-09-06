# Draw the descriptives figures (Fig. 3 success rate, Fig. 4 completion
# time) as bar charts with 95% error bars and Bayes-factor brackets.
# install.packages("tidyverse")   # run once if needed
library(tidyverse)

# Force Times New Roman to match the paper style exactly.
# If this font is not installed on the machine, the plot will still use the
# requested name, and R/ghostscript may fall back to a default serif font.
plot_font <- "Times New Roman"

# 1. Read the condition-level summary ----------------------------------
summary_df <- readr::read_csv("condition_summary.csv", show_col_types = FALSE) %>%
  mutate(condition = factor(condition, levels = c("HH", "ACT", "Diffusion")))

# Paper palette: the failure-distribution figure (Fig. 7) colours
# Human-ACT blue and Human-Diffusion green (ColorBrewer Pastel1).
# Axis labels use the same condition names as the failure-distribution figure
# (Fig. 7): Human-ACT / Human-Diffusion.
cond_labels <- c(
  "HH"        = "Human-Human",
  "ACT"       = "Human-ACT",
  "Diffusion" = "Human-Diffusion"
)

cond_colours <- c(
  "HH"        = "#FBB4AE",  # Pastel1 red (human-human baseline)
  "ACT"       = "#B3CDE3",  # Pastel1 blue
  "Diffusion" = "#CCEBC5"   # Pastel1 green
)

# 2. Bayes factors reported in the paper (Sec. 5.1) ---------------------
# Only conclusive comparisons are annotated. The ACT vs Diffusion contrasts are
# anecdotal in both measures (success BF10 = 2.795; time BF01 = 2.150) and are
# therefore left off the figures.
# Subscripts are Unicode (BF\u2081\u2080) rather than plotmath: plotmath pulls the
# device's default sans for part of the expression, which would mix fonts.
# `tier` orders the brackets vertically: 1 is closest to the bars.
bf_df <- tribble(
  ~metric,               ~x1, ~x2, ~tier, ~label,
  "success_rate",          1,   2,     1, "BF\u2081\u2080 = 549",
  "success_rate",          1,   3,     2, "BF\u2081\u2080 = 4,629",
  "completion_time_sec",   1,   2,     1, "BF\u2081\u2080 = 353.539",
  "completion_time_sec",   1,   3,     2, "BF\u2081\u2080 = 3.187"
)

# 3. One reusable bar-chart builder ------------------------------------
bar_plot <- function(df, metric, y_label, value_fmt, y_breaks, y_min, y_max) {
  span <- y_max - y_min
  brackets <- bf_df %>%
    filter(metric == !!metric) %>%
    mutate(
      y     = max(df$ci_high) + span * (0.06 + 0.10 * (tier - 1)),
      y_lab = y + span * 0.018,
      tick  = span * 0.028
    )

  # Bracket outline: a short downward tick at each end points at the two bars
  # being compared.
  bracket_path <- brackets %>%
    mutate(id = row_number()) %>%
    group_by(id) %>%
    reframe(
      x = c(x1, x1, x2, x2),
      y = c(y - tick, y, y, y - tick)
    )

  ggplot(df, aes(x = condition, y = mean, fill = condition)) +
    geom_col(width = 0.8) +
    geom_errorbar(
      aes(ymin = ci_low, ymax = ci_high),
      width = 0.15, colour = "black", linewidth = 0.7
    ) +
    # value label beside the upper whisker, as in the template figure
    geom_text(
      aes(y = ci_high, label = sprintf(value_fmt, mean)),
      nudge_x = 0.23, hjust = 0, vjust = 0.4, size = 3.1, colour = "black",
      family = plot_font
    ) +
    # Bayes-factor brackets
    geom_path(
      data = bracket_path, inherit.aes = FALSE,
      aes(x = x, y = y, group = id),
      linewidth = 0.9, colour = "black",
      lineend = "round", linejoin = "round"
    ) +
    geom_text(
      data = brackets, inherit.aes = FALSE,
      aes(x = (x1 + x2) / 2, y = y_lab, label = label),
      vjust = 0, size = 3.0, colour = "black",
      family = plot_font
    ) +
    scale_x_discrete(labels = cond_labels) +
    scale_fill_manual(values = cond_colours, guide = "none") +
    scale_y_continuous(
      name   = y_label,
      breaks = y_breaks,
      expand = expansion(mult = c(0, 0))
    ) +
    coord_cartesian(ylim = c(y_min, y_max)) +
    labs(x = NULL) +
    theme_grey(base_size = 9, base_family = plot_font) +
    theme(
      axis.title.y = element_text(size = 9, colour = "grey20", margin = margin(r = 5)),
      axis.text.x  = element_text(margin = margin(t = 4)),
      axis.text    = element_text(size = 8, colour = "grey30"),
      panel.grid.major.x = element_blank(),
      panel.grid.minor.x = element_blank(),
      plot.margin  = margin(6, 8, 4, 4, unit = "pt")
    )
}

# 4. Success rate (Fig. 3) ---------------------------------------------
p_success <- bar_plot(
  summary_df %>% filter(metric == "success_rate"),
  metric    = "success_rate",
  y_label   = "Success Rate",
  value_fmt = "%.2f",
  y_breaks  = seq(0, 1, by = 0.2),
  y_min     = 0,
  y_max     = 1.30
)

# 5. Completion time (Fig. 4) ------------------------------------------
p_time <- bar_plot(
  summary_df %>% filter(metric == "completion_time_sec"),
  metric    = "completion_time_sec",
  y_label   = "Completion Time (s)",
  value_fmt = "%.1f",
  y_breaks  = seq(0, 30, by = 5),
  y_min     = 0,
  y_max     = 34
)

# 6. Save as vector PDFs -----------------------------------------------
save_pdf <- function(plot, file, width = 3.5, height = 3.1) {
  ggsave(
    filename = file, plot = plot, device = cairo_pdf,
    width = width, height = height, units = "in", dpi = 300
  )
  message("Wrote ", file)
}

save_pdf(p_success, "success_rate_by_condition_bar.pdf")
save_pdf(p_time,    "completion_time_by_condition_bar.pdf")

# Optional side-by-side version (skipped if patchwork is not installed)
if (requireNamespace("patchwork", quietly = TRUE)) {
  combined <- patchwork::wrap_plots(p_success, p_time, nrow = 1) +
    patchwork::plot_annotation(tag_levels = "a")
  save_pdf(combined, "success_and_time_by_condition_bar.pdf", width = 6.8, height = 3.1)
}
