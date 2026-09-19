# Plot only the ACT and Diffusion curves.
# Reads loss_curves.csv
#
# Usage: Rscript plot_loss_curves.R [curves.csv] [outdir]

suppressPackageStartupMessages({
  library(tidyverse)
})

args <- commandArgs(trailingOnly = TRUE)
csv_path <- if (length(args) >= 1) args[1] else "loss_curves.csv"
outdir   <- if (length(args) >= 2) args[2] else "."

pick_font <- function(candidates = c("Times New Roman", "Tinos",
                                     "Nimbus Roman", "Liberation Serif")) {
  installed <- tryCatch(unique(systemfonts::system_fonts()$family),
                        error = function(e) character())
  hit <- candidates[candidates %in% installed]
  if (length(hit)) hit[1] else candidates[1]
}
plot_font <- pick_font()

task_levels <- c("ACT", "Diffusion")
task_colours <- c("ACT"       = "#00BA38",
                  "Diffusion" = "#619CFF")
task_legend <- c("ACT"       = "ACT (L1 loss)",
                 "Diffusion" = "Diffusion (L2 loss)")

curves <- readr::read_csv(csv_path, show_col_types = FALSE) %>%
  filter(task_label %in% task_levels) %>%
  mutate(task_label = factor(task_label, levels = task_levels),
         step_k = step / 1000)

SMOOTH_WINDOW <- 9

smooth_log <- function(x, k = SMOOTH_WINDOW) {
  n <- length(x)
  if (n < k) return(x)
  lx <- log(x)
  half <- (k - 1) %/% 2
  exp(vapply(seq_len(n), function(i) {
    mean(lx[max(1, i - half):min(n, i + half)])
  }, numeric(1)))
}

curves <- curves %>%
  arrange(task_label, step) %>%
  group_by(task_label) %>%
  mutate(value_smooth = smooth_log(value)) %>%
  ungroup()

curve_theme <- function() {
  theme_grey(base_size = 7, base_family = plot_font) +
    theme(
      panel.grid.minor = element_blank(),
      axis.title.x     = element_text(size = 7, margin = margin(t = 4)),
      axis.title.y     = element_text(size = 7, margin = margin(l = 1, r = 2.75)),
      axis.text        = element_text(size = 7),
      legend.title     = element_blank(),
      legend.text      = element_text(size = 7),
      legend.justification = c("right", "center"),
      legend.key.size  = unit(9, "pt"),
      legend.background = element_blank(),
      legend.key       = element_blank(),
      legend.margin    = margin(2, 4, 2, 4),
      plot.margin      = margin(0, 0, 0, 0, unit = "pt")
    ) +
    if (utils::packageVersion("ggplot2") >= "3.5.0") {
      theme(legend.position = "inside", legend.position.inside = c(0.98, 0.5))
    } else {
      theme(legend.position = c(0.98, 0.5))
    }
}

p <- ggplot(curves, aes(x = step_k, colour = task_label)) +
  geom_line(aes(y = value), linewidth = 0.25, alpha = 0.18) +
  geom_line(aes(y = value_smooth), linewidth = 0.6) +
  scale_colour_manual(values = task_colours, labels = task_legend) +
  scale_x_continuous(
    name   = "Training Step (Thousands)",
    breaks = seq(0, 100, by = 20),
    expand = expansion(mult = c(0.02, 0.03))
  ) +
  scale_y_continuous(
    name   = "Training Loss",
    breaks = seq(0, 0.4, by = 0.1),
    labels = scales::label_number(accuracy = 0.1),
    expand = expansion(mult = c(0, 0))
  ) +
  coord_cartesian(ylim = c(0, 0.44)) +
  guides(colour = guide_legend(override.aes = list(linewidth = 1.1, alpha = 1))) +
  curve_theme()

save_pdf <- function(plot, file, width, height) {
  path <- file.path(outdir, file)
  ggsave(filename = path, plot = plot, device = cairo_pdf,
         width = width, height = height, units = "in", dpi = 300)
  message("Wrote ", path)
}

save_pdf(p, "loss_curves.pdf", width = 3.3374, height = 3.3374 * 3 / 7)
save_pdf(p, "loss_curves_wide.pdf", width = 6.6, height = 2.6)

message("\nFinal logged training loss (ACT L1, Diffusion L2):")
curves %>%
  group_by(task_label) %>%
  summarise(start = first(value), final = last(value), min = min(value),
            .groups = "drop") %>%
  as.data.frame() %>%
  print(row.names = FALSE)
