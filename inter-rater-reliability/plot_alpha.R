# Plot alpha vs window with frame + time labels (30 fps)

csv_path <- "out/alpha_by_window.csv"

suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
})

plot_font <- "Times New Roman"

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

ggplot(d, aes(x = factor(window, levels = window), y = alpha, group = 1)) +
  geom_line(linewidth = 0.7, color = "black") +
  geom_point(size = 2.1, color = "black") +
  geom_hline(yintercept = 0.8, linetype = "dotted", color = "black", linewidth = 0.8) +
  annotate("text", x = d$window[1] - 0.15, y = 0.815, label = "Acceptable Agreement (0.8)", hjust = 0, vjust = -0.2, size = 3.1,
           family = plot_font) +
  scale_x_discrete(labels = d$xlab) +
  scale_y_continuous(limits = c(y_min, y_max), breaks = seq(0.5, 0.8, by = 0.1)) +
  coord_cartesian(ylim = c(y_min, y_max), clip = "off") +
  labs(x = "Frame Difference (Time Difference)", y = "Krippendorff’s Alpha") +
  theme(
    base_size = 8, 
    base_family = plot_font,
    axis.title.y = element_text(size = 8, family = "Times"),
    axis.title.x = element_text(size = 8, family = "Times"),
    axis.text = element_text(size = 8),
    #panel.grid.major.x = element_line(color = "grey80", linewidth = 0.4),
    panel.grid.minor.x = element_blank(),
    #panel.grid.major.y = element_line(color = "grey80", linewidth = 0.4),
    panel.grid.minor = element_blank(),
    panel.border = element_blank(),
    axis.text.x = element_text(hjust = 0.5, size = 8, family = "Times"),
    axis.text.y = element_text(hjust = 0.5, size = 8, family = "Times"),
    plot.margin = margin(0, 0, 0, 0.05, unit = "cm")
  )

ggsave("alpha_by_window.pdf", width = 4.5, height = 1.4, device = cairo_pdf)
