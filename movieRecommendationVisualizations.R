library(ggplot2)
library(tidyr)
library(dplyr)
library(readr)
library(knitr)
library(kableExtra)
library(tidyverse)

data <- read.csv("/Users/owendewing/Desktop/Math 460 Final Project/transition_matrix.csv", row.names = 1)
colnames(data) <- gsub("\\.", "'", colnames(data))
rownames(data) <- gsub("\\.", "'", rownames(data))
rounded_matrix <- round(data, 3)
print(rounded_matrix)

genres_ordered <- sort(intersect(rownames(rounded_matrix), colnames(rounded_matrix)))

rounded_matrix <- rounded_matrix[genres_ordered, genres_ordered]

df <- rownames_to_column(as.data.frame(rounded_matrix), var = "Genre")
df$Genre <- cell_spec(df$Genre, bold = TRUE)

kable(df, escape = FALSE, format = "html", col.names = c("Genre", colnames(rounded_matrix))) %>%
  kable_styling(
    bootstrap_options = c("striped", "hover", "condensed", "responsive"),
    full_width = FALSE
  )

# Create heat map
data_long <- rounded_matrix %>%
  as.data.frame() %>%
  rownames_to_column(var = "To_Genre") %>%
  pivot_longer(-To_Genre, names_to = "From_Genre", values_to = "Probability")

# Plot heat map
ggplot(data_long, aes(x = From_Genre, y = To_Genre, fill = Probability)) +
  geom_tile(color = "white") +
  scale_fill_gradient(low = "white", high = "steelblue", name = "Probability") +
  theme_minimal(base_size = 14) +
  labs(
    title = "Movie Genre Transition Heatmap",
    x = "Current Genre",
    y = "Next Genre"
  ) +
  theme(
    axis.text.x = element_text(angle = 45, hjust = 1),
    panel.grid = element_blank()
  )
