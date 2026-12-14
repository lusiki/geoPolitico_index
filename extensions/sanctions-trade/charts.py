from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd,numpy as np
from matplotlib.ticker import FixedLocator
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
plt.rcParams.update({'font.family':'Times New Roman','font.size':10.2,'axes.spines.top':False,'axes.spines.left':False,'axes.spines.right':False,'axes.edgecolor':'#869199','axes.linewidth':.6,'text.color':'#17314a','xtick.color':'#26384c','ytick.color':'#26384c','xtick.major.size':0,'ytick.major.size':0})
root=Path(__file__).resolve().parents[2]
r=root/'data'
x=pd.read_csv(r/'sanctions_trade_monthly.csv')
s='#106267';t='#c35628';g='#818899';ink='#19384d'
fig,ax=plt.subplots(figsize=(6.47,2.52));i=np.arange(70)
fig.subplots_adjust(left=.047,right=.986,bottom=.15,top=.81)
ax.set_axisbelow(True);ax.grid(axis='y',color='#d4dde2',linewidth=.45)
ax.axvspan(35.5,41.5,color='#e7e9ed',zorder=-2)
for z in [35.5,41.5]:ax.axvline(z,color='#8c98a0',lw=.65,ls=(0,(3,3)))
b=x.trade_and_sanctions_per1000
one=x.sanctions_per1000-b;two=x.trade_per1000-b
for vals,bottom,color,label in [(one,0,s,'Sanctions only'),(b,one,g,'Both'),(two,x.sanctions_per1000,t,'Trade only')]:
 ax.bar(i,vals,bottom=bottom,color=color,width=.79,label=label)
ax.set_xticks(np.arange(0,70,12),[str(k) for k in range(2021,2027)]);ax.set_yticks([0,10,20,30,40]);ax.set_ylim(0,42);ax.set_xlim(-1,69.8)
for k,txt in [(14,'Mar 2022'),(51,'Apr 2025')]:
 ax.text(k+1.25,36,txt,fontsize=9.6,fontweight='bold',color=ink)
ax.text(38.5,19,'Transition',rotation=90,ha='center',va='center',color='#556273',fontsize=9)
fig.legend(loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.51,1.02),handlelength=1,handletextpad=.45,columnspacing=1.6)
fig.savefig(root/'figures/attention.png',dpi=320)
fig,axes=plt.subplots(1,2,figsize=(6.45,2.47),sharex=True)
ev=pd.read_csv(Path(__file__).parent/'results'/'package_dates.csv')
ta=pd.read_csv(Path(__file__).parent/'results'/'tariff_dates.csv');ta=ta[(ta['mode']=='all')&(ta.days==2)]
fig.subplots_adjust(left=.055,bottom=.17,right=.975,top=.83,wspace=.25)
for ax,(v,label,c,ttl) in zip(axes,[(ev,'sanctions_change',s,'EU packages'),(ta,'trade_change',t,'US tariff dates')]):
 h=np.arange(len(v));val=v[label].to_numpy()
 ax.axvline(0,color='#8b969f',lw=.7)
 ax.scatter(val,h,s=13,zorder=3,color=c,linewidths=0)
 ax.hlines(h,0,val,color=c,lw=.95)
 ax.set_xticks([-10,0,20,40,60]);ax.set_xlim(-11,67)
 ax.set_yticks([0,len(h)-1],['First','Last'],fontsize=9)
 ax.set_ylim(len(h)-.5,-.5);ax.set_title(ttl,fontsize=11,fontweight='bold',pad=6)
 ax.grid(axis='x',color='#d4dde2',lw=.45)
 if c==t:ax.text(33,7,'April 2025',fontsize=9,color=t)
fig.savefig(root/'figures/events.png',dpi=320)
