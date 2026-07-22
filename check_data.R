library(dplyr)
library(ggplot2)
library(tidyr)
library(jsonlite)
library(purrr)
library(plyr)

df <- fromJSON("sample.json", flatten=TRUE)
df2 <- fromJSON(df)

str(df2$data)           # View the structure of the JSON
names(df2)         # See the top-level keys
head(df2$columns)  # Inspect 'columns'
head(df2$index)    # Inspect 'index'

df3 <- as.data.frame(matrix(unlist(df2$data), ncol = length(df2$columns), byrow = TRUE))

df2 <- fromJSON(df, flatten=TRUE)
head(df2)
print(df2)

df <- as.data.frame(flat)

columns <- df2$columns
index <- df2$index
data <- df2$data

flat <- flatten(data)

df <- as.data.frame(data)
names(df) <- columns 

df <- read.csv("df.csv", header = TRUE, sep = "\t") 
table(df$event)
split_dfs <- split(df, df$event)

df_visibility <- df3[["usm-post-visibility"]]
df_ordering <- split_dfs[["usm-all-posts-meta"]]
df_engagement <- split_dfs[["usm-engagment-post-engagement"]]

df_ordering$properties <- gsub("'", "\"", df_ordering$properties)
df_ordering$properties <- gsub("\\bTrue\\b", "true", df_ordering$properties)
df_ordering$properties <- gsub("\\bFalse\\b", "false", df_ordering$properties)
df_ordering$properties <- gsub("\\bNone\\b", "null", df_ordering$properties)

escape_internal_quotes <- function(text) {
  text <- gsub('"(.*?)"', function(x) {
    sub('"', '\\"', x)  # Escape only the internal quotes within values
  }, text, perl = TRUE)
  return(text)
}

df_ordering$properties <- escape_internal_quotes(df_ordering$properties)

data <- fromJSON(df_ordering$properties, flatten = TRUE)

ordering <- read.csv("df_ordering.csv", header = TRUE, sep = "\t") 

#visibility <- read.csv("df_visibility.csv", header = TRUE, sep = "\t") 

#engagement <- read.csv("df_engagement.csv", header = TRUE, sep = "\t") 

ordering_general <- ordering %>% select(sortedIds, unsortedIds, session_id, sortMethod)

ordering_random <- ordering %>% select(unsortedIds, session_id, sortMethod)

visibility_times <- visibility  %>% select(post_id, in_view, time, session_id)

visibility_times <- visibility_times[visibility_times$in_view == 'True',]

ordering_general <- ordering_general[ordering_general$session_id != '0gn42wzqca7i',]
ordering_general <- ordering_general[ordering_general$session_id != 'sessionXXX',]
#session <- '65e8d7d39698c847536c4b3b'

for (session in ordering_general$session_id) {
  order <- ordering_general[ordering_general$session_id == session,]$sortedIds
  orderlist <- strsplit(gsub("\\[|\\]", "", order), ", ")[[1]]
  orderlist <- gsub("'", "", orderlist)
  orderdf <- data.frame(Value = orderlist)
  orderdf$Position <- seq_along(orderdf$Value)
  visibility_list <- visibility_times[visibility_times$session_id == session,]$post_id
  positions <- match(visibility_list, orderdf$Value)
  times <- visibility_times[visibility_times$session_id == session,]$time
    
  start_time <- 0 
  # Calculate pairwise differences
  new_times <- vector("list", length(times))
  for (i in 1:(length(times))) {
    if (times[i] > start_time) {
      new_time <- times[i] - start_time
      start_time <- times[i]
      new_times[i] <- new_time
    } else {
      new_times[i] <- new_time
    }
  }
  
  data <- data.frame(x = positions, y = unlist(new_times)/1000)
  
  # Create a data frame with all positions 1-50
  all_positions <- data.frame(x = 1:50)
  
  # Aggregate the y values for each unique x value
  aggregated_data <- aggregate(y ~ x, data = data, FUN = sum)
  
  # Merge the aggregated data with all positions to ensure all positions are included
  merged_data <- merge(all_positions, aggregated_data, by = "x", all = TRUE)
  
  # Replace NA values with 0
  merged_data$y[is.na(merged_data$y)] <- 0
  
  # Plot
  p <- ggplot(merged_data, aes(x = x, y = y)) +
    geom_line() +
    geom_point() +
    labs(x = "Position", y = "Time spent (seconds)", title = "Time spent on different positions") +
    theme_minimal()
  
  print(p)  

}

################################################################################

sdata1 <- read.csv("testdata.csv", header = TRUE, sep = "\t") 

sdata <- read.csv("data_flat.csv", header = TRUE, sep = "\t") 


sorted <- read.csv("sorted.csv", header = TRUE, sep = "\t") 
unsorted <- read.csv("unsorted.csv", header = TRUE, sep = "\t") 

sdata$properties <- NULL
sdata$properties_unsortedIds <- NULL
sdata$properties_sortedIds <- NULL

sdata$properties_unsortedIds_properties <- NULL
sdata$properties_sortedIds_properties <- NULL


sorted_list <- unique(sorted$properties_sortedIds)
unsorted_list <- unique(unsorted$properties_unsortedIds)


properties <- sdata$properties

sdata$timestamp <- format(as.POSIXct(sdata$timestamp),format='%Y%m%d %H:%M:%S')

posts_ordering <- sdata[sdata$event == "usm-post-ordering",]


unique(sdata$person_id)

counts <- sdata %>% 
  group_by(person_id, event, timestamp) %>%
  summarise(Count = n())

table(counts$event)

counts_posts_meta <- counts[counts$event == "usm-all-posts-meta",]

ggplot(counts_posts_meta, aes(x = timestamp, y = Count, color = person_id)) +
  geom_point() +
  labs(
    title = "Time Series Plot with Different IDs",
    x = "Timestamp",
    y = "Value",
    color = "ID"
  ) +
  theme_minimal()


counts_posts_visibility <- counts[counts$event == "usm-post-visibility",]

ggplot(counts_posts_visibility, aes(x = timestamp, y = Count, color = person_id)) +
  geom_line(aes(group = person_id)) +
  theme_minimal()

counts_posts_ordering <- counts[counts$event == "usm-post-ordering",]

ggplot(counts_posts_ordering, aes(x = timestamp, y = Count, color = person_id)) +
  geom_line(aes(group = person_id)) +
  theme_minimal()

