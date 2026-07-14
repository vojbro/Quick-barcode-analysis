library(ape)
library(ggtree)
library(ggtreeExtra)
library(ggtext)
library(ggplot2)
treefile <- commandArgs(trailingOnly = TRUE)[1]
output_path <- commandArgs(trailingOnly = TRUE)[2]
outgroup_name <- commandArgs(trailingOnly = TRUE)[3]
tree <- read.tree(treefile)
tree <- root(tree,outgroup_name, resolve.root = TRUE)
tips <- ggtree(tree) 
tips <- tips$data[tips$data$isTip & !grepl("Simocephalus",tips$data$label),]
tips_end <- max(tips$x)
tree_plot <- ggtree(tree,layout="rectangular") +
  theme_tree() + 
  geom_tiplab(aes(x=tips_end + 0.02)) + 
  geom_segment(data = tips,
               aes(
                 x = x+0.01,
                 xend = tips_end + 0.02,
                 y = y,
                 yend = y
               ),
               linetype = "dotted",
               color = "grey"
  ) +
  xlim(0,tips_end+0.35) +
  geom_text2(aes(label=label, subset = !isTip & label != "Root"), hjust = 1.2, vjust = -0.5, size = 3)
ggsave(output_path,tree_plot,width=210, height=297,units="mm",scale=2, device = cairo_pdf)  
