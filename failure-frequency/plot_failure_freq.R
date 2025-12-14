# Turn aggregated failure frequencies into a labeled stacked bar PDF.
# install.packages(c("tidyverse", "ggtext"))   # run once if needed
library(tidyverse)
library(ggtext)
library(ggplot2)
theme_set(theme_bw(base_size = 8, base_family = "DejaVu Sans"))

# 1. Read frequencies per failure x condition --------------------------
freq_by_cond <- readr::read_csv(
  "failure_freq_by_condition.csv",
  show_col_types = FALSE
) %>%
  mutate(
    # make sure condition is a factor for consistent ordering & colors
    condition = factor(
      condition,
      levels = c(1, 2, 3),
      labels = c("Human-Human", "Human-ACT", "Human-Diffussion")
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
  geom_col(width = 0.7, colour = "black", position = position_stack(reverse = TRUE)) +
  # Condition-wise counts in each coloured segment
  geom_text(
    data = segment_label_df,
    aes(label = frequency),
    position = position_stack(vjust = 0.5, reverse = TRUE),
    colour = "black",
    fontface = "bold",
    size = 2.6
  ) +
  # Total count at the right edge of each bar
  geom_text(
    data = totals_df,
    inherit.aes = FALSE,
    aes(x = failure, y = total_count, label = total_count),
    hjust = -0.2,
    fontface = "bold",
    size = 2.6
  ) +
  coord_flip(clip = "off") +
  # softer, paper-friendly palette + descriptive labels
  scale_fill_manual(
    name = "Condition",
    values = c(
      "Human-Human" = "#FBB4AE",      # Pastel1 pink
      "Human-ACT" = "#B3CDE3",        # Pastel1 blue
      "Human-Diffussion" = "#CCEBC5"  # Pastel1 green
    )
  ) +
  scale_y_continuous(
    expand = expansion(mult = c(0, 0.25), add = c(0, 2)),  # more room for totals/axis tick
    name   = "Frequency of Failures"
  ) +
  scale_x_discrete(labels = setNames(axis_labels$axis_label, axis_labels$failure)) +
  labs(x = NULL) +
  theme_bw(base_size = 8, base_family = "DejaVu Sans") +
  theme(
    text = element_text(),
    axis.title.x = element_text(size = 10),
    axis.text.x  = element_text(size = 7),
    axis.text.y  = ggtext::element_markdown(size = 7, lineheight = 1.05),
    legend.title = element_text(size = 8, face = "bold"),
    legend.text  = element_text(size = 7),
    legend.position = c(0.68, 0.5),
    legend.justification = c("left", "center"),
    panel.grid.major.y = element_blank(),
    panel.grid.major.x = element_blank(),
    panel.grid.minor   = element_blank(),
    panel.border       = element_blank(),
    plot.margin        = margin(0, 10, 0, 0, unit = "pt")  # extra right padding for axis ticks
  )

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
