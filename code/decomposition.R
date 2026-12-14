# Figure 2. Run after replicate.py. Plot components of the fitted departure,
# measured in percentage points of all eligible Croatian stories.
suppressPackageStartupMessages(library(ggplot2))
args <- grep("^--file=",commandArgs(FALSE),value=TRUE)
root <- if(length(args)) dirname(dirname(normalizePath(sub("^--file=","",args[1])))) else getwd()
x <- read.csv(file.path(root,"analysis","residuals.csv"))
stopifnot(nrow(x)==64,max(abs(x$hgr_residual_pp-x$security_residual_pp-x$economic_only_residual_pp))<1e-6)
x$k <- match(as.Date(x$month),seq(as.Date("2021-01-01"),as.Date("2026-10-01"),by="month"))-1
cols <- c("Security, including mixed stories"="#006782","Economic only"="#CE4028")
df <- rbind(data.frame(x[c("k","regime")],value=x$security_residual_pp,series=names(cols)[1]),
            data.frame(x[c("k","regime")],value=x$economic_only_residual_pp,series=names(cols)[2]))
df$series <- factor(df$series,levels=names(cols))
font <- if("Arial" %in% systemfonts::system_fonts()$family) "Arial" else "sans"
p <- ggplot(df,aes(x=k,y=value,group=interaction(series,regime),colour=series))+
  annotate("rect",xmin=35.5,xmax=41.5,ymin=-4.15,ymax=3.45,fill="#E9EFF1")+
  geom_hline(yintercept=c(-4,-2,2),colour="#CDD9DE",linewidth=.28)+
  geom_hline(yintercept=0,colour="#728791",linewidth=.44)+
  geom_line(linewidth=.73,lineend="round")+
  geom_point(data=subset(df,(k==16 & series==names(cols)[1])|(k==51 & series==names(cols)[2])),size=2)+
  annotate("text",x=c(16,51),y=c(3.2,2.65),label=c("May 2022   +2.36","Apr 2025   +1.75"),
           family=font,colour=unname(cols),size=3.23,fontface="bold")+
  annotate("text",x=38.5,y=-.32,label="Transition",angle=90,colour="#556570",size=2.85,family=font)+
  scale_colour_manual(values=cols)+
  scale_x_continuous(breaks=seq(0,60,12),labels=2021:2026,expand=expansion(mult=.02))+
  scale_y_continuous(breaks=c(-4,-2,0,2),labels=c("−4","−2","0","+2"),expand=expansion(add=.15))+
  labs(x=NULL,y=NULL,colour=NULL)+theme_minimal(base_family=font,base_size=10)+
  theme(panel.grid=element_blank(),legend.position="top",legend.justification="left",
        legend.margin=margin(0,0,1,0),legend.box.spacing=grid::unit(2,"pt"),
        legend.text=element_text(size=9),axis.text=element_text(colour="#263845",size=9),
        plot.margin=margin(1,8,2,2))
ragg::agg_png(file.path(root,"figures","decomposition.png"),width=6.48,height=2.7,units="in",res=320)
print(p)
invisible(dev.off())
if(capabilities("cairo")){
  grDevices::cairo_pdf(file.path(root,"figures","decomposition.pdf"),width=6.48,height=2.7)
  print(p)
  invisible(dev.off())
}
