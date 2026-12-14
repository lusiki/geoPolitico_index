# Geopolitical risk in Croatian and international news
# From the repository root, run Rscript code/geopolitical_news.R
# Requires ggplot2 >= 3.5.0 and ragg. Cairo produces print PDFs with embedded fonts.
# Sources: local HGR (revised web_stories) and Caldara & Iacoviello (2022), GPR.
# The global data are from the authors' snapshot downloaded on 9 November 2026.
# https://www.matteoiacoviello.com/gpr.htm  https://doi.org/10.1257/aer.20191823
# Event context: https://www.ecb.europa.eu/press/blog/date/2026/html/ecb.blog20260529~fdd1d1e8a3.en.html
# https://www.un.org/unispal/document/october-2023-monthly-bulletin/
# https://www.whitehouse.gov/wp-content/uploads/2025/04/eo-14257.pdf
# The labels identify dates, with no causal attribution of the plotted movements.
suppressPackageStartupMessages(library(ggplot2))
library(grid)
args <- grep("^--file=",commandArgs(FALSE),value=TRUE)
root <- if(length(args)) dirname(dirname(normalizePath(sub("^--file=","",args[1])))) else getwd()
folder <- file.path(root,"figures")
dir.create(folder,showWarnings=FALSE)
d <- read.csv(file.path(root,"data","indices_monthly.csv"),stringsAsFactors=FALSE)
d$month <- as.Date(d$month)
stopifnot(nrow(d)==70L, all(d$month==seq(as.Date("2021-01-01"),as.Date("2026-10-01"),by="month")))
d$x <- seq_len(nrow(d))-1L
d$hr <- 100*d$hgr_hits/d$eligible
d$global <- d$gpr_pct
index <- function(z) 100*z/mean(z)
stopifnot(max(abs(index(d$hr)-d$hgr_common))<0.0001,
          max(abs(index(d$global)-d$gpr_common))<0.0001)
