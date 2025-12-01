# Plot alpha vs window with frame + time labels (30 fps)
# Usage: Rscript plot_alpha.R <alpha_by_window.csv> <out.png>

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2) stop("Usage: Rscript plot_alpha.R <alpha_by_window.csv> <out.png>")

csv_path <- args[1]
png_path <- args[2]

suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
})

d <- read.csv(csv_path)
if (!all(c("window", "alpha") %in% names(d))) {
  stop("CSV must contain 'window' and 'alpha' columns")
}

d <- d %>%
  filter(window >= 2, window <= 9) %>%
  mutate(time_s = window / 30,
         xlab = sprintf("%d (%.2fs)", window, time_s))

y_min <- if (all(is.na(d$alpha))) 0 else min(d$alpha, na.rm = TRUE)
y_max <- if (all(is.na(d$alpha))) 1 else max(d$alpha, na.rm = TRUE)
y_min <- min(y_min, 0)
y_max <- max(y_max, 1)

p <- ggplot(d, aes(x = factor(window, levels = window), y = alpha, group = 1)) +
  geom_line(linewidth = 1.1, color = "black") +
  geom_point(size = 3, color = "black") +
  geom_hline(yintercept = 0.8, linetype = "dotted", color = "black", linewidth = 0.8) +
  annotate("text", x = d$window[1], y = 0.81, label = "Perfect Agreement (0.8)", hjust = 0, vjust = -0.5, size = 4) +
  scale_x_discrete(labels = d$xlab) +
  scale_y_continuous(limits = c(y_min, y_max), breaks = scales::pretty_breaks()) +
  labs(x = "Frame Difference (Time Difference)", y = "Krippendorff's Alpha") +
  theme_bw(base_size = 16) +
  theme(
    panel.grid.major = element_line(color = "grey80", linewidth = 0.4),
    panel.grid.minor = element_blank(),
    panel.border = element_blank(),
    axis.text.x = element_text(angle = 0, vjust = 0.8),
    plot.margin = margin(10, 20, 20, 20)
  )

ggsave(png_path, p, width = 9, height = 3.2, dpi = 300, bg = "white")
