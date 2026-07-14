batch_install <- function(pckg.list) {
  output_message <- NULL
  for (i in seq_along(pckg.list)) {
    print("***************")
    print(pckg.list[i])
    print("***************")
    if (!require(pckg.list[i],character.only = TRUE,quietly=FALSE)) {
      install.packages(pckg.list[i], dependencies = TRUE)
      if (require(pckg.list[i],character.only = TRUE,quietly=FALSE)) {
        output_message[i] <- paste(c(i, "Package", pckg.list[i], "successfully installed."),collapse= " ")
      } else {
        output_message[i] <- paste(c(i, "Installation of", pckg.list[i], "was not successful."),collapse= " ")
      }
    } else {
      output_message[i] <- paste(c(i, "Package", pckg.list[i], "already installed."),collapse= " ")
    }
  }
  cat(paste(output_message,collapse = "\n"))
}

packages <- c(
    "ape",
    "ggplot2",
    "ggtree",
    "ggtreeExtra",
    "ggtext"
)
batch_install(packages)