if (!requireNamespace("ragg",quietly=TRUE)) stop("Install ragg to create PNG files.")
avail <- if (requireNamespace("systemfonts",quietly=TRUE)) systemfonts::system_fonts()$family else character()
sans <- if ("Arial" %in% avail) "Arial" else "sans"
serif <- if ("Georgia" %in% avail) "Georgia" else "serif"
bg <- "#F0F5F6"; ink <- "#17222B"; graphite <- "#435560"; red <- "#DB352A"
blue <- "#006782"; band <- "#DCE6E9"; light <- "#B6C5CB"; flag <- "#E3120B"
width <- 10.4; height <- 6.70
# grid coordinates below use the full page in normalized units.
tx <- function(s,x,y,size,colour=ink,face="plain",family=sans,just="left"){
  grid.text(s,x=x,y=y,just=c(just,"centre"),gp=gpar(fontfamily=family,fontface=face,fontsize=size,col=colour))
}
rule <- function(x1,x2,y,col,lwd) grid.lines(x=c(x1,x2),y=c(y,y),gp=gpar(col=col,lwd=lwd,lineend="butt"))
build <- function(common=TRUE) {
  # Use original coverage shares so that the HGR's two bases do not enter the common-base chart.
  h <- if (common) index(d$hr) else d$hgr_index
  g <- if (common) index(d$global) else d$gpr_index
  stopifnot(all(is.finite(c(h,g))),max(c(h,g)) < 430)
  if (common) stopifnot(abs(mean(h)-100)<1e-8,abs(mean(g)-100)<1e-8)
  a <- data.frame(x=d$x,h=h,g=g)
  p <- ggplot(a,aes(x=x)) +
    annotate("rect",xmin=35.5,xmax=41.5,ymin=0,ymax=426,fill=band) +
    geom_hline(yintercept=c(200,300,400),linewidth=.34,colour=light) +
    geom_hline(yintercept=100,linewidth=.52,colour="#849AA2") +
    geom_hline(yintercept=0,linewidth=.48,colour=ink) +
    annotate("segment",x=seq(0,60,12),xend=seq(0,60,12),y=0,yend=-7,colour=ink,linewidth=.45) +
    geom_line(aes(y=g),linewidth=1.02,colour=blue,linejoin="round",lineend="round") +
    geom_line(aes(y=h),linewidth=1.05,colour=red,linejoin="round",lineend="round") +
    scale_x_continuous(breaks=seq(0,60,12),labels=2021:2026,expand=c(0,0)) +
    scale_y_continuous(position="right",breaks=seq(0,400,100),expand=c(0,0)) +
    coord_cartesian(xlim=c(0,69.65),ylim=c(0,430),expand=FALSE,clip="off") +
    theme_void(base_family=sans) +
    theme(panel.background=element_rect(fill=bg,colour=NA),
          plot.background=element_rect(fill=bg,colour=NA),
          axis.text.x=element_text(family=sans,colour=graphite,size=11,margin=margin(t=9)),
          axis.text.y.right=element_text(family=sans,colour=graphite,hjust=1,size=10.6,margin=margin(l=8)),
          plot.margin=margin(0,0,0,0))
  dot <- function(x,y,c,size=3.0) annotate("point",x=x,y=y,colour=bg,fill=c,shape=21,stroke=.75,size=size)
  label <- function(x,y,s,pt,face="plain",col=ink,align=0)
    annotate("text",x=x,y=y,label=s,colour=col,size=pt/ggplot2::.pt,
             family=sans,fontface=face,hjust=align,vjust=.5)
  hair <- function(x,y,x2,y2) annotate("segment",x=x,y=y,xend=x2,yend=y2,linewidth=.36,colour="#70848D")
  # Peak labels are derived from the observations and stay paired with series colours.
  for (i in c(14,62)){
    for (k in 1:2){
      value <- if(k==1) h[i+1] else g[i+1]
      colour <- c(red,blue)[k]
      on_left <- i==14 || (!common && k==1)
      offset <- if (i==14 && k==1) 13 else if (common && i==62 && k==1) 14 else 2
      if (!common && i==62 && k==1) offset <- -6
      p <- p + dot(i,value,colour,3.8) +
        label(i+ifelse(on_left,-1.23,1.05),value+offset,as.character(round(value)),11,"bold",colour,as.numeric(on_left))
    }
  }
  p <- p + hair(14.55,h[15],16.2,414) +
    label(16.6,414,"March 2022",10.4,"plain",graphite) +
    label(16.6,382,"War in Ukraine",12,"bold")
  peak <- max(g[63],h[63])
  iran_y <- if(common) 318 else 363
  p <- p + hair(62,peak+10,62,iran_y-15) +
    label(62,iran_y+23,"March 2026",10.4,"plain",graphite,.5) +
    label(62,iran_y,"War in Iran",12,"bold",ink,.5)
  p <- p + hair(33,max(g[34],h[34])+8,33,252) +
    label(32.9,287,"October 2023",10.4,"plain",graphite,.5) +
    label(32.9,264,"Hamas attacks Israel",11.6,"bold",ink,.5)
  tariff_y <- if(common) 226 else 262
  p <- p + hair(51,max(h[52],g[52])+10,51,tariff_y-15) +
    label(51,tariff_y+23,"April 2025",10.4,"plain",graphite,.5) +
    label(51,tariff_y,"US tariff announcement",11.6,"bold",ink,.5)
  p
}
draw <- function(common) {
  grid.newpage()
  grid.rect(gp=gpar(fill=bg,col=NA))
  left <- .051
  rule(left,.956,.961,flag,1.3)
  grid.rect(x=left,y=.961,width=.069,height=.014,just=c("left","top"),gp=gpar(col=NA,fill=flag))
  tx("Two wars, two peaks",left,.895,26,ink,"bold",serif)
  deck <- if(common) "Geopolitical risk in the news, January 2021–October 2026, period average = 100" else
     "Geopolitical risk in the news, January 2021–October 2026, original index values"
  tx(deck,left,.833,13.2)
  rule(left,left+.036,.771,red,3.5)
  tx("Croatia (HGR)",left+.046,.771,11.8,red,"bold")
  rule(.269,.305,.771,blue,3.5)
  tx("Global (GPR)",.315,.771,11.8,blue,"bold")
  grid.rect(x=.535,y=.771,width=.022,height=.026,just=c("left","centre"),gp=gpar(fill=band,col=NA))
  tx("Croatian data transition, Jan–Jun 2024",.567,.771,10.6,graphite)
  print(build(common),newpage=FALSE,vp=viewport(x=.050,y=.165,width=.906,height=.563,just=c("left","bottom")))
  rule(left,.956,.128,light,.8)
  tx("Sources",left,.094,9.3,graphite,"bold")
  tx("Croatian online news (Determ, HGR) and Caldara & Iacoviello (2022), Geopolitical Risk Index.",.112,.094,9.3,graphite)
  note1 <- if (common) "Each line shows the monthly share of qualifying news relative to its own 70-month average." else
      "HGR uses separate bases for 2021–23 and 2024–26. Global GPR uses its 1985–2019 average."
  note2 <- "HGR counts deduplicated stories and covers economic measures more broadly. GPR counts newspaper articles."
  tx(note1,left,.065,9.3,graphite)
  tx(note2,left,.037,9.3,graphite)
}
for (common in c(TRUE,FALSE)) {
  stub <- file.path(folder,if(common) "geopolitical_news" else "geopolitical_news_original")
  ragg::agg_png(paste0(stub,".png"),width=width,height=height,units="in",res=300,background=bg)
  draw(common);invisible(dev.off())
  if (capabilities("cairo")) {
    grDevices::cairo_pdf(paste0(stub,".pdf"),width=width,height=height,bg=bg,family=sans)
    draw(common);invisible(dev.off())
  }
}
