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

d <- read.csv(csv_path)
if (!all(c("window", "alpha") %in% names(d))) {
  stop("CSV must contain 'window' and 'alpha' columns")
}

d <- d %>%
  filter(window >= 1, window <= 8) %>%
  mutate(time_s = window / 30,
         xlab = sprintf("%d (%.2fs)", window, time_s))

y_min <- 0.5
y_max <- 0.87

p <- ggplot(d, aes(x = factor(window, levels = window), y = alpha, group = 1)) +
  geom_line(linewidth = 0.7, color = "black") +
  geom_point(size = 2.1, color = "black") +
  geom_hline(yintercept = 0.8, linetype = "dashed", color = "black", linewidth = 0.8) +
  annotate("text", x = d$window[1] - 0.15, y = 0.815, label = "Acceptable >= 0.80", hjust = 0, vjust = -0.2, size = 3.1,
           family = plot_font) +
  scale_x_discrete(labels = d$xlab) +
  scale_y_continuous(limits = c(y_min, y_max), breaks = seq(0.5, 0.8, by = 0.1)) +
  coord_cartesian(ylim = c(y_min, y_max), clip = "off") +
  labs(x = "Frame Difference (Time Difference)", y = "Krippendorff's Alpha") +
  theme_grey(base_size = 9, base_family = plot_font) +
  theme(
    axis.title.y = element_text(size = 7, margin = margin(r = 8)),
    axis.title.x = element_text(margin = margin(t = 8)),
    axis.text = element_text(size = 8),
    panel.grid.major.x = element_line(color = "grey80", linewidth = 0.4),
    panel.grid.minor.x = element_blank(),
    panel.grid.major.y = element_line(color = "grey80", linewidth = 0.4),
    panel.grid.minor = element_blank(),
    panel.border = element_blank(),
    axis.text.x = element_text(angle = 0, hjust = 0.5, vjust = 0.8, size = 6.5),
    plot.margin = margin(0.1, 0.05, 0.02, 0.05, unit = "cm")
  )

ggsave(png_path, p, width = 4.5, height = 1.88, dpi = 300, bg = "white",
       device = if (grepl("\\.pdf$", png_path)) cairo_pdf else NULL)
