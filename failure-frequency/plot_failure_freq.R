# Turn aggregated failure frequencies into a labeled stacked bar PDF.
# install.packages(c("tidyverse", "ggtext"))   # run once if needed
library(tidyverse)
library(ggtext)
library(ggplot2)
# Figure text is set in Times New Roman to match the paper. Times New Roman
# itself ships with Windows/Office; on Linux the metric-compatible clones below
# are used instead, in order of preference.
pick_font <- function(candidates = c("Times New Roman", "Tinos",
                                     "Nimbus Roman", "Liberation Serif")) {
  installed <- tryCatch(unique(systemfonts::system_fonts()$family),
                        error = function(e) character())
  hit <- candidates[candidates %in% installed]
  if (length(hit)) hit[1] else candidates[1]
}
plot_font <- pick_font()
theme_set(theme_bw(base_size = 8, base_family = plot_font))

# Explicit font override for all plot text to keep consistent paper styling.
update_geom_defaults("text", list(family = plot_font))
update_geom_defaults("label", list(family = plot_font))

# 1. Read frequencies per failure x condition --------------------------
freq_by_cond <- readr::read_csv(
  "failure_freq_by_condition.csv",
  show_col_types = FALSE
) %>%
  # drop the Human-Human baseline condition
  dplyr::filter(condition != 1) %>%
  mutate(
    # make sure condition is a factor for consistent ordering & colors
    condition = factor(
      condition,
      levels = c(2, 3),
      labels = c("Human-ACT", "Human-Diffusion")
    ),
    # avoid NA warnings in geoms
    frequency = tidyr::replace_na(frequency, 0L)
  )

# 2. Failure definitions (for gray axis labels) ------------------------
failure_labels <- tibble(
  failure = c(
    "Passive Wait",
    "Redundant Retrieval",
    "Missed Grab",
    "Task Model Uncertainty",
    "Safety Avoidance",
    "Capability Miscalibration",
    "Slippage",
    "Safety Conflict"
  ),
  axis_label = c(
    "<b>Passive Wait</b><br><span style='color:#666666;'>Human remains idle while task-relevant work<br>is available</span>",
    "<b>Redundant Retrieval</b><br><span style='color:#666666;'>Both agents retrieve the same item</span>",
    "<b>Missed Grab</b><br><span style='color:#666666;'>Robot closes the gripper<br>without securing the bottle</span>",
    "<b>Task Model Uncertainty</b><br><span style='color:#666666;'>Human hesitates or mis-sequences actions<br>due to uncertainty about the task</span>",
    "<b>Safety Avoidance</b><br><span style='color:#666666;'>Human stops/changes motion to avoid<br>potential contact with the robot</span>",
    "<b>Capability Miscalibration</b><br><span style='color:#666666;'>Human expects the robot to perform an action<br>it cannot or will not perform</span>",
    "<b>Slippage</b><br><span style='color:#666666;'>Bottle slips or drops from the robot's grasp<br>during manipulation</span>",
    "<b>Safety Conflict</b><br><span style='color:#666666;'>Unintended physical contact between<br>human and robot</span>"
  )
)

# 3. Join, compute totals, and order failures by total count -----------
plot_df <- freq_by_cond %>%
  left_join(failure_labels, by = "failure") %>%
  group_by(failure) %>%
  mutate(total_count = sum(frequency)) %>%
  ungroup() %>%
  mutate(
    # largest at top after coord_flip
    failure = forcats::fct_reorder(failure, total_count)
  )

# For correct axis label mapping
axis_labels <- plot_df %>%
  distinct(failure, axis_label) %>%
  arrange(failure)

# One row per failure for total-count text
totals_df <- plot_df %>%
  distinct(failure, total_count)

# Only label non-zero segments to avoid warnings & clutter
segment_label_df <- plot_df %>%
  filter(frequency > 0)

# 4. Build stacked bar plot (condition colours + segment & total labels)
p <- ggplot(
  plot_df,
  aes(x = failure, y = frequency, fill = condition)
) +
  geom_col(
    width = 0.7, colour = "grey20", linewidth = 0.3,
    position = position_stack(reverse = TRUE)
  ) +
  # Condition-wise counts in each coloured segment
  geom_text(
    data = segment_label_df,
    aes(label = frequency),
    position = position_stack(vjust = 0.5, reverse = TRUE),
    colour = "black",
    fontface = "bold",
    family = plot_font,
    size = 2.6
  ) +
  # Total count at the right edge of each bar
  geom_text(
    data = totals_df,
    inherit.aes = FALSE,
    aes(x = failure, y = total_count, label = total_count),
    hjust = -0.2,
    fontface = "bold",
    family = plot_font,
    size = 2.6
  ) +
  coord_flip(clip = "off") +
  # softer, paper-friendly palette + descriptive labels
  scale_fill_manual(
    name = "Condition",
    values = c(
      "Human-ACT" = "#B3CDE3",        # Pastel1 blue
      "Human-Diffusion" = "#CCEBC5"  # Pastel1 green
    )
  ) +
  scale_y_continuous(
    breaks = seq(0, 35, by = 5),
    expand = expansion(mult = c(0, 0.04), add = c(0, 1)),  # just enough room for the total labels
    name   = "Frequency of Failures"
  ) +
  scale_x_discrete(labels = setNames(axis_labels$axis_label, axis_labels$failure)) +
  labs(x = NULL) +
  theme_bw(base_size = 8, base_family = plot_font) +
  theme(
    axis.title.x = element_text(size = 9, margin = margin(t = 4), family = plot_font),
    axis.text.x  = element_text(size = 7, colour = "grey20", family = plot_font),
    axis.text.y  = ggtext::element_markdown(size = 7, lineheight = 1.15, family = plot_font),
    axis.line.x  = element_line(colour = "grey20", linewidth = 0.3),
    axis.ticks.x = element_line(colour = "grey20", linewidth = 0.3),
    axis.ticks.y = element_blank(),
    legend.title = element_text(size = 8, face = "bold", family = plot_font),
    legend.text  = element_text(size = 7, family = plot_font),
    legend.justification = c("left", "center"),
    legend.key.size    = unit(9, "pt"),
    legend.background  = element_rect(fill = "white", colour = NA),
    legend.margin      = margin(2, 4, 2, 4),
    panel.grid.major.y = element_blank(),
    panel.grid.major.x = element_blank(),
    panel.grid.minor   = element_blank(),
    panel.border       = element_blank(),
    plot.margin        = margin(2, 12, 2, 2, unit = "pt")  # right padding for the total labels
  ) +
  # legend inside the empty area at mid-right (API changed in ggplot2 3.5)
  if (utils::packageVersion("ggplot2") >= "3.5.0") {
    theme(legend.position = "inside", legend.position.inside = c(0.62, 0.45))
  } else {
    theme(legend.position = c(0.62, 0.45))
  }

# 5. Save as vector PDF -----------------------------------------------
outfile <- "failure_frequency_stacked_by_condition.pdf"
ggsave(
  filename = outfile,
  plot     = p,
  device   = cairo_pdf,
  width    = 7,
  height   = 4,
  units    = "in",
  dpi      = 300
)
message("Wrote ", outfile, " using ", nrow(freq_by_cond), " rows of frequency data.")
