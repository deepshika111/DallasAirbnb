library(readr)
library(dplyr)
library(ggplot2)
library(jsonlite)

script_path <- normalizePath(sub("^--file=", "", commandArgs(trailingOnly = FALSE)[grep("^--file=", commandArgs(trailingOnly = FALSE))][1]))
root_dir <- dirname(dirname(script_path))
data_path <- file.path(root_dir, "data", "zillow_public", "clean", "dallas_market_monthly.csv")
output_dir <- file.path(root_dir, "r_analysis", "output")
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

df <- read_csv(data_path, show_col_types = FALSE) %>%
  mutate(
    date = as.Date(date),
    month_index = row_number()
  )

model_frame <- df %>%
  select(zori, zhvi, inventory, sales_count_now, month_index) %>%
  na.omit()

rent_model <- lm(zori ~ zhvi + inventory + sales_count_now, data = model_frame)
trend_model <- lm(zori ~ month_index, data = model_frame)
correlation_result <- cor.test(model_frame$zori, model_frame$zhvi)

coefficients <- as.data.frame(summary(rent_model)$coefficients)
coefficients <- data.frame(term = rownames(coefficients), coefficients, row.names = NULL)

write_csv(coefficients, file.path(output_dir, "rent_model_coefficients.csv"))

summary_json <- list(
  observations = nrow(model_frame),
  latest_month = as.character(max(df$date, na.rm = TRUE)),
  rent_model_r_squared = unname(summary(rent_model)$r.squared),
  trend_model_r_squared = unname(summary(trend_model)$r.squared),
  zori_zhvi_correlation = unname(correlation_result$estimate),
  zori_zhvi_p_value = unname(correlation_result$p.value)
)

write(
  toJSON(summary_json, auto_unbox = TRUE, pretty = TRUE),
  file.path(output_dir, "statistical_summary.json")
)

plot_source <- df %>%
  filter(!is.na(zori), !is.na(zhvi)) %>%
  mutate(
    zori_indexed = zori / first(zori) * 100,
    zhvi_indexed = zhvi / first(zhvi) * 100
  ) %>%
  select(date, zori_indexed, zhvi_indexed)

plot_frame <- rbind(
  data.frame(date = plot_source$date, series = "zori_indexed", indexed_value = plot_source$zori_indexed),
  data.frame(date = plot_source$date, series = "zhvi_indexed", indexed_value = plot_source$zhvi_indexed)
)

ggplot(plot_frame, aes(x = date, y = indexed_value, color = series)) +
  geom_line(linewidth = 1) +
  labs(
    title = "Dallas Zillow Rent vs Home Value Growth",
    x = "Date",
    y = "Indexed Value (Base = 100)",
    color = "Series"
  ) +
  theme_minimal()

ggsave(
  filename = file.path(output_dir, "rent_vs_value_growth.png"),
  width = 10,
  height = 6,
  dpi = 200
)
