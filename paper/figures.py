"""Draw only the manuscript figures. The original outreach charts stay in /figures."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'paper' / 'figures'
NAVY, RUST, INK = '#1D496A', '#AD4826', '#1A2026'
GRID, SHADE = '#D2D7DC', '#E9ECEF'


def load(name):
    return pd.read_csv(ROOT / (name + '.csv'), index_col=0)


def save(fig, name, raster):
    fig.savefig(OUT / (name+'.pdf'), metadata={'CreationDate': None, 'ModDate': None})
    if raster:
        fig.savefig(raster / (name+'.png'), dpi=340)
    plt.close(fig)


def timeline(height, ylim, ticks, unit):
    fig, ax = plt.subplots(figsize=(6.15, height))
    fig.subplots_adjust(left=.070, right=.985, bottom=.31/height, top=1-.42/height)
    ax.set_xlim(-.7, 69.7)
    ax.set_xticks(np.arange(0,70,12), [str(y) for y in range(2021,2027)])
    ax.set_ylim(*ylim)
    ax.set_yticks(ticks)
    ax.axvspan(35.5, 41.5, facecolor=SHADE, edgecolor='none', zorder=-3)
    ax.yaxis.grid(True, color=GRID, lw=.45)
    ax.set_axisbelow(True)
    ax.text(0, 1.055, unit, va='bottom', transform=ax.transAxes, fontsize=8.5, color=INK)
    return fig, ax


def key(ax, **kwargs):
    ax.legend(loc='lower right', bbox_to_anchor=(1,1.027), ncol=3, handlelength=2.2,
              columnspacing=1.25, borderaxespad=0, **kwargs)


def mark(ax, x, y, label, offset, color=INK, align='left'):
    ax.annotate(label, xy=(x,y), xytext=offset, textcoords='offset points',
                color=color, fontsize=8.3, va='center', ha=align,
                arrowprops=dict(arrowstyle='-', color=color, lw=.6, shrinkA=2, shrinkB=3))


def draw(raster=None):
    OUT.mkdir(exist_ok=True)
    plt.rcParams.update({
        'font.family': 'DejaVu Serif', 'font.size': 8.5, 'pdf.fonttype': 42,
        'axes.spines.right': False, 'axes.spines.top': False, 'axes.spines.left': False,
        'axes.linewidth': .6, 'axes.edgecolor': '#747B80', 'xtick.color': INK,
        'ytick.color': INK, 'xtick.major.size': 3, 'ytick.major.size': 0,
        'legend.frameon': False, 'legend.fontsize': 8.2, 'legend.borderpad': 0,
        'lines.solid_capstyle': 'round',
    })
    m = load('data/indices_monthly')
    x = np.arange(len(m))
    fig, ax = timeline(2.83, (0,435), range(0,401,100), 'Monthly mean = 100')
    ax.axhline(100, color='#8F969E', lw=.7)
    for k, color, label, ls in [('hgr_common',NAVY,'Croatia (HGR)','-'),
                                 ('gpr_common',RUST,'Global (GPR)',(0,(4,2)))]:
        ax.plot(x,m[k],color=color,lw=1.4,label=label,ls=ls)
        ax.scatter([14,62],m[k].iloc[[14,62]],color=color,s=15,zorder=4,edgecolor='white',linewidth=.45)
    mark(ax,14,m.hgr_common.iloc[14],'Mar 2022', (20,-4),NAVY)
    mark(ax,62,m.gpr_common.iloc[62],'Mar 2026',(-16,21),RUST,'right')
    mark(ax,51,m.hgr_common.iloc[51],'Apr 2025', (-12,24),NAVY,'right')
    key(ax)
    save(fig,'coverage',raster)

    r = load('analysis/residuals').reindex(m.index)
    fig,ax = timeline(2.86,(-4.2,3.55),np.arange(-4,4,1),'Percentage points')
    ax.axhline(0,color=INK,lw=.6)
    ax.plot(x,r.security_residual_pp,color=NAVY,lw=1.35,label='Security')
    ax.plot(x,r.economic_only_residual_pp,color=RUST,lw=1.35,ls=(0,(4,1.8)),label='Economic only')
    for i,k,title,off,color in [(16,'security_residual_pp','May 2022',(17,10),NAVY),
                                 (51,'economic_only_residual_pp','Apr 2025',(-12,19),RUST)]:
        ax.scatter(i,r[k].iloc[i],s=13,color=color,zorder=4)
        mark(ax,i,r[k].iloc[i],title,off,color,'right' if off[0]<0 else 'left')
    key(ax)
    save(fig,'residuals',raster)

    fig,ax=timeline(2.67,(0,44),np.arange(0,41,10),'Per 1,000 stories')
    b=m.trade_and_sanctions_per1000.to_numpy()
    a=m.sanctions_per1000.to_numpy()-b
    t=m.trade_per1000.to_numpy()-b
    ax.bar(x,a,.79,color=NAVY,label='Sanctions only')
    ax.bar(x,b,.79,bottom=a,color='#AAAEB0',label='Both')
    ax.bar(x,t,.79,bottom=a+b,color=RUST,label='Trade only')
    mark(ax,14,a[14]+b[14]+t[14],'Mar 2022',(-19,3),NAVY,'right')
    mark(ax,51,a[51]+b[51]+t[51],'Apr 2025',(18,4),RUST)
    key(ax, handleheight=.8)
    save(fig,'instruments',raster)

    panel=load('analysis/outlet_comparison').sort_values('difference_pp',ascending=False)
    fig,axes=plt.subplots(1,2,figsize=(6.15,3.88),gridspec_kw={'width_ratios':[1,1.06]})
    fig.subplots_adjust(left=.085,right=.97,top=.842,bottom=.095,wspace=.16)
    y=np.arange(len(panel))
    for j,(ax, title, first, second, left, right, ticks) in enumerate([
        (axes[0],'A. Broad coverage (%)','mar2022_hgr_pct','mar2026_hgr_pct',
         'Mar 2022','Mar 2026',np.arange(0,51,10)),
        (axes[1],'B. Sanctions minus trade (per 1,000)','2022-03_sanctions_minus_trade_per1000',
         '2025-04_sanctions_minus_trade_per1000','Mar 2022','Apr 2025',[-200,-100,0,100])]):
        ax.set_yticks(y,panel.index if not j else ['']*len(y),fontsize=7.6)
        ax.set_ylim(len(y)-.45,-.55)
        ax.set_xticks(ticks)
        ax.set_xlim((-1,55) if not j else (-250,150))
        ax.xaxis.grid(True,color=GRID,lw=.45)
        if j:
            ax.axvline(0,color=INK,lw=.7)
        ax.set_axisbelow(True)
        ax.hlines(y,panel[second],panel[first],color='#919AA4',lw=.8)
        ax.plot(panel[first],y,'o',color=NAVY,markersize=3.7,label=left)
        ax.plot(panel[second],y,'s',mfc='white',mec=RUST,markersize=3.5,mew=.95,label=right)
        ax.set_title(title,fontsize=8.6,loc='left',pad=27)
        ax.legend(ncol=2,loc='lower left',bbox_to_anchor=(0,1.025),handlelength=.85,
                  handletextpad=.45,borderaxespad=0)
    save(fig,'outlets',raster)


if __name__ == '__main__':
    draw()
